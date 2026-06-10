# app/utils/google_auth.py

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from datetime import datetime, timedelta
from app.core.database import SessionLocal
from app.models.user import User

def refresh_google_token(user: User) -> str:
    """
    Refresh the user's Google access token if expired.
    Returns a valid access_token.
    """
    if user.token_expiry and user.token_expiry > datetime.utcnow():
        return user.access_token  # Token is still valid

    # Refresh using refresh_token
    creds = Credentials(
        token=user.access_token,
        refresh_token=user.refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=user.google_client_id,  # optional if using client_secret file
        client_secret=user.google_client_secret  # optional if using client_secret file
    )

    creds.refresh(Request())

    # Update in DB
    db = SessionLocal()
    try:
        db_user = db.query(User).filter_by(email=user.email).first()
        db_user.access_token = creds.token
        db_user.token_expiry = datetime.utcnow() + timedelta(seconds=creds.expiry)
        db.add(db_user)
        db.commit()
    finally:
        db.close()

    return creds.token
