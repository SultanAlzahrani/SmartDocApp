import uuid
from sqlalchemy import Column, String, Float, DateTime, Integer, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship  # ← Required for relationship
from app.core.database import Base
from sqlalchemy import ForeignKey

def generate_hex_id():
    return uuid.uuid4().hex[:16]

class FileMeta(Base):
    __tablename__ = "filemeta"

    id = Column(String(16), primary_key=True, default=generate_hex_id, unique=True, nullable=False)
    filename = Column(String, nullable=False)
    label = Column(String)
    confidence = Column(Float)
    source = Column(String)
    storage = Column(String)
    added_at = Column(DateTime, default=func.now())

    # New columns for Gmail + user association
    gmail_message_id = Column(String, unique=True, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # ✅ correct
    user = relationship("User", back_populates="files")
