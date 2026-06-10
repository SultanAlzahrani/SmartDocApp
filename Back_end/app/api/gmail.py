from fastapi import APIRouter, Query, Depends
from datetime import datetime
from app.deps.auth import get_current_user
from app.services.google_auth import refresh_google_token
from app.services.gmail import scan_attachments
from app.models.user import User

router = APIRouter()

@router.get("/scan")
def scan_gmail_attachments(
    from_date: str = Query(..., description="Start date YYYY-MM-DD"),
    to_date: str = Query(..., description="End date YYYY-MM-DD"),
    user: User = Depends(get_current_user)
):
    try:
        from_dt = datetime.strptime(from_date, "%Y-%m-%d")
        to_dt = datetime.strptime(to_date, "%Y-%m-%d")
    except ValueError:
        return {"error": "Invalid date format. Use YYYY-MM-DD"}

    access_token = refresh_google_token(user)

    # Pass full user object (not just email)
    files = scan_attachments(from_dt, to_dt, access_token, user)

    return {"message": f"Scanned and saved {len(files)} file(s)", "files": files}
