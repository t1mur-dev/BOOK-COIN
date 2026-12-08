"""Server-side, idempotent BookCoin accounting helpers."""
from decimal import Decimal
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from ..models import CoinLedger

BASE_COIN = Decimal("1.00")

def balance_for(db: Session, user_id: int) -> Decimal:
    value = db.scalar(select(func.coalesce(func.sum(CoinLedger.amount), 0)).where(CoinLedger.user_id == user_id))
    return Decimal(str(value))

def award_approved_reading(db: Session, *, user_id: int, reading_id: int) -> bool:
    """Award exactly once. Caller must validate review/questions and own transaction."""
    key = f"book-complete:{reading_id}"
    existing = db.scalar(select(CoinLedger.id).where(CoinLedger.idempotency_key == key))
    if existing:
        return False
    db.add(CoinLedger(user_id=user_id, amount=BASE_COIN, reason="approved_book", idempotency_key=key))
    db.flush()
    return True
