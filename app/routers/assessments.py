from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import get_current_user, require_role
from ..models.models import User, Assessment, Result, Course, Student
from ..schemas.schemas import AssessmentCreate, ScoresSubmit

router = APIRouter(prefix='/assessments', tags=['assessments'])


def _assessment_out(a: Assessment) -> dict:
    # Derive status: 'entered' if results exist, else 'pending'
    result_count = len(a.results) if a.results else 0
    status = 'entered' if result_count > 0 else 'pending'
    code   = a.course.course_code if a.course else '—'
    title  = a.title or f'{code} {(a.type or "").upper()}'
    return {
        'assessment_id':  a.assessment_id,
        'id':             a.assessment_id,                     # alias
        'course_code':    code,
        'courseCode':     code,                                # camelCase alias
        'course_title':   a.course.course_title if a.course else '—',
        'type':           (a.type or 'CA').capitalize(),       # capitalize for badge variant
        'title':          title,
        'max_score':      float(a.max_score or 100),
        'maxScore':       float(a.max_score or 100),           # alias
        'weight_percent': float(a.weight_percent or 30),
        'weight':         f'{float(a.weight_percent or 30):.0f}%',  # alias
        'date_conducted': str(a.date_conducted) if a.date_conducted else None,
        'date':           str(a.date_conducted) if a.date_conducted else 'TBD',  # alias
        'status':         status,
        'result_count':   result_count,
    }


@router.get('/')
def list_assessments(
    course_id: str = None,
    courseCode: str = None,  # filter by course_code (used by LecturerResults)
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Assessment)

    if current_user.role == 'lecturer' and current_user.lecturer:
        query = query.filter(Assessment.lecturer_id == current_user.lecturer.lecturer_id)
    elif current_user.role == 'student' and current_user.student:
        reg_course_ids = [r.course_id for r in current_user.student.registrations]
        query = query.filter(Assessment.course_id.in_(reg_course_ids))

    if course_id:
        query = query.filter(Assessment.course_id == course_id)
    if courseCode:
        from ..models.models import Course
        c = db.query(Course).filter(Course.course_code == courseCode).first()
        if c:
            query = query.filter(Assessment.course_id == c.course_id)

    return [_assessment_out(a) for a in query.all()]


@router.post('/')
def create_assessment(
    body: AssessmentCreate,
    current_user: User = Depends(require_role('lecturer', 'admin')),
    db: Session = Depends(get_db),
):
    lecturer_id = current_user.lecturer.lecturer_id if current_user.lecturer else None
    date_cond   = date.fromisoformat(body.date_conducted) if body.date_conducted else None

    a = Assessment(
        course_id      = body.course_id,
        lecturer_id    = lecturer_id,
        type           = body.type,
        title          = body.title,
        max_score      = body.max_score,
        weight_percent = body.weight_percent,
        date_conducted = date_cond,
    )
    db.add(a)
    db.commit()
    db.refresh(a)
    return _assessment_out(a)


@router.post('/{assessment_id}/scores')
def enter_scores(
    assessment_id: str,
    body: ScoresSubmit,
    current_user: User = Depends(require_role('lecturer', 'admin')),
    db: Session = Depends(get_db),
):
    assessment = db.get(Assessment, assessment_id)
    if not assessment:
        raise HTTPException(404, 'Assessment not found')

    for entry in body.scores:
        sid = entry.get_student_id()
        if not sid:
            continue
        # Update existing or create new
        existing = (
            db.query(Result)
            .filter(Result.student_id == sid, Result.assessment_id == assessment_id)
            .first()
        )
        score = entry.score
        grade, gp = _grade_and_points(score)

        if existing:
            existing.score       = score
            existing.grade       = grade
            existing.grade_point = gp
            existing.uploaded_by = current_user.user_id
        else:
            r = Result(
                student_id    = sid,
                assessment_id = assessment_id,
                score         = score,
                grade         = grade,
                grade_point   = gp,
                session       = '2024/2025',
                uploaded_by   = current_user.user_id,
            )
            db.add(r)

    db.commit()
    return {'message': f'Scores submitted for {len(body.scores)} students'}


def _grade_and_points(score: float):
    if score >= 70:   return 'A', 5.0
    elif score >= 60: return 'B', 4.0
    elif score >= 50: return 'C', 3.0
    elif score >= 45: return 'D', 2.0
    elif score >= 40: return 'E', 1.0
    else:             return 'F', 0.0
