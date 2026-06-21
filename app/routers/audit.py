from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import require_role
from ..models.models import User, AuditLog

router = APIRouter(prefix='/audit-log', tags=['audit'])


@router.get('/')
def list_audit_log(
    current_user: User = Depends(require_role('admin')),
    db: Session = Depends(get_db),
):
    logs = (
        db.query(AuditLog)
        .order_by(AuditLog.created_at.desc())
        .limit(100)
        .all()
    )
    def _role_label(r: str) -> str:
        return {'admin': 'Admin', 'lecturer': 'Lecturer', 'student': 'Student'}.get(r, 'System')

    out = []
    for log in logs:
        user_name = f'{log.user.first_name} {log.user.last_name}'.strip() if log.user else 'System'
        user_role = _role_label(log.user.role) if log.user else 'System'
        ts = log.created_at.strftime('%d %b %Y %H:%M:%S') if log.created_at else '—'
        out.append({
            'log_id':    log.log_id,
            'action':    log.action or '—',
            'entity':    log.entity or '—',
            'entity_id': log.entity_id,
            'ip_address': log.ip_address,
            'ip':         log.ip_address or '127.0.0.1',   # alias
            'created_at': log.created_at.isoformat() if log.created_at else None,
            'timestamp':  ts,                               # alias for AdminAudit
            'user_name':  user_name,
            'user':       user_name,                        # alias for AdminAudit
            'user_role':  user_role,
            'role':       user_role,                        # alias for AdminAudit
        })
    return out
