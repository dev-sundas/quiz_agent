from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="user", nullable=False) # e.g., "user", "admin", "creator"
    created_at = Column(DateTime, server_default=func.now())

    quizzes = relationship("Quiz", back_populates="creator")
    attempts = relationship("Attempt", back_populates="user")
    token_usages = relationship("TokenUsage", back_populates="user")
    analytics_events = relationship("AnalyticsEvent", back_populates="user")
    quiz_analytics = relationship("QuizAnalytics", back_populates="user")
    role_change_requests = relationship("RoleChangeRequest", foreign_keys="RoleChangeRequest.user_id", back_populates="user")
