# app/api/storage.py

from fastapi import APIRouter, Query
import os
from app.services.storage_local import store_locally
from app.services.storage_drive import store_on_drive
from app.core.database import SessionLocal
from app.models.file import FileMeta
import shutil

TEMP_DIR = os.path.join(os.getcwd(), "temp")

router = APIRouter()

@router.post("/")
def store_files(destination: str = Query(..., enum=["local", "drive"])):
    db = SessionLocal()
    files = db.query(FileMeta).filter(FileMeta.label != "Unclassified").all()
    stored = []

    for f in files:
        file_path = os.path.join("temp", f.filename)
        if not os.path.exists(file_path):
            continue

        if destination == "local":
            store_locally(file_path, f.label)
            f.storage = "local"
        else:
            store_on_drive(file_path, f.label)
            f.storage = "drive"

        stored.append(f.filename)
        db.commit()

    db.close()
    # After storing all files
    shutil.rmtree(TEMP_DIR, ignore_errors=True)
    os.makedirs(TEMP_DIR, exist_ok=True)
    return {
        "message": f"Stored {len(stored)} file(s) to {destination}",
        "files": stored
    }
