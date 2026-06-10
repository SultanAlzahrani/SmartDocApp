# app/deps/auth.py

from fastapi import Cookie, Depends, HTTPException
from jose import jwt, JWTError
from datetime import datetime
from app.core.database import SessionLocal
from app.models.user import User

# Use same values from auth.py
SECRET_KEY = "This_is_forMySummerTranningFinal_P_R__Ject_383290if904fjio'gneroginvakljfior@@$%"
ALGORITHM = "HS256"

def get_current_user(session: str = Cookie(None)):
    if not session:
        raise HTTPException(status_code=401, detail="Missing session cookie")

    try:
        payload = jwt.decode(session, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if not email:
            raise HTTPException(status_code=401, detail="Invalid session payload")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired session token")

    db = SessionLocal()
    try:
        user = db.query(User).filter_by(email=email).first()
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    finally:
        db.close()
