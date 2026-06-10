from fastapi import APIRouter, Depends, Request
import os
import re
from app.services.classifier import classify_file
from app.services.metadata import log_file_metadata
from app.utils.paths import TEMP_DIR
from app.services.storage_local import store_locally
from app.deps.auth import get_current_user
from app.models.user import User

router = APIRouter()

# Strict pattern: 16 lowercase hex characters + underscore + anything else + .pdf
gmail_pattern = re.compile(r"^[a-f0-9]{16}_.+\.pdf$", re.IGNORECASE)

@router.post("/")
def classify_temp_files(request: Request, user: User = Depends(get_current_user)):
    files = os.listdir(TEMP_DIR)
    results = []
    # print("🔍 Request headers:", request.headers)
    # print("🔍 Request URL:", request.url)
    # print("🔍 Request method:", request.method)
    # print("🔍 Request body:", request.body)

    for filename in files:
        file_path = os.path.join(TEMP_DIR, filename)
        result = classify_file(file_path)

        # Store file in classified folder
        stored_filename = store_locally(file_path, result["class"])
        print(f"[STORED] {stored_filename}")

        # Only assign gmail_message_id if pattern matches
        if gmail_pattern.match(filename):
            source_type = "gmail"
            gmail_message_id = filename.split("_")[0]
        else:
            source_type = "upload"
            gmail_message_id = None

        # Log classification to DB
        log_file_metadata(
            filename=stored_filename,
            label=result["class"],
            confidence=result["confidence"],
            source=source_type,
            storage="unclassified",
            user_id=user.id,
            gmail_message_id=gmail_message_id
        )

        results.append({
            "filename": stored_filename,
            "class": result["class"],
            "confidence": result["confidence"]
        })

    return {
        "message": f"Classified {len(results)} file(s)",
        "results": results
    }
