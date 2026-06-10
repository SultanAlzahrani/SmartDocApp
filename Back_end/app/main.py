# app/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth, upload, classify, gmail, files, storage, analytics, export, reprocess, notifications, config
from app.core.database import init_db
from app.scheduler.auto_scan import start_scheduler  


app = FastAPI(title="SmartDocApp API")

# CORS: Allow React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  
    allow_credentials=True,                  
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize DB
init_db()

# Register API routers
app.include_router(upload.router, prefix="/upload", tags=["Upload"])
app.include_router(gmail.router, prefix="/gmail", tags=["Gmail"])
app.include_router(classify.router, prefix="/classify", tags=["Classification"])
app.include_router(storage.router, prefix="/store", tags=["Storage"])
app.include_router(files.router, prefix="/files", tags=["Files"])
app.include_router(analytics.router, prefix="/analytics", tags=["Dashboard"])
app.include_router(export.router, prefix="/export", tags=["Export"])
# app.include_router(reprocess.router, prefix="/reprocess", tags=["Reclassification"])
app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(notifications.router, prefix="/notifications", tags=["Notifications"])
app.include_router(config.router, tags=["Config"]) 


# Start scheduler
start_scheduler()