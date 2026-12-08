"""Educational films, lectures and video materials API."""
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, HttpUrl
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import LearningMedia, MediaProgress, User

router = APIRouter(prefix="/media", tags=["cinema-and-video"])

class MediaCreate(BaseModel):
    title: str = Field(min_length=2, max_length=300)
    description: str = ""
    media_type: str = "video"
    category: str = "General"
    url: str = Field(min_length=8, max_length=1000)
    duration_minutes: int | None = Field(default=None, ge=1)

class ProgressIn(BaseModel):
    user_id: int
    watched_minutes: int = Field(ge=0)
    completed: bool = False

@router.get("")
def list_media(media_type: str | None = None, category: str | None = None, db: Session = Depends(get_db)):
    q = select(LearningMedia).where(LearningMedia.is_active == True)
    if media_type: q = q.where(LearningMedia.media_type == media_type)
    if category: q = q.where(LearningMedia.category == category)
    rows = db.scalars(q.order_by(LearningMedia.created_at.desc())).all()
    return [{"id": x.id, "title": x.title, "description": x.description,
             "media_type": x.media_type, "category": x.category, "url": x.url,
             "duration_minutes": x.duration_minutes} for x in rows]

@router.post("", status_code=201)
def add_media(payload: MediaCreate, db: Session = Depends(get_db)):
    if payload.media_type not in {"video", "film", "lecture", "documentary"}:
        raise HTTPException(400, "media_type: video, film, lecture yoki documentary bo‘lishi kerak")
    item = LearningMedia(**payload.model_dump())
    db.add(item); db.commit(); db.refresh(item)
    return {"id": item.id, "title": item.title}

@router.post("/{media_id}/progress")
def save_progress(media_id: int, payload: ProgressIn, db: Session = Depends(get_db)):
    item = db.get(LearningMedia, media_id)
    if not item or not item.is_active: raise HTTPException(404, "Material topilmadi")
    if not db.get(User, payload.user_id): raise HTTPException(404, "User topilmadi")
    row = db.scalar(select(MediaProgress).where(MediaProgress.user_id == payload.user_id, MediaProgress.media_id == media_id))
    if not row:
        row = MediaProgress(user_id=payload.user_id, media_id=media_id)
        db.add(row)
    # New rows have no column defaults applied until flush, so treat None as 0 / False.
    row.watched_minutes = max(row.watched_minutes or 0, payload.watched_minutes)
    row.completed = bool(row.completed) or payload.completed
    row.updated_at = datetime.now(timezone.utc)
    db.commit()
    return {"media_id": media_id, "watched_minutes": row.watched_minutes, "completed": row.completed,
            "note": "Ko‘rish progressi saqlandi; media ko‘rishning o‘zi avtomatik coin bermaydi."}

@router.get("/progress/{user_id}")
def user_progress(user_id: int, db: Session = Depends(get_db)):
    if not db.get(User, user_id): raise HTTPException(404, "User topilmadi")
    rows = db.scalars(select(MediaProgress).where(MediaProgress.user_id == user_id)).all()
    return [{"media_id": x.media_id, "watched_minutes": x.watched_minutes, "completed": x.completed} for x in rows]
