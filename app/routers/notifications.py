from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import get_current_user
from ..models.models import User, Notification

router = APIRouter(prefix='/notifications', tags=['notifications'])


@router.get('/')
def list_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    notifs = (
        db.query(Notification)
        .filter(Notification.recipient_id == current_user.user_id)
        .order_by(Notification.created_at.desc())
        .limit(50)
        .all()
    )
    def _level(t: str) -> str:
        return {'alert': 'high', 'warning': 'medium', 'info': 'info'}.get(t, 'info')

    return [
        {
            'notification_id': n.notification_id,
            'id':              n.notification_id,   # alias used by NotifPage
            'title':           n.title,
            'body':            n.body,
            'message':         f'{n.title} — {n.body}',  # alias used by NotifPage
            'type':            n.type,
            'level':           _level(n.type),           # alias: high/medium/info
            'is_read':         n.is_read,
            'created_at':      n.created_at.isoformat(),
            'time':            n.created_at.strftime('%d %b %Y %H:%M') if n.created_at else '—',
        }
        for n in notifs
    ]


@router.patch('/{notification_id}/read')
def mark_read(
    notification_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    notif = db.get(Notification, notification_id)
    if not notif or notif.recipient_id != current_user.user_id:
        raise HTTPException(404, 'Notification not found')
    notif.is_read = True
    db.commit()
    return {'ok': True}
