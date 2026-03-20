from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

from app.schemas.question import QuestionInDB
from app.schemas.option import OptionInDB

class AttemptAnswerBase(BaseModel):
    question_id: int
    option_id: int

class AttemptAnswerCreate(AttemptAnswerBase):
    pass

class AttemptAnswerInDB(AttemptAnswerBase):
    id: int
    attempt_id: int

    class Config:
        from_attributes = True

class AttemptBase(BaseModel):
    quiz_id: int
    user_id: int
    score: int = 0
    attempt_number: int = 1
    start_time: datetime
    end_time: Optional[datetime] = None
    submitted_at: Optional[datetime] = None

class AttemptCreate(BaseModel):
    quiz_id: int

class AttemptSubmit(BaseModel):
    answers: List[AttemptAnswerCreate]

class AttemptInDB(AttemptBase):
    id: int
    answers: List[AttemptAnswerInDB] = []

    class Config:
        from_attributes = True

# New schemas for detailed attempt results
class AttemptResultOption(BaseModel):
    id: int
    question_id: int
    text: str
    is_correct: bool
    is_selected: bool = False

    class Config:
        from_attributes = True

class AttemptResultQuestion(BaseModel):
    id: int
    text: str
    options: List[AttemptResultOption]
    is_correct: bool = False # Whether the user answered this question correctly

class AttemptResultInDB(AttemptBase):
    id: int
    quiz_title: str
    questions: List[AttemptResultQuestion] = []

    class Config:
        from_attributes = True

class AttemptSummary(BaseModel):
    id: int
    quiz_title: str
    score: int
    submitted_at: Optional[datetime]

    class Config:
        from_attributes = True