# app/api/analytics.py

from fastapi import APIRouter
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import SessionLocal
from app.models.file import FileMeta

router = APIRouter()

@router.get("/class-distribution")
def class_distribution():
    db: Session = SessionLocal()
    results = db.query(FileMeta.label, func.count(FileMeta.id))\
                .group_by(FileMeta.label).all()
    db.close()

    return [{"label": r[0], "count": r[1]} for r in results]

@router.get("/confidence-stats")
def confidence_stats():
    db: Session = SessionLocal()
    result = db.query(
        func.avg(FileMeta.confidence),
        func.min(FileMeta.confidence),
        func.max(FileMeta.confidence)
    ).first()
    db.close()

    return {
        "average": result[0],
        "min": result[1],
        "max": result[2]
    }

@router.get("/source-distribution")
def source_distribution():
    db: Session = SessionLocal()
    results = db.query(FileMeta.source, func.count(FileMeta.id))\
                .group_by(FileMeta.source).all()
    db.close()

    return [{"source": r[0], "count": r[1]} for r in results]

@router.get("/timeline")
def timeline_stats():
    db: Session = SessionLocal()
    results = db.query(
        func.strftime("%Y-%m-%d", FileMeta.added_at),
        func.count(FileMeta.id)
    ).group_by(func.strftime("%Y-%m-%d", FileMeta.added_at)).all()
    db.close()

    return [{"date": r[0], "count": r[1]} for r in results]
