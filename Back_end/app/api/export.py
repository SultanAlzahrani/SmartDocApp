# app/api/export.py

from fastapi import APIRouter, Response, HTTPException
import csv
import io
import os
import zipfile
from app.core.database import SessionLocal
from app.models.file import FileMeta

router = APIRouter()

@router.get("/csv")
def export_metadata_csv():
    db = SessionLocal()
    files = db.query(FileMeta).all()
    db.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["filename", "label", "confidence", "source", "storage", "added_at"])

    for f in files:
        writer.writerow([f.filename, f.label, f.confidence, f.source, f.storage, f.added_at])

    return Response(content=output.getvalue(), media_type="text/csv")

@router.get("/download/{filename}")
def download_file(filename: str):
    local_path = None

    # Check local folders
    base = "classified"
    for root, dirs, files in os.walk(base):
        if filename in files:
            local_path = os.path.join(root, filename)
            break

    if not local_path or not os.path.exists(local_path):
        raise HTTPException(status_code=404, detail="File not found")

    with open(local_path, "rb") as f:
        content = f.read()

    return Response(content, media_type="application/octet-stream", headers={
        "Content-Disposition": f"attachment; filename={filename}"
    })

@router.get("/download/all")
def download_all():
    zip_io = io.BytesIO()
    with zipfile.ZipFile(zip_io, mode="w", compression=zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk("classified"):
            for file in files:
                path = os.path.join(root, file)
                arcname = os.path.relpath(path, "classified")
                zipf.write(path, arcname)

    zip_io.seek(0)
    return Response(zip_io.read(), media_type="application/zip", headers={
        "Content-Disposition": "attachment; filename=classified_files.zip"
    })
