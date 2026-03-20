from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.dependencies import get_current_creator_user
from app.schemas.question import QuestionCreate, QuestionInDB, QuestionUpdate
from app.schemas.option import OptionCreate, OptionInDB, OptionUpdate
from app.services import question_service
from app.repositories import option_repository # For direct option management if needed
from app.models.user import User

router = APIRouter()

@router.post("/quizzes/{quiz_id}/questions", response_model=QuestionInDB, status_code=status.HTTP_201_CREATED)
async def create_question_for_quiz(
    quiz_id: int,
    question_create: QuestionCreate,
    current_user: User = Depends(get_current_creator_user),
    db: Session = Depends(get_db)
):
    return question_service.create_new_question(db, question_create, quiz_id, current_user)

@router.get("/quizzes/{quiz_id}/questions", response_model=List[QuestionInDB])
async def read_questions_for_quiz(
    quiz_id: int,
    db: Session = Depends(get_db)
):
    return question_service.get_questions_for_quiz(db, quiz_id)

@router.get("/questions/{question_id}", response_model=QuestionInDB)
async def read_question(question_id: int, db: Session = Depends(get_db)):
    return question_service.get_question_by_id(db, question_id)

@router.put("/questions/{question_id}", response_model=QuestionInDB)
async def update_question(
    question_id: int,
    question_update: QuestionUpdate,
    current_user: User = Depends(get_current_creator_user),
    db: Session = Depends(get_db)
):
    return question_service.update_existing_question(db, question_id, question_update, current_user)

@router.delete("/questions/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_question(
    question_id: int,
    current_user: User = Depends(get_current_creator_user),
    db: Session = Depends(get_db)
):
    question_service.delete_existing_question(db, question_id, current_user)
    return {"message": "Question deleted successfully"}

# Endpoints for direct option management (if needed, otherwise can be removed)
@router.post("/questions/{question_id}/options", response_model=OptionInDB, status_code=status.HTTP_201_CREATED)
async def create_option_for_question(
    question_id: int,
    option_create: OptionCreate,
    current_user: User = Depends(get_current_creator_user),
    db: Session = Depends(get_db)
):
    # This logic could be moved to question_service or option_service
    question = question_service.get_question_by_id(db, question_id) # Check if question exists and user has access
    if question.quiz.creator_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to add options to this question")
    
    # Ensure at least one correct option
    existing_options = option_repository.get_options_by_question_id(db, question_id)
    if not option_create.is_correct and not any(opt.is_correct for opt in existing_options if opt.id != option_create.id):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="At least one option must be correct")

    return option_repository.create_question_option(db, option_create, question_id)

@router.put("/options/{option_id}", response_model=OptionInDB)
async def update_option(
    option_id: int,
    option_update: OptionUpdate,
    current_user: User = Depends(get_current_creator_user),
    db: Session = Depends(get_db)
):
    db_option = option_repository.get_option(db, option_id)
    if not db_option:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Option not found")
    
    question = db_option.question
    if question.quiz.creator_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this option")
    
    # Logic to ensure at least one correct option after update
    if option_update.is_correct is False:
        # Check if this is the only correct option for the question
        other_correct_options = [
            opt for opt in option_repository.get_options_by_question_id(db, db_option.question_id)
            if opt.is_correct and opt.id != option_id
        ]
        if not other_correct_options:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot unmark the only correct option. At least one option must be correct.")

    return option_repository.update_option(db, option_id, option_update)

@router.delete("/options/{option_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_option(
    option_id: int,
    current_user: User = Depends(get_current_creator_user),
    db: Session = Depends(get_db)
):
    db_option = option_repository.get_option(db, option_id)
    if not db_option:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Option not found")
    
    question = db_option.question
    if question.quiz.creator_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this option")
    
    # Ensure at least one correct option remains after deletion
    other_options = option_repository.get_options_by_question_id(db, db_option.question_id)
    if len(other_options) == 1 and other_options[0].id == option_id and other_options[0].is_correct:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot delete the only correct option. At least one option must be correct.")

    option_repository.delete_option(db, option_id)
    return {"message": "Option deleted successfully"}
