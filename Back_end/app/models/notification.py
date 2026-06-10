# app/models/notification.py

from sqlalchemy import Column, String, Integer, DateTime, Text
from datetime import datetime
from app.core.database import Base

class Notification(Base):
    __tablename__ = "notifications"
    user_id = Column(Integer, primary_key=True)
    email = Column(String, primary_key=True)
    message = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
