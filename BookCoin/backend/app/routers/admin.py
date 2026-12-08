"""Admin reporting routes. Add role-based authorization before production use."""
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User, Book, Reading, CoinLedger, RewardRequest

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/summary")
def summary(db: Session = Depends(get_db)):
    return {
        "students": db.scalar(select(func.count(User.id)).where(User.role == "student")) or 0,
        "active_books": db.scalar(select(func.count(Book.id)).where(Book.is_active.is_(True))) or 0,
        "readings": db.scalar(select(func.count(Reading.id))) or 0,
        "approved_readings": db.scalar(select(func.count(Reading.id)).where(Reading.status == "approved")) or 0,
        "coins_issued": str(db.scalar(select(func.coalesce(func.sum(CoinLedger.amount), 0))) or 0),
        "pending_rewards": db.scalar(select(func.count(RewardRequest.id)).where(RewardRequest.status == "pending")) or 0,
    }
