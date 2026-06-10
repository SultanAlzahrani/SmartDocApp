# app/models/user_settings.py

from sqlalchemy import Column, String, Boolean, Integer, DateTime
from datetime import datetime
from app.core.database import Base  

class UserSettings(Base):
    __tablename__ = "user_settings"
    email = Column(String, primary_key=True)
    user_id = Column(Integer, primary_key=True)
    auto_scan_enabled = Column(Boolean, default=False)
    storage_location = Column(String)  # "local" or "drive"
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
