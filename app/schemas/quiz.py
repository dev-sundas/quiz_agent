from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

from app.schemas.question import QuestionInDB, QuestionCreate

class QuizBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=255, description="Quiz title")
    description: Optional[str] = Field(None, max_length=1000, description="Quiz description")
    time_limit: Optional[int] = Field(None, ge=1, description="Time limit in minutes (null = unlimited)")
    max_attempts: Optional[int] = Field(None, ge=1, description="Maximum attempts allowed (null = unlimited)")
    shuffle_questions: bool = Field(False, description="Whether to shuffle questions on each attempt")
    is_active: bool = Field(True, description="Whether the quiz is active and visible to users")

class QuizCreate(QuizBase):
    questions: Optional[List[QuestionCreate]] = None  # Add questions field

class QuizUpdate(QuizBase):
    title: Optional[str] = None
    description: Optional[str] = None
    time_limit: Optional[int] = None
    max_attempts: Optional[int] = None
    shuffle_questions: Optional[bool] = None
    is_active: Optional[bool] = None

class QuizInDB(QuizBase):
    id: int
    creator_id: int
    created_at: datetime
    questions: Optional[List[QuestionInDB]] = None
    attempt_count: Optional[int] = None  # Total attempts across all users

    class Config:
        from_attributes = True

class QuizGenerate(BaseModel):
    topic: str = Field(..., min_length=1, description="Topic for AI quiz generation")
    num_questions: int = Field(..., ge=1, le=50, description="Number of questions to generate")
    difficulty: str = Field(default="medium", description="Difficulty level: easy, medium, or hard")
