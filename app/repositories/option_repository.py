from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.option import Option
from app.schemas.option import OptionCreate, OptionUpdate

def get_option(db: Session, option_id: int):
    return db.query(Option).filter(Option.id == option_id).first()

def get_options_by_question_id(db: Session, question_id: int):
    return db.query(Option).filter(Option.question_id == question_id).all()

def create_question_option(db: Session, option: OptionCreate, question_id: int):
    db_option = Option(question_id=question_id, text=option.text, is_correct=option.is_correct)
    db.add(db_option)
    db.commit()
    db.refresh(db_option)
    return db_option

def create_multiple_options(db: Session, options: List[OptionCreate], question_id: int):
    db_options = []
    for option in options:
        db_option = Option(question_id=question_id, text=option.text, is_correct=option.is_correct)
        db.add(db_option)
        db_options.append(db_option)
    db.commit()
    for db_option in db_options:
        db.refresh(db_option)
    return db_options

def update_option(db: Session, option_id: int, option_update: OptionUpdate):
    db_option = db.query(Option).filter(Option.id == option_id).first()
    if db_option:
        update_data = option_update.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_option, key, value)
        db.add(db_option)
        db.commit()
        db.refresh(db_option)
    return db_option

def delete_option(db: Session, option_id: int):
    db_option = db.query(Option).filter(Option.id == option_id).first()
    if db_option:
        db.delete(db_option)
        db.commit()
    return db_option
