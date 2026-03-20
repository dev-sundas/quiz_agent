from sqlalchemy.orm import Session, joinedload
from typing import List, Optional

from app.models.quiz import Quiz
from app.models.question import Question
from app.models.option import Option
from app.schemas.quiz import QuizCreate, QuizUpdate

def get_quiz(db: Session, quiz_id: int):
    return db.query(Quiz).options(
        joinedload(Quiz.questions).joinedload(Question.options)
    ).filter(Quiz.id == quiz_id).first()

def get_quizzes(db: Session, skip: int = 0, limit: int = 100, active_only: bool = True):
    """
    Get quizzes with optional active-only filter.
    
    Args:
        db: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return
        active_only: If True, only return active quizzes (default: True)
    """
    query = db.query(Quiz).options(
        joinedload(Quiz.questions).joinedload(Question.options)
    )
    
    if active_only:
        query = query.filter(Quiz.is_active == True)
    
    return query.offset(skip).limit(limit).all()

def create_user_quiz(db: Session, quiz: QuizCreate, creator_id: int):
    # Create the quiz
    db_quiz = Quiz(
        title=quiz.title,
        description=quiz.description,
        creator_id=creator_id,
        time_limit=quiz.time_limit,
        max_attempts=quiz.max_attempts,
        shuffle_questions=quiz.shuffle_questions,
        is_active=quiz.is_active
    )
    db.add(db_quiz)
    db.commit()
    db.refresh(db_quiz)

    # Create questions and options if provided
    if quiz.questions:
        for question_data in quiz.questions:
            # Create question
            db_question = Question(
                text=question_data.text,
                quiz_id=db_quiz.id
            )
            db.add(db_question)
            db.commit()
            db.refresh(db_question)

            # Create options
            if question_data.options:
                for option_data in question_data.options:
                    db_option = Option(
                        text=option_data.text,
                        is_correct=option_data.is_correct,
                        question_id=db_question.id
                    )
                    db.add(db_option)
                db.commit()

    # Reload quiz with questions
    return get_quiz(db, db_quiz.id)

def update_quiz(db: Session, quiz_id: int, quiz_update: QuizUpdate):
    db_quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if db_quiz:
        update_data = quiz_update.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_quiz, key, value)
        db.add(db_quiz)
        db.commit()
        db.refresh(db_quiz)
    return db_quiz

def delete_quiz(db: Session, quiz_id: int):
    db_quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if db_quiz:
        db.delete(db_quiz)
        db.commit()
    return db_quiz
