"""Utility endpoint — return distinct sessions and semesters from the DB."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import distinct

from ..database import get_db
from ..deps import get_current_user
from ..models.models import User, CourseRegistration, Result

router = APIRouter(prefix='/sessions', tags=['sessions'])


@router.get('/')
def list_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return all distinct academic sessions present in the database, newest first."""
    rows = (
        db.query(distinct(CourseRegistration.session))
        .filter(CourseRegistration.session.isnot(None))
        .all()
    )
    sessions = sorted(
        {r[0] for r in rows if r[0]},
        reverse=True,
    )

    # Also pull sessions stored on results (may differ)
    result_rows = (
        db.query(distinct(Result.session))
        .filter(Result.session.isnot(None))
        .all()
    )
    for r in result_rows:
        if r[0] and r[0] not in sessions:
            sessions.append(r[0])

    sessions.sort(reverse=True)
    return sessions


@router.get('/semesters')
def list_semesters(current_user: User = Depends(get_current_user)):
    """Return the fixed semester options."""
    return ['first', 'second']
