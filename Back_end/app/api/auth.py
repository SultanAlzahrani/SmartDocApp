# app/api/auth.py

from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import RedirectResponse
from google_auth_oauthlib.flow import Flow
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import os
from jose import jwt

from app.core.database import SessionLocal
from app.models.user import User

router = APIRouter()

# ───── OAuth Config ─────
CLIENT_SECRETS_FILE = "storage/client_secret_web.json"
REDIRECT_URI = "http://localhost:8000/auth/callback"
SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/drive.file"
]
os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"  # For dev only

# ───── JWT Config ─────
SECRET_KEY = "This_is_forMySummerTranningFinal_P_R__Ject_383290if904fjio'gneroginvakljfior@@$%"  # 🔒 Replace with real secret
ALGORITHM = "HS256"
SESSION_DURATION_DAYS = 7

def create_session_token(email: str) -> str:
    payload = {
        "sub": email,
        "exp": datetime.utcnow() + timedelta(days=SESSION_DURATION_DAYS)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

# ───── Routes ─────

@router.get("/login")
def login():
    flow = Flow.from_client_secrets_file(
        CLIENT_SECRETS_FILE,
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI
    )

    authorization_url, state = flow.authorization_url(
        access_type='offline',
        include_granted_scopes=False,
        prompt='consent'
    )

    return RedirectResponse(authorization_url)


@router.get("/callback")
def callback(request: Request):
    flow = Flow.from_client_secrets_file(
        CLIENT_SECRETS_FILE,
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI,
    )

    try:
        flow.fetch_token(code=request.query_params["code"])
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"OAuth error: {e}")

    creds = flow.credentials

    try:
        id_info = id_token.verify_oauth2_token(creds.id_token, google_requests.Request())
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Token verification failed: {e}")

    email = id_info.get("email")
    name = id_info.get("name")
    picture = id_info.get("picture")

    db: Session = SessionLocal()
    try:
        user = db.query(User).filter_by(email=email).first()
        if not user:
            user = User(email=email)

        user.name = name
        user.picture = picture
        user.access_token = creds.token
        user.refresh_token = creds.refresh_token
        user.token_expiry = creds.expiry  # Already a datetime object


        db.add(user)
        db.commit()
    finally:
        db.close()

    # Issue secure session cookie
    token = create_session_token(email)
    response = RedirectResponse(url="http://localhost:5173/dashboard")
    response.set_cookie(
        key="session",
        value=token,
        httponly=True,
        secure=False,
        samesite="Lax",
        max_age=60 * 60 * 24 * SESSION_DURATION_DAYS,
        domain="localhost"  # 👈 THIS is what allows 5173 to see cookie from 8000
    )

    return response


@router.get("/logout")
def logout():
    response = RedirectResponse("http://localhost:5173/")
    response.delete_cookie("session")
    return response

from fastapi import Depends
from app.deps.auth import get_current_user

@router.get("/me")
def get_me(user = Depends(get_current_user)):
    return {
        "email": user.email,
        "name": user.name,
        "picture": user.picture
    }

