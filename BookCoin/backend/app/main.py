from decimal import Decimal
from datetime import datetime, timezone
from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from .database import Base, engine, get_db, SessionLocal
from .models import Book, Reading, Review, Question, CoinLedger, RewardRequest, User, PracticeTask, LearningMedia
from .schemas import BookCreate, BookOut, ReadingCreate, ReviewSubmit, QuestionsSubmit, RewardCreate
from .config import settings
from .routers import dashboard, admin, practice, media
from .services.moderation import validate_submission

Base.metadata.create_all(bind=engine)

DEMO_BOOKS = [
    {"title": "Kapital (qisqacha mazmuni)", "author": "K. Marks", "category": "Economics"},
    {"title": "Ijtimoiy tarmoqlar va jamiyat", "author": "Demo muallif", "category": "Sociology"},
    {"title": "Algoritmlar asoslari", "author": "Demo muallif", "category": "IT"},
]
DEMO_MEDIA = [
    {"title": "Makroiqtisodiyotga kirish", "description": "Asosiy tushunchalar: YaIM, inflyatsiya",
     "media_type": "lecture", "category": "Economics", "url": "https://www.youtube.com/", "duration_minutes": 25},
    {"title": "Hujjatli film: Pul tarixi", "description": "Pul qanday paydo bo‘lgan",
     "media_type": "documentary", "category": "Economics", "url": "https://www.youtube.com/", "duration_minutes": 48},
    {"title": "Algoritm debugging amaliyoti", "description": "Video darslik: xatolarni topish",
     "media_type": "video", "category": "IT", "url": "https://www.youtube.com/", "duration_minutes": 15},
]

# Seed a small editable practice catalogue and demo content for a fresh installation.
with SessionLocal() as seed_db:
    from .routers.practice import TASKS
    for item in TASKS:
        if not seed_db.scalar(select(PracticeTask).where(PracticeTask.code == item["id"])):
            seed_db.add(PracticeTask(code=item["id"], field=item["field"], title=item["title"],
                description=item["description"], skills=",".join(item["skills"]),
                instructions="Topshiriqni mustaqil bajaring va yechimingizni izohlang.",
                coin_reward=Decimal("1.00")))
    if not seed_db.scalar(select(Book.id).limit(1)):
        for b in DEMO_BOOKS:
            seed_db.add(Book(**b))
    if not seed_db.scalar(select(LearningMedia.id).limit(1)):
        for m in DEMO_MEDIA:
            seed_db.add(LearningMedia(**m))
    seed_db.commit()

app = FastAPI(title="BookCoin API", version="0.3.0", description="University reading and universal practice MVP")
app.include_router(dashboard.router)
app.include_router(admin.router)
app.include_router(practice.router)
app.include_router(media.router)

WEB_DIR = Path(__file__).parent / "web"
app.mount("/app", StaticFiles(directory=WEB_DIR, html=True), name="web")

@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/app/")

@app.get("/health")
def health():
    return {"status": "ok", "service": "bookcoin-api"}

@app.get("/books", response_model=list[BookOut])
def list_books(db: Session = Depends(get_db)):
    return list(db.scalars(select(Book).where(Book.is_active == True).order_by(Book.title)).all())

@app.post("/books", response_model=BookOut, status_code=201)
def create_book(payload: BookCreate, db: Session = Depends(get_db)):
    # Prototype endpoint: protect with admin authorization before deployment.
    book = Book(**payload.model_dump())
    db.add(book)
    db.commit()
    db.refresh(book)
    return book

@app.post("/readings", status_code=201)
def start_reading(payload: ReadingCreate, db: Session = Depends(get_db)):
    if not db.get(User, payload.user_id):
        raise HTTPException(404, "User not found. Create/import a user first.")
    if not db.get(Book, payload.book_id):
        raise HTTPException(404, "Book not found")
    existing = db.scalar(select(Reading).where(
        Reading.user_id == payload.user_id, Reading.book_id == payload.book_id
    ))
    if existing:
        return {"id": existing.id, "status": existing.status, "message": "Reading already exists"}
    reading = Reading(user_id=payload.user_id, book_id=payload.book_id)
    db.add(reading)
    db.commit()
    db.refresh(reading)
    return {"id": reading.id, "status": reading.status}

@app.get("/me/readings")
def my_readings(user_id: int, db: Session = Depends(get_db)):
    if not db.get(User, user_id):
        raise HTTPException(404, "User not found")
    rows = db.execute(select(Reading, Book).join(Book, Book.id == Reading.book_id)
                      .where(Reading.user_id == user_id).order_by(Reading.started_at.desc())).all()
    out = []
    for reading, book in rows:
        review = db.scalar(select(Review).where(Review.reading_id == reading.id))
        q_count = db.scalar(select(func.count(Question.id)).where(Question.reading_id == reading.id)) or 0
        out.append({"id": reading.id, "book_id": book.id, "title": book.title, "author": book.author,
                    "status": reading.status, "has_review": review is not None,
                    "review_chars": len(review.body) if review else 0, "questions": q_count})
    return out

@app.post("/readings/{reading_id}/review", status_code=201)
def submit_review(reading_id: int, payload: ReviewSubmit, db: Session = Depends(get_db)):
    reading = db.get(Reading, reading_id)
    if not reading:
        raise HTTPException(404, "Reading not found")
    if reading.status == "approved":
        raise HTTPException(409, "Reading already approved")
    review = db.scalar(select(Review).where(Review.reading_id == reading_id))
    if review:
        review.body = payload.body
        review.approved = False
    else:
        review = Review(reading_id=reading_id, body=payload.body)
        db.add(review)
    reading.status = "submitted"
    reading.submitted_at = datetime.now(timezone.utc)
    db.commit()
    return {"message": "Review submitted for moderation", "review_id": review.id}

@app.post("/readings/{reading_id}/questions", status_code=201)
def submit_questions(reading_id: int, payload: QuestionsSubmit, db: Session = Depends(get_db)):
    reading = db.get(Reading, reading_id)
    if not reading:
        raise HTTPException(404, "Reading not found")
    if reading.status == "approved":
        raise HTTPException(409, "Reading already approved")
    # Replace the current question set so resubmission cannot silently duplicate questions.
    db.query(Question).filter(Question.reading_id == reading_id).delete()
    for item in payload.questions:
        db.add(Question(reading_id=reading_id, **item.model_dump()))
    if reading.status == "in_progress":
        reading.status = "submitted"
        reading.submitted_at = datetime.now(timezone.utc)
    db.commit()
    return {"message": "Questions submitted", "count": len(payload.questions)}

@app.post("/readings/{reading_id}/approve")
def approve_reading(reading_id: int, db: Session = Depends(get_db)):
    # Prototype moderation endpoint: protect with admin authorization before deployment.
    reading = db.get(Reading, reading_id)
    if not reading:
        raise HTTPException(404, "Reading not found")
    if reading.status == "approved":
        return {"message": "Already approved; no extra coin issued"}
    ok, errors = validate_submission(db, reading_id)
    if not ok:
        raise HTTPException(400, "; ".join(errors))
    review = db.scalar(select(Review).where(Review.reading_id == reading_id))
    questions = list(db.scalars(select(Question).where(Question.reading_id == reading_id)).all())
    # MVP auto-approves submitted review/questions after this moderator endpoint is called.
    review.approved = True
    for q in questions:
        q.approved = True
    reading.status = "approved"
    reading.approved_at = datetime.now(timezone.utc)
    key = f"book-complete:{reading.id}"
    existing = db.scalar(select(CoinLedger).where(CoinLedger.idempotency_key == key))
    if not existing:
        amount = Decimal(settings.coin_per_approved_book)
        db.add(CoinLedger(user_id=reading.user_id, amount=amount,
                          reason="approved_book", idempotency_key=key))
    db.commit()
    return {"message": "Reading approved", "coin_awarded": str(settings.coin_per_approved_book)}

@app.get("/me/coins")
def coin_balance(user_id: int, db: Session = Depends(get_db)):
    if not db.get(User, user_id):
        raise HTTPException(404, "User not found")
    balance = db.scalar(select(func.coalesce(func.sum(CoinLedger.amount), 0)).where(CoinLedger.user_id == user_id))
    return {"user_id": user_id, "balance": str(balance)}

@app.post("/rewards", status_code=201)
def request_reward(payload: RewardCreate, db: Session = Depends(get_db)):
    if not db.get(User, payload.user_id):
        raise HTTPException(404, "User not found")
    balance = Decimal(str(db.scalar(select(func.coalesce(func.sum(CoinLedger.amount), 0)).where(CoinLedger.user_id == payload.user_id))))
    pending = Decimal(str(db.scalar(select(func.coalesce(func.sum(RewardRequest.amount), 0)).where(
        RewardRequest.user_id == payload.user_id, RewardRequest.status == "pending"
    ))))
    if payload.amount > balance - pending:
        raise HTTPException(400, "Requested reward exceeds available coin balance")
    request = RewardRequest(user_id=payload.user_id, amount=payload.amount, note=payload.note)
    db.add(request)
    db.commit()
    db.refresh(request)
    return {"id": request.id, "status": request.status, "amount": str(request.amount)}

@app.get("/users/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(404, "User not found")
    return {"id": user.id, "full_name": user.full_name, "email": user.email, "role": user.role}

# Development-only bootstrap route. Remove or protect before deployment.
@app.post("/dev/bootstrap-user", status_code=201)
def bootstrap_user(full_name: str, email: str, db: Session = Depends(get_db)):
    existing = db.scalar(select(User).where(User.email == email))
    if existing:
        return {"id": existing.id, "message": "User already exists"}
    user = User(full_name=full_name, email=email, role="student")
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "message": "Development user created"}
