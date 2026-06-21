from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models.models import User, Student, Lecturer
from ..schemas.schemas import LoginRequest, TokenResponse, UserMe
from ..services.auth import verify_password, create_access_token

router = APIRouter(prefix='/auth', tags=['auth'])


def _build_user_payload(user: User, db: Session) -> dict:
    payload = {
        'user_id':    user.user_id,
        'email':      user.email,
        'role':       user.role,
        'first_name': user.first_name,
        'last_name':  user.last_name,
        'name':       f'{user.first_name or ""} {user.last_name or ""}'.strip(),
        'is_active':  user.is_active,
    }
    if user.role == 'student' and user.student:
        s = user.student
        dept = s.department
        payload.update({
            'matric_number': s.matric_number,
            'level':         s.level,
            'department':    dept.name if dept else None,
            'cgpa':          str(s.cgpa) if s.cgpa is not None else '0.00',
            'session':       s.session_admitted,
        })
    elif user.role == 'lecturer' and user.lecturer:
        lec = user.lecturer
        dept = lec.department
        payload.update({
            'staff_id':    lec.staff_id,
            'rank':        lec.rank,
            'department':  dept.name if dept else None,
        })
    return payload


@router.post('/login')
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail='Invalid credentials')
    if not user.is_active:
        raise HTTPException(status_code=403, detail='Account is disabled')

    # Optionally enforce role match
    if body.role and body.role != user.role:
        raise HTTPException(status_code=403, detail='Role mismatch')

    token = create_access_token({'sub': user.user_id, 'role': user.role})
    user_data = _build_user_payload(user, db)

    return {'access_token': token, 'token_type': 'bearer', 'user': user_data}


@router.get('/me')
def me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _build_user_payload(current_user, db)
