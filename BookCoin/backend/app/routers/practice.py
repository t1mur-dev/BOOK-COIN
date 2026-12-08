"""Universal practice task catalogue (starter API)."""
from datetime import datetime, timezone
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import PracticeTask, PracticeSubmission, User, CoinLedger, PortfolioItem

router = APIRouter(prefix="/practice", tags=["practice"])
TASKS = [
    {"id":"econ-budget-01","field":"Economics","title":"Korxona budjeti","description":"Daromad va xarajatlarni tahlil qiling.","skills":["analysis","planning"]},
    {"id":"econ-bank-01","field":"Economics","title":"Bank kredit qarori","description":"Mijoz riskini berilgan ko‘rsatkichlar asosida baholang.","skills":["finance","decision-making"]},
    {"id":"phil-edit-01","field":"Philology","title":"Matn tahriri","description":"Matndagi uslubiy va grammatik xatolarni aniqlang.","skills":["language","editing"]},
    {"id":"it-debug-01","field":"IT","title":"Algoritmni tekshirish","description":"Berilgan algoritmdagi mantiqiy xatoni toping.","skills":["logic","programming"]},
]

@router.get("/tasks")
def list_tasks(field: str | None = None):
    if field:
        return [task for task in TASKS if task["field"].casefold() == field.casefold()]
    return TASKS


class SubmissionIn(BaseModel):
    user_id: int
    answer_text: str = Field(min_length=20, max_length=12000)
    evidence_url: str = Field(default="", max_length=1000)

class ReviewIn(BaseModel):
    approved: bool
    feedback: str = ""

@router.get("/catalogue")
def task_catalogue(field: str | None = None, db: Session = Depends(get_db)):
    q = select(PracticeTask).where(PracticeTask.is_active == True)
    if field:
        q = q.where(func.lower(PracticeTask.field) == field.lower())
    rows = db.scalars(q.order_by(PracticeTask.field, PracticeTask.title)).all()
    if not rows:
        return TASKS
    return [{"id": x.id, "code": x.code, "field": x.field, "title": x.title,
             "description": x.description, "instructions": x.instructions,
             "skills": x.skills.split(",") if x.skills else [], "coin_reward": str(x.coin_reward)} for x in rows]

@router.post("/tasks", status_code=201)
def create_task(payload: dict, db: Session = Depends(get_db)):
    required = ["code", "field", "title", "description"]
    if any(not payload.get(k) for k in required):
        raise HTTPException(400, "code, field, title va description majburiy")
    if db.scalar(select(PracticeTask).where(PracticeTask.code == payload["code"])):
        raise HTTPException(409, "Task code already exists")
    task = PracticeTask(code=payload["code"], field=payload["field"], title=payload["title"],
        description=payload["description"], instructions=payload.get("instructions", ""),
        expected_output=payload.get("expected_output", ""), skills=",".join(payload.get("skills", [])),
        coin_reward=Decimal(str(payload.get("coin_reward", "1.00"))))
    db.add(task); db.commit(); db.refresh(task)
    return {"id": task.id, "code": task.code}

@router.post("/tasks/{task_id}/submissions", status_code=201)
def submit_task(task_id: int, payload: SubmissionIn, db: Session = Depends(get_db)):
    task = db.get(PracticeTask, task_id)
    if not task or not task.is_active: raise HTTPException(404, "Task topilmadi")
    if not db.get(User, payload.user_id): raise HTTPException(404, "User topilmadi")
    sub = PracticeSubmission(task_id=task_id, user_id=payload.user_id, answer_text=payload.answer_text, evidence_url=payload.evidence_url)
    db.add(sub); db.commit(); db.refresh(sub)
    return {"id": sub.id, "status": sub.status, "message": "Tekshiruvga yuborildi"}

@router.get("/submissions")
def list_user_submissions(user_id: int, db: Session = Depends(get_db)):
    if not db.get(User, user_id): raise HTTPException(404, "User topilmadi")
    rows = db.scalars(select(PracticeSubmission).where(PracticeSubmission.user_id == user_id)
                      .order_by(PracticeSubmission.created_at.desc())).all()
    return [{"id": x.id, "task_id": x.task_id, "status": x.status, "feedback": x.feedback,
             "evidence_url": x.evidence_url} for x in rows]

@router.get("/submissions/{submission_id}")
def get_submission(submission_id: int, db: Session = Depends(get_db)):
    sub = db.get(PracticeSubmission, submission_id)
    if not sub: raise HTTPException(404, "Submission topilmadi")
    return {"id": sub.id, "task_id": sub.task_id, "user_id": sub.user_id, "status": sub.status, "feedback": sub.feedback, "answer_text": sub.answer_text, "evidence_url": sub.evidence_url}

@router.post("/submissions/{submission_id}/review")
def review_submission(submission_id: int, payload: ReviewIn, db: Session = Depends(get_db)):
    sub = db.get(PracticeSubmission, submission_id)
    if not sub: raise HTTPException(404, "Submission topilmadi")
    if sub.status == "approved": return {"status": "approved", "coin_awarded": "0", "message": "Mukofot avval berilgan"}
    sub.feedback = payload.feedback
    sub.reviewed_at = datetime.now(timezone.utc)
    if not payload.approved:
        sub.status = "rejected"; db.commit(); return {"status": sub.status, "coin_awarded": "0"}
    task = db.get(PracticeTask, sub.task_id)
    key = f"practice-submission:{sub.id}"
    exists = db.scalar(select(CoinLedger).where(CoinLedger.idempotency_key == key))
    if not exists:
        db.add(CoinLedger(user_id=sub.user_id, amount=task.coin_reward, reason="approved_practice", idempotency_key=key))
    sub.status = "approved"
    db.add(PortfolioItem(user_id=sub.user_id, item_type="practice", title=task.title, description=payload.feedback, evidence_url=sub.evidence_url))
    db.commit()
    return {"status": sub.status, "coin_awarded": str(task.coin_reward)}
