# app/api/move.py

from fastapi import APIRouter, HTTPException
import os
import shutil
from app.core.database import SessionLocal
from app.models.file import FileMeta
from app.utils.paths import CLASSIFIED_DIR

router = APIRouter()

@router.post("/")
def move_file(filename: str, new_label: str):
    db = SessionLocal()
    record = db.query(FileMeta).filter(FileMeta.filename == filename).first()

    if not record:
        db.close()
        raise HTTPException(status_code=404, detail="Metadata not found")

    old_label = record.label
    if old_label == new_label:
        db.close()
        return {"message": "No change needed", "filename": filename}

    # Find current path
    old_path = os.path.join(CLASSIFIED_DIR, old_label, filename)
    if not os.path.exists(old_path):
        db.close()
        raise HTTPException(status_code=404, detail="Original file not found")

    # Move to new folder
    new_dir = os.path.join(CLASSIFIED_DIR, new_label)
    os.makedirs(new_dir, exist_ok=True)
    new_path = os.path.join(new_dir, filename)
    shutil.move(old_path, new_path)

    # Update metadata
    record.label = new_label
    db.commit()
    db.close()

    return {"message": f"Moved {filename} → {new_label}", "old_label": old_label}
