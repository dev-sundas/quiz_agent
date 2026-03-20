from pydantic import BaseModel, Field
from typing import List, Optional

class OptionBase(BaseModel):
    text: str = Field(..., min_length=1)
    is_correct: bool = False

class OptionCreate(OptionBase):
    pass

class OptionUpdate(OptionBase):
    text: Optional[str] = None
    is_correct: Optional[bool] = None

class OptionInDB(OptionBase):
    id: int
    question_id: int

    class Config:
        from_attributes = True
