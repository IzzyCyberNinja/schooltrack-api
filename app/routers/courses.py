from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import get_current_user, require_role
from ..models.models import User, Course, CourseRegistration

router = APIRouter(prefix='/courses', tags=['courses'])


def _course_out(c: Course, student_id: str = None, db=None) -> dict:
    # Derive lecturer name from assessments
    lecturer_name = None
    if c.assessments:
        first_assess = c.assessments[0]
        if first_assess.lecturer and first_assess.lecturer.user:
            lec = first_assess.lecturer.user
            lecturer_name = f'{lec.first_name} {lec.last_name}'.strip()

    # Derive progress from student's scores in this course
    progress = 0
    if student_id and c.assessments:
        from ..models.models import Result
        scores = []
        for a in c.assessments:
            for r in a.results:
                if str(r.student_id) == str(student_id):
                    scores.append(float(r.score or 0))
        if scores:
            avg = sum(scores) / len(scores)
            progress = min(100, int(avg))

    return {
        'course_id':    c.course_id,
        'id':           c.course_id,          # alias
        'course_code':  c.course_code,
        'code':         c.course_code,        # alias
        'course_title': c.course_title,
        'title':        c.course_title,       # alias
        'credit_units': c.credit_units,
        'units':        c.credit_units,       # alias
        'level':        c.level,
        'semester':     c.semester,
        'is_elective':  c.is_elective,
        'elective':     c.is_elective,        # alias used by CoursesPage
        'department':   c.department.name if c.department else None,
        'lecturer':     lecturer_name or 'TBA',
        'progress':     progress,
        'status':       'active',
    }


@router.get('/')
def list_courses(
    level: int = None,
    department_id: str = None,
    q: str = None,
    page: int = 1,
    page_size: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Course)
    if level:
        query = query.filter(Course.level == level)
    if department_id:
        query = query.filter(Course.department_id == department_id)
    if q:
        query = query.filter(
            Course.course_code.ilike(f'%{q}%') | Course.course_title.ilike(f'%{q}%')
        )

    total  = query.count()
    page   = max(1, page)
    offset = (page - 1) * page_size
    rows   = query.offset(offset).limit(page_size).all()
    pages  = max(1, (total + page_size - 1) // page_size)

    return {
        'items':     [_course_out(c) for c in rows],
        'total':     total,
        'page':      page,
        'pages':     pages,
        'page_size': page_size,
    }




@router.get('/my')
def my_courses(
    current_user: User = Depends(require_role('student')),
    db: Session = Depends(get_db),
):
    student = current_user.student
    if not student:
        return []
    regs = db.query(CourseRegistration).filter(
        CourseRegistration.student_id == student.student_id
    ).all()
    return [_course_out(r.course, student_id=student.student_id) for r in regs if r.course]
