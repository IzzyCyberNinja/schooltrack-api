"""CSV upload processing for students, results, and course registrations."""
import io
import csv
from datetime import datetime
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import require_role
from ..models.models import (
    User, Student, Course, CourseRegistration, Assessment, Result,
    Department, UploadHistory,
)
from ..services.auth import hash_password

router = APIRouter(prefix='/uploads', tags=['uploads'])


@router.get('/history')
def upload_history(
    current_user: User = Depends(require_role('admin')),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(UploadHistory)
        .order_by(UploadHistory.date.desc())
        .limit(50)
        .all()
    )
    return [
        {
            'id':          r.id,
            'filename':    r.filename,
            'type':        r.type,
            'records':     r.records,
            'uploadedBy':  r.uploaded_by_name or '—',
            'date':        r.date.strftime('%d %b %Y %H:%M') if r.date else '—',
            'status':      r.status,
            'errorCount':  r.error_count,
        }
        for r in rows
    ]


@router.post('/{upload_type}')
async def upload_csv(
    upload_type: str,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user: User = Depends(require_role('admin')),
    db: Session = Depends(get_db),
):
    if upload_type not in ('students', 'results', 'registrations'):
        raise HTTPException(400, 'Invalid upload type')
    if not file.filename.endswith('.csv'):
        raise HTTPException(400, 'Only CSV files are accepted')

    contents = await file.read()
    text     = contents.decode('utf-8-sig')
    reader   = list(csv.DictReader(io.StringIO(text)))

    records  = 0
    errors   = 0
    uploader_name = f'{current_user.first_name or ""} {current_user.last_name or ""}'.strip() or current_user.email

    try:
        if upload_type == 'students':
            records, errors = _process_students(reader, db)
        elif upload_type == 'results':
            records, errors = _process_results(reader, db, current_user.user_id)
        elif upload_type == 'registrations':
            records, errors = _process_registrations(reader, db)

        db.commit()
        status = 'processed' if errors == 0 else 'error'
    except Exception as exc:
        db.rollback()
        status  = 'error'
        errors  = len(reader)

    hist = UploadHistory(
        filename         = file.filename,
        type             = upload_type,
        records          = records,
        uploaded_by      = current_user.user_id,
        uploaded_by_name = uploader_name,
        date             = datetime.utcnow(),
        status           = status,
        error_count      = errors,
    )
    db.add(hist)
    db.commit()

    # Retrain the ML model in the background whenever student or result data changes
    if status == 'processed' and upload_type in ('students', 'results'):
        from ..services.ml import retrain_from_db
        background_tasks.add_task(retrain_from_db)

    return {'records': records, 'errors': errors, 'status': status}


def _process_students(rows, db):
    """
    Expected CSV columns:
    first_name, last_name, email, password, matric_number, department_code,
    level, gender, session_admitted, date_of_birth (optional)
    """
    records = 0
    errors  = 0

    dept_cache: dict = {}

    for row in rows:
        try:
            email  = row.get('email', '').strip()
            matric = row.get('matric_number', '').strip()
            if not email or not matric:
                errors += 1
                continue

            # Skip if already exists
            if db.query(User).filter(User.email == email).first():
                records += 1
                continue

            dept_code = row.get('department_code', 'CSC').strip().upper()
            if dept_code not in dept_cache:
                dept = db.query(Department).filter(Department.code == dept_code).first()
                dept_cache[dept_code] = dept.department_id if dept else None
            dept_id = dept_cache.get(dept_code)

            password = row.get('password', 'Student@123').strip() or 'Student@123'

            u = User(
                email         = email,
                password_hash = hash_password(password),
                role          = 'student',
                first_name    = row.get('first_name', '').strip(),
                last_name     = row.get('last_name',  '').strip(),
            )
            db.add(u)
            db.flush()

            s = Student(
                user_id         = u.user_id,
                department_id   = dept_id,
                matric_number   = matric,
                level           = int(row.get('level', 100)),
                gender          = row.get('gender', '').strip() or None,
                session_admitted= row.get('session_admitted', '2024/2025').strip(),
                cgpa            = float(row.get('cgpa', 0) or 0),
            )
            db.add(s)
            records += 1
        except Exception:
            errors += 1

    return records, errors


def _process_results(rows, db, uploaded_by_id):
    """
    Expected CSV columns:
    matric_number, course_code, type (CA/exam), score, session
    """
    records = 0
    errors  = 0

    for row in rows:
        try:
            matric      = row.get('matric_number', '').strip()
            course_code = row.get('course_code', '').strip().upper()
            atype       = row.get('type', 'CA').strip()
            score       = float(row.get('score', 0))
            session     = row.get('session', '2024/2025').strip()

            if not matric or not course_code:
                errors += 1
                continue

            student = db.query(Student).filter(Student.matric_number == matric).first()
            course  = db.query(Course).filter(Course.course_code == course_code).first()
            if not student or not course:
                errors += 1
                continue

            # Find or create assessment
            assess = (
                db.query(Assessment)
                .filter(Assessment.course_id == course.course_id, Assessment.type == atype)
                .first()
            )
            if not assess:
                assess = Assessment(
                    course_id      = course.course_id,
                    type           = atype,
                    title          = f'{course_code} {atype.upper()}',
                    max_score      = 30 if atype == 'CA' else 70,
                    weight_percent = 30 if atype == 'CA' else 70,
                )
                db.add(assess)
                db.flush()

            grade, gp = _grade_and_points(score, atype)

            existing = (
                db.query(Result)
                .filter(Result.student_id == student.student_id, Result.assessment_id == assess.assessment_id)
                .first()
            )
            if existing:
                existing.score       = score
                existing.grade       = grade
                existing.grade_point = gp
            else:
                r = Result(
                    student_id    = student.student_id,
                    assessment_id = assess.assessment_id,
                    score         = score,
                    grade         = grade,
                    grade_point   = gp,
                    session       = session,
                    uploaded_by   = uploaded_by_id,
                )
                db.add(r)

            records += 1
        except Exception:
            errors += 1

    return records, errors


def _process_registrations(rows, db):
    """
    Expected CSV columns:
    matric_number, course_code, session, semester
    """
    records = 0
    errors  = 0

    for row in rows:
        try:
            matric      = row.get('matric_number', '').strip()
            course_code = row.get('course_code', '').strip().upper()
            session     = row.get('session', '2024/2025').strip()
            semester    = row.get('semester', 'first').strip()

            student = db.query(Student).filter(Student.matric_number == matric).first()
            course  = db.query(Course).filter(Course.course_code == course_code).first()
            if not student or not course:
                errors += 1
                continue

            existing = (
                db.query(CourseRegistration)
                .filter(
                    CourseRegistration.student_id == student.student_id,
                    CourseRegistration.course_id  == course.course_id,
                    CourseRegistration.session    == session,
                )
                .first()
            )
            if not existing:
                reg = CourseRegistration(
                    student_id = student.student_id,
                    course_id  = course.course_id,
                    session    = session,
                    semester   = semester,
                    status     = 'registered',
                )
                db.add(reg)
            records += 1
        except Exception:
            errors += 1

    return records, errors


def _grade_and_points(score: float, atype: str = 'total'):
    if atype == 'CA':
        # CA max is 30; grade on proportion
        pct = (score / 30) * 100
    elif atype == 'exam':
        pct = (score / 70) * 100
    else:
        pct = score

    if pct >= 70:   return 'A', 5.0
    elif pct >= 60: return 'B', 4.0
    elif pct >= 50: return 'C', 3.0
    elif pct >= 45: return 'D', 2.0
    elif pct >= 40: return 'E', 1.0
    else:           return 'F', 0.0
