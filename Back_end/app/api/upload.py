from fastapi import APIRouter, UploadFile, File, Depends
from typing import List
import os
from app.utils.paths import TEMP_DIR
from app.services.metadata import log_file_metadata
from app.models.user import User
from app.deps.auth import get_current_user

router = APIRouter()

@router.post("/")
async def upload_files(
    files: List[UploadFile] = File(...),
    user: User = Depends(get_current_user)
):
    os.makedirs(TEMP_DIR, exist_ok=True)

    # Clear TEMP_DIR before saving new files
    for f in os.listdir(TEMP_DIR):
        path = os.path.join(TEMP_DIR, f)
        if os.path.isfile(path):
            os.remove(path)
    print(" TEMP_DIR cleaned before upload.")

    saved_files = []

    for file in files:
        file_path = os.path.join(TEMP_DIR, file.filename)
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)

        # You can log metadata here if needed later
        saved_files.append(file.filename)

    return {"message": f"Uploaded {len(saved_files)} file(s)", "files": saved_files}
