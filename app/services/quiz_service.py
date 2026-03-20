from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List

from app.repositories import quiz_repository
from app.schemas.quiz import QuizCreate, QuizUpdate
from app.models.user import User

def create_new_quiz(db: Session, quiz_create: QuizCreate, creator: User):
    return quiz_repository.create_user_quiz(db, quiz_create, creator.id)

def get_quiz_by_id(db: Session, quiz_id: int):
    quiz = quiz_repository.get_quiz(db, quiz_id)
    if not quiz:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found")
    return quiz

def get_all_quizzes(db: Session, skip: int = 0, limit: int = 100, active_only: bool = True):
    return quiz_repository.get_quizzes(db, skip, limit, active_only)

def update_existing_quiz(db: Session, quiz_id: int, quiz_update: QuizUpdate, current_user: User):
    quiz = quiz_repository.get_quiz(db, quiz_id)
    if not quiz:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found")
    if quiz.creator_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this quiz")
    return quiz_repository.update_quiz(db, quiz_id, quiz_update)

def delete_existing_quiz(db: Session, quiz_id: int, current_user: User):
    quiz = quiz_repository.get_quiz(db, quiz_id)
    if not quiz:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found")
    if quiz.creator_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this quiz")
    quiz_repository.delete_quiz(db, quiz_id)
    return {"message": "Quiz deleted successfully"}

def get_quiz_analytics(db: Session, quiz_id: int, current_user: User):
    """Get analytics data for a specific quiz."""
    quiz = quiz_repository.get_quiz(db, quiz_id)
    if not quiz:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found")
    if quiz.creator_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view analytics")

    from sqlalchemy import func, avg
    from app.models.attempt import Attempt

    # Get attempt statistics
    stats = db.query(
        func.count(Attempt.id).label("total_attempts"),
        func.count(func.distinct(Attempt.user_id)).label("unique_users"),
        func.avg(Attempt.score).label("avg_score"),
        func.max(Attempt.score).label("max_score"),
        func.min(Attempt.score).label("min_score")
    ).filter(Attempt.quiz_id == quiz_id).first()
    
    # Get score distribution
    score_distribution = db.query(
        func.floor(Attempt.score / 5).label("score_bucket"),
        func.count().label("count")
    ).filter(
        Attempt.quiz_id == quiz_id,
        Attempt.score.isnot(None)
    ).group_by("score_bucket").order_by("score_bucket").all()
    
    # Get recent attempts
    recent_attempts = db.query(Attempt).filter(
        Attempt.quiz_id == quiz_id
    ).order_by(Attempt.submitted_at.desc()).limit(10).all()
    
    return {
        "quiz_id": quiz_id,
        "quiz_title": quiz.title,
        "total_attempts": stats.total_attempts or 0,
        "unique_users": stats.unique_users or 0,
        "avg_score": round(stats.avg_score, 2) if stats.avg_score else 0,
        "max_score": stats.max_score or 0,
        "min_score": stats.min_score or 0,
        "score_distribution": [{"bucket": b * 5, "count": c} for b, c in score_distribution],
        "recent_attempts": [
            {
                "id": a.id,
                "user_id": a.user_id,
                "score": a.score,
                "submitted_at": a.submitted_at
            } for a in recent_attempts
        ]
    }
