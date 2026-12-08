"""Deterministic baseline checks; production moderation should include human review."""
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..models import Question, Review

MIN_REVIEW_LENGTH = 100
MIN_QUESTIONS = 5

def validate_submission(db: Session, reading_id: int) -> tuple[bool, list[str]]:
    errors: list[str] = []
    review = db.scalar(select(Review).where(Review.reading_id == reading_id))
    questions = list(db.scalars(select(Question).where(Question.reading_id == reading_id)).all())
    if not review or len(review.body.strip()) < MIN_REVIEW_LENGTH:
        errors.append(f"Review kamida {MIN_REVIEW_LENGTH} belgidan iborat bo‘lishi kerak")
    if len(questions) < MIN_QUESTIONS:
        errors.append(f"Kamida {MIN_QUESTIONS} ta savol talab qilinadi")
    seen: set[str] = set()
    for q in questions:
        normalized = " ".join(q.prompt.casefold().split())
        if normalized in seen:
            errors.append("Takroriy savol aniqlandi")
            break
        seen.add(normalized)
    return not errors, errors
