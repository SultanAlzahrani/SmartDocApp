# # app/api/reprocess.py

# from fastapi import APIRouter, HTTPException
# import os
# from app.services.classifier import classify_file
# from app.services.metadata import update_classification
# from app.utils.paths import TEMP_DIR

# router = APIRouter()

# # @router.post("/{filename}")
# # def reclassify_file(filename: str):
# #     file_path = os.path.join(TEMP_DIR, filename)
# #     if not os.path.exists(file_path):
# #         raise HTTPException(status_code=404, detail="File not found")

# #     result = classify_file(file_path)
# #     update_classification(filename, result["class"], result["confidence"])

# #     return {
# #         "filename": filename,
# #         "new_class": result["class"],
# #         "confidence": result["confidence"]
# #     }
