# app/services/google_auth.py

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from datetime import datetime, timedelta
from app.core.database import SessionLocal
from app.models.user import User
from fastapi import HTTPException
from google.auth.exceptions import RefreshError

def refresh_google_token(user: User) -> str:
    """
    Refresh user's Google access token if expired.
    Handles refresh token invalidation (e.g. revoked, expired).
    """
    if user.token_expiry and user.token_expiry > datetime.utcnow():
        return user.access_token  # Still valid

    try:
        creds = Credentials(
            token=user.access_token,
            refresh_token=user.refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
        )

        creds.refresh(Request())  # This may throw RefreshError
    except RefreshError:
        # User's refresh_token is invalid or expired
        raise HTTPException(status_code=403, detail="Google access expired. Please log in again.")

    # ✅ Save new access token & expiry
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
