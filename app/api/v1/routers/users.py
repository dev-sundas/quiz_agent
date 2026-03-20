from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.dependencies import get_db, get_current_user
from app.models.user import User
from app.schemas.attempt import AttemptSummary
from app.schemas.user import UserInDB
from app.services.quiz_taking_service import QuizTakingService

router = APIRouter()

@router.get("/me", response_model=UserInDB)
async def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.get("/me/attempts", response_model=list[AttemptSummary])
def get_my_attempts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = 0,
    limit: int = 100,
):
    """
    Retrieve all attempts for the current user.
    """
    quiz_taking_service = QuizTakingService(db)
    attempts = quiz_taking_service.get_user_attempts(
        user_id=current_user.id, skip=skip, limit=limit
    )
    return attempts
