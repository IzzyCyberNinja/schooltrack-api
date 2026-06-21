from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import get_current_user, require_role
from ..models.models import User, Student, Notification
from ..services.ml import analyse_target_cgpa

router = APIRouter(prefix='/students', tags=['students'])


def _student_out(s: Student, include_risk: bool = False) -> dict:
    # Get latest prediction for risk info
    risk   = None
    course = None
    if include_risk and s.predictions:
        latest_pred = max(s.predictions, key=lambda p: p.predicted_at or __import__('datetime').datetime.min)
        risk = latest_pred.risk_level
        # First registered course for display
        if s.registrations:
            first_reg = s.registrations[0]
            if first_reg.course:
                course = first_reg.course.course_code

    return {
        'student_id':     s.student_id,
        'id':             s.student_id,     # alias used by LecturerResults.jsx
        'matric_number':  s.matric_number,
        'matric':         s.matric_number,  # alias used by some frontend pages
        'level':          s.level,
        'cgpa':           str(s.cgpa) if s.cgpa is not None else '0.00',
        'status':         s.status,
        'gender':         s.gender,
        'name':           f'{s.user.first_name} {s.user.last_name}'.strip() if s.user else '',
        'email':          s.user.email if s.user else '',
        'department':     s.department.name if s.department else None,
        'session_admitted': s.session_admitted,
        'risk':           risk,
        'course':         course,
        'lastSeen':       None,
    }


@router.get('/me')
def my_profile(current_user: User = Depends(require_role('student')), db: Session = Depends(get_db)):
    s = current_user.student
    if not s:
        raise HTTPException(404, 'Student profile not found')
    return _student_out(s)


@router.get('/')
def list_students(
    department_id: str = None,
    course_code: str = None,   # filter by students registered in a specific course
    risk: str = None,
    q: str = None,
    page: int = 1,
    page_size: int = 20,
    current_user: User = Depends(require_role('lecturer', 'admin')),
    db: Session = Depends(get_db),
):
    from ..models.models import CourseRegistration, Course

    query = db.query(Student)
    if department_id:
        query = query.filter(Student.department_id == department_id)
    elif current_user.role == 'lecturer' and current_user.lecturer:
        query = query.filter(Student.department_id == current_user.lecturer.department_id)

    # Filter by course registration
    if course_code:
        course = db.query(Course).filter(Course.course_code == course_code).first()
        if course:
            enrolled_ids = [
                r.student_id for r in
                db.query(CourseRegistration).filter(
                    CourseRegistration.course_id == course.course_id
                ).all()
            ]
            query = query.filter(Student.student_id.in_(enrolled_ids))

    # Apply search filter at DB level
    if q:
        from sqlalchemy import or_
        from ..models.models import User as UserModel
        q_lower = f'%{q.lower()}%'
        query = (
            query.join(UserModel, Student.user_id == UserModel.user_id)
            .filter(or_(
                UserModel.first_name.ilike(q_lower),
                UserModel.last_name.ilike(q_lower),
                Student.matric_number.ilike(q_lower),
            ))
        )

    total   = query.count()
    page    = max(1, page)
    offset  = (page - 1) * page_size
    rows    = query.offset(offset).limit(page_size).all()
    pages   = max(1, (total + page_size - 1) // page_size)

    items = []
    for s in rows:
        data = _student_out(s, include_risk=True)
        if risk and data.get('risk') != risk:
            continue
        items.append(data)

    return {'items': items, 'total': total, 'page': page, 'pages': pages, 'page_size': page_size}


@router.get('/{student_id}/profile')
def student_profile(
    student_id: str,
    current_user: User = Depends(require_role('lecturer', 'admin')),
    db: Session = Depends(get_db),
):
    """Full student profile: bio, prediction, transcript, registered courses."""
    s = db.get(Student, student_id)
    if not s:
        raise HTTPException(404, 'Student not found')

    # ── Bio ──────────────────────────────────────────────────────────
    base = _student_out(s, include_risk=True)

    # ── Latest prediction ─────────────────────────────────────────────
    from ..models.models import Prediction
    pred = (
        db.query(Prediction)
        .filter(Prediction.student_id == student_id)
        .order_by(Prediction.predicted_at.desc())
        .first()
    )
    prediction_summary = None
    if pred:
        all_areas    = pred.weak_areas or []
        weak_areas   = [a for a in all_areas if a.get('risk') in ('high', 'medium')]
        strong_areas = [a for a in all_areas if a.get('risk') == 'low']
        rec_text = pred.recommendations[-1].rec_text if pred.recommendations else None
        prediction_summary = {
            'riskLevel':      pred.risk_level,
            'predictedCgpa':  str(pred.predicted_cgpa or '—'),
            'confidence':     f'{round(float(pred.confidence_score or 0) * 100)}%',
            'weakAreas':      weak_areas[:3],
            'strongAreas':    strong_areas[:3],
            'recommendation': rec_text,
            'predictedAt':    pred.predicted_at.strftime('%d %b %Y') if pred.predicted_at else None,
        }

    # ── Transcript (per-course totals) ────────────────────────────────
    from collections import defaultdict
    course_map: dict = defaultdict(lambda: {
        'ca': None, 'exam': None, 'level': None,
        'units': None, 'title': None, 'code': None, 'session': None,
    })
    for r in s.results:
        c = r.assessment.course if r.assessment else None
        if not c:
            continue
        code  = c.course_code
        atype = r.assessment.type
        course_map[code]['level']   = c.level
        course_map[code]['units']   = c.credit_units
        course_map[code]['title']   = c.course_title
        course_map[code]['code']    = code
        course_map[code]['session'] = r.session
        if atype == 'CA':
            course_map[code]['ca']   = float(r.score or 0)
        elif atype == 'exam':
            course_map[code]['exam'] = float(r.score or 0)

    def _grade_gp(total):
        if total >= 70: return 'A', 5.0
        if total >= 60: return 'B', 4.0
        if total >= 50: return 'C', 3.0
        if total >= 45: return 'D', 2.0
        if total >= 40: return 'E', 1.0
        return 'F', 0.0

    transcript = []
    for code, info in course_map.items():
        ca, exam = info['ca'], info['exam']
        if ca is not None and exam is not None:
            total = round(ca + exam, 1)
        elif ca is not None:
            total = round(ca / 0.30, 1)
        elif exam is not None:
            total = round(exam / 0.70, 1)
        else:
            continue
        grade, gp = _grade_gp(min(total, 100))
        transcript.append({
            'courseCode':  info['code'],
            'courseTitle': info['title'],
            'level':       info['level'],
            'units':       info['units'],
            'ca':          info['ca'],
            'exam':        info['exam'],
            'total':       min(total, 100),
            'grade':       grade,
            'gradePoint':  gp,
            'session':     info['session'],
            'remark':      'Watch' if grade in ('D','E') else ('Failed' if grade == 'F' else None),
        })

    transcript.sort(key=lambda x: (x['level'] or 0, x['courseCode']))

    # ── Registered courses ────────────────────────────────────────────
    registered = [
        {
            'courseCode':  r.course.course_code,
            'courseTitle': r.course.course_title,
            'units':       r.course.credit_units,
            'level':       r.course.level,
            'semester':    r.semester,
            'session':     r.session,
            'status':      r.status,
        }
        for r in s.registrations if r.course
    ]

    return {
        **base,
        'phone':        s.user.phone if s.user else None,
        'dateOfBirth':  str(s.date_of_birth) if s.date_of_birth else None,
        'prediction':   prediction_summary,
        'transcript':   transcript,
        'registered':   registered,
    }


@router.get('/{student_id}')
def get_student(
    student_id: str,
    current_user: User = Depends(require_role('lecturer', 'admin')),
    db: Session = Depends(get_db),
):
    s = db.get(Student, student_id)
    if not s:
        raise HTTPException(404, 'Student not found')
    return _student_out(s)


# ─── Target CGPA ─────────────────────────────────────────────────────────────

class TargetCgpaBody(BaseModel):
    target_cgpa: float


@router.get('/me/target-cgpa')
def get_target_cgpa(
    current_user: User = Depends(require_role('student')),
    db: Session = Depends(get_db),
):
    """Return the student's target CGPA and progress analysis."""
    student = current_user.student
    if not student:
        raise HTTPException(404, 'Student profile not found')

    target = float(student.target_cgpa) if student.target_cgpa else None
    current = float(student.cgpa or 0)

    if not target:
        return {'target_cgpa': None, 'current_cgpa': current, 'analysis': None}

    # Count completed units from results
    results = student.results
    seen_courses = set()
    completed_units = 0
    for r in results:
        if r.assessment and r.assessment.course:
            cid = r.assessment.course.course_id
            if cid not in seen_courses and r.grade not in ('F', 'E'):
                completed_units += r.assessment.course.credit_units or 3
                seen_courses.add(cid)

    analysis = analyse_target_cgpa(
        current_cgpa    = current,
        target_cgpa     = target,
        completed_units = completed_units or 60,
        level           = student.level or 300,
    )
    return {
        'target_cgpa':  target,
        'current_cgpa': current,
        'analysis':     analysis,
    }


@router.patch('/me/target-cgpa')
def set_target_cgpa(
    body: TargetCgpaBody,
    current_user: User = Depends(require_role('student')),
    db: Session = Depends(get_db),
):
    """Set or update the student's target CGPA and immediately analyse feasibility."""
    if not 1.0 <= body.target_cgpa <= 5.0:
        raise HTTPException(400, 'Target CGPA must be between 1.0 and 5.0')

    student = current_user.student
    if not student:
        raise HTTPException(404, 'Student profile not found')

    student.target_cgpa = body.target_cgpa
    db.flush()

    current = float(student.cgpa or 0)

    # Count completed units
    seen_courses = set()
    completed_units = 0
    for r in student.results:
        if r.assessment and r.assessment.course:
            cid = r.assessment.course.course_id
            if cid not in seen_courses and r.grade not in ('F', 'E'):
                completed_units += r.assessment.course.credit_units or 3
                seen_courses.add(cid)

    analysis = analyse_target_cgpa(
        current_cgpa    = current,
        target_cgpa     = body.target_cgpa,
        completed_units = completed_units or 60,
        level           = student.level or 300,
    )

    # Send an in-app notification with the target analysis
    gap = body.target_cgpa - current
    if gap > 0:
        notif_body = analysis['message']
        notif = Notification(
            recipient_id = current_user.user_id,
            title        = f'Target CGPA Set — {body.target_cgpa:.2f}',
            body         = notif_body,
            type         = 'info',
        )
        db.add(notif)

    db.commit()
    return {
        'target_cgpa':  body.target_cgpa,
        'current_cgpa': current,
        'analysis':     analysis,
    }


def check_target_cgpa_for_student(student: Student, db: Session):
    """
    Called after predictions run. Sends a notification if the student's
    predicted CGPA is below their target.
    """
    if not student.target_cgpa:
        return

    target  = float(student.target_cgpa)
    current = float(student.cgpa or 0)

    if current >= target:
        return   # on track — no alert needed

    seen_courses = set()
    completed_units = 0
    for r in student.results:
        if r.assessment and r.assessment.course:
            cid = r.assessment.course.course_id
            if cid not in seen_courses and r.grade not in ('F', 'E'):
                completed_units += r.assessment.course.credit_units or 3
                seen_courses.add(cid)

    analysis = analyse_target_cgpa(
        current_cgpa    = current,
        target_cgpa     = target,
        completed_units = completed_units or 60,
        level           = student.level or 300,
    )

    notif = Notification(
        recipient_id = student.user_id,
        title        = f'Target CGPA Alert — {current:.2f} / {target:.2f}',
        body         = analysis['message'],
        type         = 'warning',
    )
    db.add(notif)
