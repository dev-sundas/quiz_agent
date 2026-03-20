from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List

from app.repositories import question_repository, option_repository
from app.schemas.question import QuestionCreate, QuestionUpdate
from app.schemas.option import OptionCreate
from app.models.user import User
from app.models.quiz import Quiz

def create_new_question(db: Session, question_create: QuestionCreate, quiz_id: int, current_user: User):
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found")
    if quiz.creator_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to add questions to this quiz")

    if not any(option.is_correct for option in question_create.options):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="At least one option must be correct")

    db_question = question_repository.create_quiz_question(db, question_create, quiz_id)
    option_repository.create_multiple_options(db, question_create.options, db_question.id)
    db.refresh(db_question)
    return db_question

def get_question_by_id(db: Session, question_id: int):
    question = question_repository.get_question(db, question_id)
    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")
    return question

def get_questions_for_quiz(db: Session, quiz_id: int):
    return question_repository.get_questions_by_quiz_id(db, quiz_id)

def update_existing_question(db: Session, question_id: int, question_update: QuestionUpdate, current_user: User):
    db_question = question_repository.get_question(db, question_id)
    if not db_question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")
    
    quiz = db_question.quiz
    if quiz.creator_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this question")

    if question_update.options:
        if not any(option.is_correct for option in question_update.options):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="At least one option must be correct")
        # Delete old options and create new ones
        for old_option in db_question.options:
            option_repository.delete_option(db, old_option.id)
        option_repository.create_multiple_options(db, question_update.options, db_question.id)
        
    return question_repository.update_question(db, question_id, question_update)

def delete_existing_question(db: Session, question_id: int, current_user: User):
    db_question = question_repository.get_question(db, question_id)
    if not db_question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")
    
    quiz = db_question.quiz
    if quiz.creator_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this question")
    
    question_repository.delete_question(db, question_id)
    return {"message": "Question deleted successfully"}
