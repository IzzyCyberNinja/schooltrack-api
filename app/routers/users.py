import secrets
import string
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user, require_role
from ..models.models import User, Student, Lecturer, Notification
from ..schemas.schemas import UserCreate, UserUpdateMe, PreferencesUpdate
from ..services.auth import hash_password
from ..services.email_service import send_welcome_email

router = APIRouter(prefix='/users', tags=['users'])


# ─── Schema for the add-student form ─────────────────────────────────────────

class AddStudentBody(BaseModel):
    first_name:      str
    last_name:       str
    email:           str
    department_id:   Optional[str] = None
    matric_number:   Optional[str] = None
    level:           Optional[int] = 100
    gender:          Optional[str] = None
    session_admitted:Optional[str] = '2024/2025'
    password:        Optional[str] = None   # admin can set; auto-generated if blank


# ─── Helpers ─────────────────────────────────────────────────────────────────

def _generate_password(length: int = 10) -> str:
    """Generate a readable random password: Uppercase + lowercase + digits."""
    alphabet = string.ascii_letters + string.digits
    # Ensure at least one of each required class
    pwd = [
        secrets.choice(string.ascii_uppercase),
        secrets.choice(string.ascii_lowercase),
        secrets.choice(string.digits),
        '@',   # fixed symbol for memorability
    ]
    pwd += [secrets.choice(alphabet) for _ in range(length - 4)]
    secrets.SystemRandom().shuffle(pwd)
    return ''.join(pwd)


def _user_out(u: User) -> dict:
    dept = None
    if u.student and u.student.department:
        dept = u.student.department.name
    elif u.lecturer and u.lecturer.department:
        dept = u.lecturer.department.name

    return {
        'user_id':    u.user_id,
        'id':         u.user_id,
        'email':      u.email,
        'role':       u.role,
        'first_name': u.first_name,
        'last_name':  u.last_name,
        'name':       f'{u.first_name or ""} {u.last_name or ""}'.strip(),
        'is_active':  u.is_active,
        'status':     'active' if u.is_active else 'disabled',
        'department': dept,
        'created_at': u.created_at.isoformat() if u.created_at else None,
        # Profile shortcuts — only populated when the role has a linked profile
        'student_id':   u.student.student_id   if u.student  else None,
        'matric_number':u.student.matric_number if u.student  else None,
        'staff_id':     u.lecturer.staff_id     if u.lecturer else None,
    }


# ─── Auth / profile endpoints ─────────────────────────────────────────────────

@router.get('/me')
def get_me(current_user: User = Depends(get_current_user)):
    return _user_out(current_user)


@router.get('/me/preferences')
def get_preferences(current_user: User = Depends(get_current_user)):
    """Return the current user's stored notification preferences."""
    return current_user.preferences or {
        'aiPred':  True,
        'atRisk':  True,
        'results': True,
        'email':   False,
        'emailNotifications': True,
        'riskAlerts': True,
    }


@router.patch('/me')
def update_me(
    body: UserUpdateMe,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if body.name:
        parts = body.name.strip().split(' ', 1)
        current_user.first_name = parts[0]
        current_user.last_name  = parts[1] if len(parts) > 1 else ''

    if body.first_name is not None: current_user.first_name = body.first_name
    if body.last_name  is not None: current_user.last_name  = body.last_name
    if body.phone      is not None: current_user.phone      = body.phone
    db.commit()
    return _user_out(current_user)


@router.patch('/me/preferences')
def update_preferences(
    body: PreferencesUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    prefs = dict(current_user.preferences or {})
    for field, value in body.model_dump(exclude_none=True).items():
        prefs[field] = value
    if 'email' in prefs:
        prefs['emailNotifications'] = prefs['email']
    if 'atRisk' in prefs:
        prefs['riskAlerts'] = prefs['atRisk']
    current_user.preferences = prefs
    db.commit()
    return {'preferences': prefs}


# ─── List users ───────────────────────────────────────────────────────────────

@router.get('/')
def list_users(
    role: str = None,
    q: str = None,
    page: int = 1,
    page_size: int = 20,
    current_user: User = Depends(require_role('admin')),
    db: Session = Depends(get_db),
):
    query = db.query(User)
    if role:
        query = query.filter(User.role == role)
    if q:
        q_like = f'%{q}%'
        query = query.filter(
            or_(
                User.first_name.ilike(q_like),
                User.last_name.ilike(q_like),
                User.email.ilike(q_like),
            )
        )

    query = query.order_by(User.created_at.desc())
    total  = query.count()
    page   = max(1, page)
    offset = (page - 1) * page_size
    rows   = query.offset(offset).limit(page_size).all()
    pages  = max(1, (total + page_size - 1) // page_size)

    return {
        'items':     [_user_out(u) for u in rows],
        'total':     total,
        'page':      page,
        'pages':     pages,
        'page_size': page_size,
    }


# ─── Add student (admin) ──────────────────────────────────────────────────────

@router.post('/students')
def add_student(
    body: AddStudentBody,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(require_role('admin')),
    db: Session = Depends(get_db),
):
    """
    Admin creates a student account.
    - Auto-generates a secure password if none supplied.
    - Sends welcome email with raw password and matric number.
    - Creates an in-app notification for the student.
    """
    if db.query(User).filter(User.email == body.email).first():
        raise HTTPException(400, 'Email already registered')

    raw_password = body.password.strip() if body.password else _generate_password()

    u = User(
        email         = body.email,
        password_hash = hash_password(raw_password),
        role          = 'student',
        first_name    = body.first_name,
        last_name     = body.last_name,
    )
    db.add(u)
    db.flush()

    matric = (body.matric_number or '').strip() or f'STU/{u.user_id[:6].upper()}'
    s = Student(
        user_id          = u.user_id,
        department_id    = body.department_id,
        matric_number    = matric,
        level            = body.level or 100,
        gender           = body.gender,
        session_admitted = body.session_admitted or '2024/2025',
    )
    db.add(s)
    db.flush()

    # In-app notification so the student sees it on first login
    full_name = f'{body.first_name} {body.last_name}'.strip()
    notif = Notification(
        recipient_id = u.user_id,
        title        = 'Welcome to ScholarTrack AI!',
        body         = (
            f'Your account has been created by the administrator. '
            f'Your matric number is {matric}. '
            f'Please update your password under Settings after logging in.'
        ),
        type = 'info',
    )
    db.add(notif)
    db.commit()
    db.refresh(u)

    # Send welcome email in background (non-blocking)
    background_tasks.add_task(
        send_welcome_email,
        to_email      = body.email,
        full_name     = full_name,
        role          = 'student',
        raw_password  = raw_password,
        matric_number = matric,
    )

    result = _user_out(u)
    result['matric_number'] = matric
    result['raw_password']  = raw_password   # returned once so admin can copy if needed
    return result


# ─── Generic user creation (kept for backwards compat) ───────────────────────

@router.post('/')
def create_user(
    body: UserCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(require_role('admin')),
    db: Session = Depends(get_db),
):
    if db.query(User).filter(User.email == body.email).first():
        raise HTTPException(400, 'Email already registered')

    raw_password = body.password or _generate_password()

    u = User(
        email         = body.email,
        password_hash = hash_password(raw_password),
        role          = body.role,
        first_name    = body.first_name,
        last_name     = body.last_name,
    )
    db.add(u)
    db.flush()

    matric = None
    if body.role == 'student':
        matric = (body.matric_number or '').strip() or f'STU/{u.user_id[:6].upper()}'
        db.add(Student(
            user_id         = u.user_id,
            department_id   = body.department_id,
            matric_number   = matric,
            level           = body.level or 100,
            gender          = body.gender,
            session_admitted= '2024/2025',
        ))
    elif body.role == 'lecturer':
        db.add(Lecturer(
            user_id       = u.user_id,
            department_id = body.department_id,
            staff_id      = body.staff_id or f'LEC/{u.user_id[:6].upper()}',
        ))

    db.commit()
    db.refresh(u)

    # Send welcome email for any new account
    full_name = f'{body.first_name} {body.last_name}'.strip()
    background_tasks.add_task(
        send_welcome_email,
        to_email      = body.email,
        full_name     = full_name,
        role          = body.role,
        raw_password  = raw_password,
        matric_number = matric,
    )

    return _user_out(u)


# ─── Disable / enable ─────────────────────────────────────────────────────────

@router.patch('/{user_id}/disable')
def disable_user(
    user_id: str,
    current_user: User = Depends(require_role('admin')),
    db: Session = Depends(get_db),
):
    u = db.get(User, user_id)
    if not u:
        raise HTTPException(404, 'User not found')
    u.is_active = not u.is_active
    db.commit()
    return {'is_active': u.is_active}
