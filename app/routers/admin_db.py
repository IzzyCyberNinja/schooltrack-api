"""
Admin database management — clear academic records and reseed.
Only accessible to admin role.
"""
import sys
import subprocess
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..database import get_db, SessionLocal, engine
from ..deps import require_role
from ..models.models import User

router = APIRouter(prefix='/admin/db', tags=['admin-db'])

# Absolute path to seed.py (one level above the app/ package)
SEED_SCRIPT = Path(__file__).resolve().parent.parent.parent / 'seed.py'
MODEL_DIR   = Path(__file__).resolve().parent.parent.parent / 'model_artifacts'


# ─── Clear all records (keep admin users) ────────────────────────────────────

def _clear_all():
    """
    Truncate every table except 'users' admin rows, using CASCADE to handle
    FK constraints automatically. Runs in its own session.
    """
    # Tables in dependency order — TRUNCATE ... CASCADE handles FKs
    tables = [
        'recommendations', 'predictions', 'notifications', 'audit_logs',
        'upload_history', 'results', 'assessments', 'course_registrations',
        'courses', 'students', 'lecturers', 'departments', 'faculties',
        'universities',
    ]

    with engine.begin() as conn:
        # Temporarily disable FK checks is not needed for TRUNCATE CASCADE in PG
        for table in tables:
            conn.execute(text(f'TRUNCATE TABLE {table} CASCADE'))

        # Delete non-admin users from the users table
        conn.execute(text("DELETE FROM users WHERE role != 'admin'"))

    # Wipe ML model so it retrains fresh on next prediction run
    for name in ['rf_model.pkl', 'scaler.pkl', 'meta.json']:
        p = MODEL_DIR / name
        if p.exists():
            p.unlink()

    # Reset the in-memory ML model globals
    try:
        from ..services import ml as ml_svc
        ml_svc._model  = None
        ml_svc._scaler = None
    except Exception:
        pass


@router.post('/clear')
def clear_records(
    current_user: User = Depends(require_role('admin')),
    db: Session = Depends(get_db),
):
    """Delete all academic data. Admin accounts are preserved."""
    _clear_all()
    return {'message': 'All academic records cleared. Admin accounts preserved.'}


# ─── Reseed via subprocess ─────────────────────────────────────────────────────

def _run_reseed():
    """
    Background task:
    1. Truncate all academic tables (keep admin users).
    2. Run seed.py as a subprocess so it starts fresh, avoiding import
       caching and console encoding issues inside the uvicorn worker.
    """
    try:
        _clear_all()
    except Exception as exc:
        print(f'[Reseed] Clear error: {exc}')
        return

    try:
        result = subprocess.run(
            [sys.executable, str(SEED_SCRIPT)],
            cwd=str(SEED_SCRIPT.parent),
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            timeout=600,  # 10-minute max
        )
        if result.returncode == 0:
            print('[Reseed] Seed completed successfully.')
            print(result.stdout[-2000:] if result.stdout else '')
        else:
            print(f'[Reseed] Seed exited with code {result.returncode}')
            print(result.stderr[-2000:] if result.stderr else '')
    except subprocess.TimeoutExpired:
        print('[Reseed] Seed timed out after 10 minutes.')
    except Exception as exc:
        print(f'[Reseed] Subprocess error: {exc}')


@router.post('/reseed')
def reseed_database(
    background_tasks: BackgroundTasks,
    current_user: User = Depends(require_role('admin')),
):
    """Clear all data and regenerate the full sample dataset in the background."""
    background_tasks.add_task(_run_reseed)
    return {
        'message': (
            'Database reset started. 750 sample students, courses, and ML predictions '
            'are being generated in the background. This takes 2–3 minutes — '
            'refresh the dashboard after a few minutes.'
        ),
    }
