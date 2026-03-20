from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.question import Question
from app.schemas.question import QuestionCreate, QuestionUpdate

def get_question(db: Session, question_id: int):
    return db.query(Question).filter(Question.id == question_id).first()

def get_questions_by_quiz_id(db: Session, quiz_id: int):
    return db.query(Question).filter(Question.quiz_id == quiz_id).all()

def create_quiz_question(db: Session, question: QuestionCreate, quiz_id: int):
    db_question = Question(quiz_id=quiz_id, text=question.text)
    db.add(db_question)
    db.commit()
    db.refresh(db_question)
    return db_question

def update_question(db: Session, question_id: int, question_update: QuestionUpdate):
    db_question = db.query(Question).filter(Question.id == question_id).first()
    if db_question:
        update_data = question_update.model_dump(exclude_unset=True)
        if "text" in update_data:
            db_question.text = update_data["text"]
        db.add(db_question)
        db.commit()
        db.refresh(db_question)
    return db_question

def delete_question(db: Session, question_id: int):
    db_question = db.query(Question).filter(Question.id == question_id).first()
    if db_question:
        db.delete(db_question)
        db.commit()
    return db_question
