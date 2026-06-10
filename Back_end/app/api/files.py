import os
import time
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, HTTPException, Query, Body
from fastapi.responses import FileResponse
from pydantic import BaseModel
from app.core.database import SessionLocal
from app.models.file import FileMeta

router = APIRouter()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLASSIFIED_FOLDER = os.path.abspath(os.path.join(BASE_DIR, "..", "classified"))

# ==== GET: List folders ====
@router.get("/folders")
def list_folders():
    folders = []
    for root, dirs, _ in os.walk(CLASSIFIED_FOLDER):
        for d in dirs:
            rel_path = os.path.relpath(os.path.join(root, d), CLASSIFIED_FOLDER)
            folders.append(rel_path.replace("\\", "/"))
    return folders

# ==== GET: List files in a folder ====
@router.get("/folder-files")
def list_files_in_folder(folder: Optional[str] = Query("")):
    target_path = os.path.join(CLASSIFIED_FOLDER, folder)
    if not os.path.exists(target_path) or not os.path.isdir(target_path):
        raise HTTPException(status_code=404, detail="Folder not found")

    matched_files = []
    for root, _, files in os.walk(target_path):
        for f in files:
            abs_path = os.path.join(root, f)
            rel_path = os.path.relpath(abs_path, CLASSIFIED_FOLDER)
            matched_files.append({
                "filename": f,
                "path": rel_path.replace("\\", "/"),
                "label": os.path.relpath(root, CLASSIFIED_FOLDER).replace("\\", "/") or "root",
                "source": "Classified Folder",
                "storage": "local",
                "added_at": datetime.fromtimestamp(os.path.getmtime(abs_path)).strftime("%Y-%m-%d %H:%M:%S")
            })

    return matched_files

# ==== GET: Download file ====
@router.get("/download/{file_path:path}")
def download_file(file_path: str, view: bool = Query(False)):
    safe_path = os.path.normpath(file_path)
    if ".." in safe_path.split(os.path.sep):
        raise HTTPException(status_code=400, detail="Invalid file path")

    abs_file_path = os.path.join(CLASSIFIED_FOLDER, safe_path)

    if not os.path.isfile(abs_file_path):
        raise HTTPException(status_code=404, detail="File not found")

    disposition = "inline" if view else "attachment"
    return FileResponse(
        path=abs_file_path,
        filename=os.path.basename(abs_file_path),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'{disposition}; filename="{os.path.basename(abs_file_path)}"'
        }
    )

# ==== DELETE: Clear file logs from DB ====
@router.delete("/clear-logs")
def clear_file_logs():
    db = SessionLocal()
    try:
        deleted = db.query(FileMeta).delete()
        db.commit()
        return {"message": f"✅ Deleted {deleted} file log entries."}
    finally:
        db.close()

# ==== POST: Delete files by mode ====
class DeleteRequest(BaseModel):
    mode: str  # 'single', 'all', 'older_than', 'range'
    path: Optional[str] = None
    days: Optional[int] = None
    from_date: Optional[str] = None
    to_date: Optional[str] = None

@router.post("/delete")
def delete_files(payload: DeleteRequest):
    removed = []
    now = time.time()

    def delete_if(path):
        if os.path.exists(path) and os.path.isfile(path):
            os.remove(path)
            removed.append(os.path.relpath(path, CLASSIFIED_FOLDER))

    if payload.mode == "single" and payload.path:
        delete_if(os.path.join(CLASSIFIED_FOLDER, payload.path))

    elif payload.mode == "all":
        for root, _, files in os.walk(CLASSIFIED_FOLDER):
            for f in files:
                delete_if(os.path.join(root, f))

    elif payload.mode == "older_than" and payload.days is not None:
        threshold = now - payload.days * 86400
        for root, _, files in os.walk(CLASSIFIED_FOLDER):
            for f in files:
                full_path = os.path.join(root, f)
                if os.path.getmtime(full_path) < threshold:
                    delete_if(full_path)

    elif payload.mode == "range" and payload.from_date and payload.to_date:
        try:
            start = time.mktime(datetime.strptime(payload.from_date, "%Y-%m-%d").timetuple())
            end = time.mktime((datetime.strptime(payload.to_date, "%Y-%m-%d") + timedelta(days=1)).timetuple()) - 1
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD.")
        for root, _, files in os.walk(CLASSIFIED_FOLDER):
            for f in files:
                full_path = os.path.join(root, f)
                mod = os.path.getmtime(full_path)
                if start <= mod <= end:
                    delete_if(full_path)

    return {
        "deleted": len(removed),
        "paths": removed
    }
