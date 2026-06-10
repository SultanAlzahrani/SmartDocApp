# app/services/metadata.py

from app.core.database import SessionLocal
from app.models.file import FileMeta

from app.core.database import SessionLocal
from app.models.file import FileMeta

def log_file_metadata(filename, label, confidence, source, storage, user_id=None, gmail_message_id=None):
    print("[DEBUG] Logging metadata with:")
    print(f"  filename={filename}")
    print(f"  label={label}")
    print(f"  confidence={confidence}")
    print(f"  source={source}")
    print(f"  storage={storage}")
    print(f"  user_id={user_id}")
    print(f"  gmail_message_id={gmail_message_id}")

    db = SessionLocal()
    file_record = FileMeta(
        filename=filename,
        label=label,
        confidence=confidence,
        source=source,
        storage=storage,
        user_id=user_id,
        gmail_message_id=gmail_message_id
    )

    print(f"[DEBUG] FileMeta object: {file_record}")
    print(f"[DEBUG] file_record.user_id = {file_record.user_id}")
    print(f"[DEBUG] file_record.gmail_message_id = {file_record.gmail_message_id}")

    db.add(file_record)
    db.commit()
    db.close()
