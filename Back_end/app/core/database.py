# app/core/database.py

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "sqlite:///./storage/metadata.db"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def init_db():
    from app.models.file import FileMeta
    from app.models.user import User
    from app.models.user_settings import UserSettings
    from app.models.notification import Notification  
    Base.metadata.create_all(bind=engine)
