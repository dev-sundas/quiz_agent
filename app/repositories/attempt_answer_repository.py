from sqlalchemy.orm import Session
from typing import List

from app.models.attempt_answer import AttemptAnswer
from app.schemas.attempt import AttemptAnswerCreate

def create_attempt_answer(db: Session, attempt_id: int, question_id: int, option_id: int):
    db_answer = AttemptAnswer(attempt_id=attempt_id, question_id=question_id, option_id=option_id)
    db.add(db_answer)
    db.commit()
    db.refresh(db_answer)
    return db_answer

def create_multiple_attempt_answers(db: Session, attempt_id: int, answers: List[AttemptAnswerCreate]):
    db_answers = []
    for answer in answers:
        db_answer = AttemptAnswer(attempt_id=attempt_id, question_id=answer.question_id, option_id=answer.option_id)
        db.add(db_answer)
        db_answers.append(db_answer)
    db.commit()
    for db_answer in db_answers:
        db.refresh(db_answer)
    return db_answers

def get_attempt_answers_by_attempt_id(db: Session, attempt_id: int):
    return db.query(AttemptAnswer).filter(AttemptAnswer.attempt_id == attempt_id).all()
