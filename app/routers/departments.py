from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import get_current_user, require_role
from ..models.models import User, Department, Faculty
from ..schemas.schemas import DepartmentCreate

router = APIRouter(prefix='/departments', tags=['departments'])


def _dept_out(d: Department) -> dict:
    return {
        'department_id':  d.department_id,
        'name':           d.name,
        'code':           d.code,
        'hod_name':       d.hod_name,
        'hod':            d.hod_name,           # alias used by AdminDepartments
        'faculty':        d.faculty.name if d.faculty else None,
        'student_count':  len(d.students),
        'studentCount':   len(d.students),      # camelCase alias
        'lecturer_count': len(d.lecturers),
        'lecturerCount':  len(d.lecturers),     # camelCase alias
    }


@router.get('/')
def list_departments(
    q: str = None,
    page: int = 1,
    page_size: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Department)
    if q:
        query = query.filter(
            Department.name.ilike(f'%{q}%') | Department.code.ilike(f'%{q}%')
        )

    total  = query.count()
    page   = max(1, page)
    offset = (page - 1) * page_size
    rows   = query.offset(offset).limit(page_size).all()
    pages  = max(1, (total + page_size - 1) // page_size)

    return {
        'items':     [_dept_out(d) for d in rows],
        'total':     total,
        'page':      page,
        'pages':     pages,
        'page_size': page_size,
    }


@router.post('/')
def create_department(
    body: DepartmentCreate,
    current_user: User = Depends(require_role('admin')),
    db: Session = Depends(get_db),
):
    d = Department(
        name       = body.name,
        code       = body.code,
        hod_name   = body.hod_name,
        faculty_id = body.faculty_id,
    )
    db.add(d)
    db.commit()
    db.refresh(d)
    return _dept_out(d)
