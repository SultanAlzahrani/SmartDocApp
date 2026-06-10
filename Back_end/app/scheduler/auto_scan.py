# app/scheduler/auto_scan.py

from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, timedelta
from app.models.user_settings import UserSettings
from app.models.notification import Notification
from app.services.gmail import scan_attachments
from app.services.google_auth import refresh_google_token
from app.core.database import SessionLocal
from app.models.user import User
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_auto_scan():
    logger.info("🔄 Auto-scan started")
    db = SessionLocal()
    now = datetime.utcnow()
    from_date = now - timedelta(minutes=0.1)
    to_date = now

    settings = db.query(UserSettings).filter_by(auto_scan_enabled=True).all()

    for setting in settings:
        user = db.query(User).filter_by(id=setting.user_id).first()
        if not user:
            continue

        try:
            access_token = refresh_google_token(user)
            scanned_files = scan_attachments(from_date, to_date, access_token, user)
            scanned_count = len(scanned_files)

            message = f"[Auto Scan] {scanned_count} new file(s) scanned from Gmail."

            # Save scan report in notifications table
            notif = Notification(
                user_id=user.id,
                email=user.email,
                message=message
            )
            db.merge(notif)  # Upsert
            db.commit()

            logger.info(f"[{user.email}] ✅ {message}")
        except Exception as e:
            logger.error(f"[{user.email}] ❌ Auto-scan failed: {str(e)}")

    db.close()

def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(run_auto_scan, "interval", minutes=0.1)
    scheduler.start()
    logger.info("🟢 Auto-scan scheduler initialized")
