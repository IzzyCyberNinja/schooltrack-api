"""
Seed the admin superuser on server startup.

Run standalone:  python seed_admin.py
Called by:       app/main.py via _seed_admin_user()
"""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

sys.path.insert(0, str(Path(__file__).parent))

from app.database import Base, engine, SessionLocal
from app.models.models import User
from app.services.auth import hash_password

ADMIN_EMAIL     = os.getenv('ADMIN_EMAIL',    'admin@bowen.edu.ng')
ADMIN_PASSWORD  = os.getenv('ADMIN_PASSWORD', 'Admin@123')
ADMIN_FIRST     = os.getenv('ADMIN_FIRST',    'System')
ADMIN_LAST      = os.getenv('ADMIN_LAST',     'Administrator')


def seed_admin_user() -> None:
    """Create the admin superuser if one does not already exist."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.email == ADMIN_EMAIL).first()
        if existing:
            print(f'[seed_admin] Admin already exists: {ADMIN_EMAIL}')
            return

        admin = User(
            email         = ADMIN_EMAIL,
            password_hash = hash_password(ADMIN_PASSWORD),
            role          = 'admin',
            first_name    = ADMIN_FIRST,
            last_name     = ADMIN_LAST,
        )
        db.add(admin)
        db.commit()
        print(f'[seed_admin] Admin user created: {ADMIN_EMAIL}')
    except Exception as exc:
        db.rollback()
        print(f'[seed_admin] Error creating admin user: {exc}')
        raise
    finally:
        db.close()


if __name__ == '__main__':
    seed_admin_user()
