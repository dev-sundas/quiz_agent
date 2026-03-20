from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timezone

from app.models.attempt import Attempt
from app.schemas.attempt import AttemptCreate

def get_attempt(db: Session, attempt_id: int):
    return db.query(Attempt).filter(Attempt.id == attempt_id).first()

def get_active_attempt_for_user_and_quiz(db: Session, user_id: int, quiz_id: int):
    return db.query(Attempt).filter(
        Attempt.user_id == user_id,
        Attempt.quiz_id == quiz_id,
        Attempt.end_time == None # Active attempt has no end_time
    ).first()

def get_last_attempt_number_for_user_and_quiz(db: Session, user_id: int, quiz_id: int):
    last_attempt = db.query(Attempt).filter(
        Attempt.user_id == user_id,
        Attempt.quiz_id == quiz_id
    ).order_by(Attempt.attempt_number.desc()).first()
    return last_attempt.attempt_number if last_attempt else 0

def get_attempt_count_by_user_and_quiz(db: Session, user_id: int, quiz_id: int) -> int:
    """Get total number of attempts by a user for a specific quiz."""
    return db.query(Attempt).filter(
        Attempt.user_id == user_id,
        Attempt.quiz_id == quiz_id
    ).count()

def create_attempt(db: Session, quiz_id: int, user_id: int, attempt_number: int):
    db_attempt = Attempt(
        quiz_id=quiz_id,
        user_id=user_id,
        attempt_number=attempt_number,
        start_time=datetime.now(timezone.utc)
    )
    db.add(db_attempt)
    db.commit()
    db.refresh(db_attempt)
    return db_attempt

def update_attempt_score_and_end_time(db: Session, attempt_id: int, score: int):
    db_attempt = db.query(Attempt).filter(Attempt.id == attempt_id).first()
    if db_attempt:
        db_attempt.score = score
        db_attempt.end_time = datetime.now(timezone.utc)
        db_attempt.submitted_at = datetime.now(timezone.utc)
        db.add(db_attempt)
        db.commit()
        db.refresh(db_attempt)
    return db_attempt
