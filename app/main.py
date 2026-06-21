"""ScholarTrack AI — FastAPI backend."""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .database import Base, engine
from .deps import get_current_user
from .services.ws_manager import ws_manager
from .routers import (
    auth, dashboard, students, courses, results, assessments,
    notifications, users, departments, uploads, predictions, at_risk, audit,
    sessions, admin_db,
)

# Create all tables
Base.metadata.create_all(bind=engine)

# Seed admin superuser (no-op if already present)
def _seed_admin():
    try:
        from seed_admin import seed_admin_user
        seed_admin_user()
    except Exception as exc:
        print(f'[seed_admin] Warning: {exc}')

_seed_admin()

# Pre-warm the ML model at startup
def _warm_ml():
    try:
        from .services.ml import _load_or_train
        _load_or_train()
    except Exception as exc:
        print(f'[ML] Model warm-up warning: {exc}')

_warm_ml()

app = FastAPI(
    title='ScholarTrack AI API',
    description='AI-powered academic performance prediction for Nigerian universities — Bowen University B.Sc. Project',
    version='1.0.0',
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_cors_origins() + ['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

# ─── Routers ─────────────────────────────────────────────────────────────────
PREFIX = '/api'
app.include_router(auth.router,          prefix=PREFIX)
app.include_router(dashboard.router,     prefix=PREFIX)
app.include_router(students.router,      prefix=PREFIX)
app.include_router(courses.router,       prefix=PREFIX)
app.include_router(results.router,       prefix=PREFIX)
app.include_router(assessments.router,   prefix=PREFIX)
app.include_router(notifications.router, prefix=PREFIX)
app.include_router(users.router,         prefix=PREFIX)
app.include_router(departments.router,   prefix=PREFIX)
app.include_router(uploads.router,       prefix=PREFIX)
app.include_router(predictions.router,   prefix=PREFIX)
app.include_router(at_risk.router,       prefix=PREFIX)
app.include_router(audit.router,         prefix=PREFIX)
app.include_router(sessions.router,      prefix=PREFIX)
app.include_router(admin_db.router,      prefix=PREFIX)


# ─── WebSocket endpoint ───────────────────────────────────────────────────────
@app.websocket('/ws/{token}')
async def websocket_endpoint(websocket: WebSocket, token: str):
    """Real-time notifications. Client connects with JWT token in path."""
    try:
        from jose import JWTError
        from .services.auth import decode_token
        from .database import SessionLocal
        from .models.models import User

        payload = decode_token(token)
        user_id = payload.get('sub')

        db = SessionLocal()
        try:
            user = db.get(User, user_id)
            if not user:
                await websocket.close(code=1008)
                return
        finally:
            db.close()

        await ws_manager.connect(user_id, websocket)
        try:
            while True:
                # Keep connection alive; client can send pings
                data = await websocket.receive_text()
        except WebSocketDisconnect:
            ws_manager.disconnect(user_id, websocket)
    except Exception:
        try:
            await websocket.close(code=1008)
        except Exception:
            pass


@app.get('/api/health')
def health():
    return {'status': 'ok', 'service': 'ScholarTrack AI'}
