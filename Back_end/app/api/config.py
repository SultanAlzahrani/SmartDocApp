from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.deps.auth import get_current_user
from app.core.database import SessionLocal
from app.models.user import User
from app.models.user_settings import UserSettings
from pydantic import BaseModel

router = APIRouter()

class SettingsPayload(BaseModel):
    auto_scan_enabled: bool
    storage_location: str  # "local" or "drive"

@router.get("/config")
def get_user_settings(user: User = Depends(get_current_user)):
    db = SessionLocal()
    settings = db.query(UserSettings).filter_by(user_id=user.id, email=user.email).first()
    db.close()

    if settings:
        return {
            "auto_scan_enabled": settings.auto_scan_enabled,
            "storage_location": settings.storage_location
        }
    return {"auto_scan_enabled": False, "storage_location": "local"}

@router.post("/config")
def update_user_settings(payload: SettingsPayload, user: User = Depends(get_current_user)):
    db = SessionLocal()
    settings = db.query(UserSettings).filter_by(user_id=user.id, email=user.email).first()

    if settings:
        settings.auto_scan_enabled = payload.auto_scan_enabled
        settings.storage_location = payload.storage_location
    else:
        settings = UserSettings(
            user_id=user.id,
            email=user.email,
            auto_scan_enabled=payload.auto_scan_enabled,
            storage_location=payload.storage_location
        )
        db.add(settings)

    db.commit()
    db.close()
    return {"message": "Settings saved"}
