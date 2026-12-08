from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User, Reading, CoinLedger
from ..services.coin_service import balance_for

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/student/{user_id}")
def student_dashboard(user_id: int, db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user: raise HTTPException(404, "User not found")
    total = db.scalar(select(func.count(Reading.id)).where(Reading.user_id == user_id)) or 0
    approved = db.scalar(select(func.count(Reading.id)).where(Reading.user_id == user_id, Reading.status == "approved")) or 0
    return {"user_id": user_id, "full_name": user.full_name, "readings_total": total,
            "readings_approved": approved, "coin_balance": str(balance_for(db, user_id))}
