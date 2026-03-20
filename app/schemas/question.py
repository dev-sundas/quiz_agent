from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

from app.schemas.option import OptionInDB, OptionCreate, OptionUpdate

class QuestionBase(BaseModel):
    text: str = Field(..., min_length=3)

class QuestionCreate(QuestionBase):
    options: List[OptionCreate] = Field(..., min_length=2)

class QuestionUpdate(QuestionBase):
    text: Optional[str] = None
    options: Optional[List[OptionUpdate]] = None

class QuestionInDB(QuestionBase):
    id: int
    quiz_id: int
    created_at: datetime
    options: List[OptionInDB]

    class Config:
        from_attributes = True
