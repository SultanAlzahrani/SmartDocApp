# app/api/notifications.py

from fastapi import APIRouter, Depends
from app.core.database import SessionLocal
from app.models.notification import Notification
from app.models.user import User
from app.deps.auth import get_current_user

router = APIRouter()

@router.get("/")
def get_notifications(user: User = Depends(get_current_user)):
    db = SessionLocal()
    notifs = db.query(Notification).filter_by(user_id=user.id).order_by(Notification.timestamp.desc()).all()
    db.close()
    return [{"message": n.message, "timestamp": n.timestamp.isoformat()} for n in notifs]
