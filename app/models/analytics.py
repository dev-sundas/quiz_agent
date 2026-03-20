"""
Analytics Models

Tracks user activity, quiz performance, and system usage metrics.
"""

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Float, Boolean, JSON, Text
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class AnalyticsEvent(Base):
    """General analytics events tracking."""

    __tablename__ = "analytics_events"

    id = Column(Integer, primary_key=True, index=True)
    
    # User who triggered the event
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    
    # Event type (quiz_created, quiz_taken, search_performed, etc.)
    event_type = Column(String(100), nullable=False, index=True)
    
    # Event category (quiz, user, lesson, search, etc.)
    category = Column(String(50), nullable=False, index=True)
    
    # Event data in JSON format
    properties = Column(JSON, nullable=True)
    
    # Optional context
    context_id = Column(String(255), nullable=True, index=True)
    context_type = Column(String(50), nullable=True)
    
    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    user = relationship("User", back_populates="analytics_events")


class QuizAnalytics(Base):
    """Analytics specific to quiz performance."""

    __tablename__ = "quiz_analytics"

    id = Column(Integer, primary_key=True, index=True)
    
    # Quiz reference
    quiz_id = Column(Integer, ForeignKey("quizzes.id"), nullable=False, index=True)
    
    # Attempt reference
    attempt_id = Column(Integer, ForeignKey("attempts.id"), nullable=True, index=True)
    
    # User reference
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Performance metrics
    score = Column(Integer, nullable=False)
    total_questions = Column(Integer, nullable=False)
    percentage = Column(Float, nullable=False)
    
    # Time tracking
    time_spent_seconds = Column(Integer, nullable=True)
    started_at = Column(DateTime, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    
    # Question-level analytics (stored as JSON)
    # Format: [{"question_id": 1, "correct": true, "time_spent": 30}, ...]
    question_breakdown = Column(JSON, nullable=True)
    
    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    quiz = relationship("Quiz", back_populates="analytics")
    user = relationship("User", back_populates="quiz_analytics")


class UsageDashboard(Base):
    """Aggregated usage statistics for dashboard."""

    __tablename__ = "usage_dashboard"

    id = Column(Integer, primary_key=True, index=True)
    
    # Time period (daily, weekly, monthly)
    period_type = Column(String(20), nullable=False, index=True)  # 'day', 'week', 'month'
    period_start = Column(DateTime, nullable=False, index=True)
    period_end = Column(DateTime, nullable=False)
    
    # User metrics
    total_users = Column(Integer, default=0)
    active_users = Column(Integer, default=0)
    new_users = Column(Integer, default=0)
    
    # Quiz metrics
    total_quizzes = Column(Integer, default=0)
    quizzes_created = Column(Integer, default=0)
    quizzes_taken = Column(Integer, default=0)
    total_attempts = Column(Integer, default=0)
    
    # Token/cost metrics
    total_tokens = Column(Integer, default=0)
    total_cost = Column(Float, default=0.0)
    embedding_tokens = Column(Integer, default=0)
    generation_tokens = Column(Integer, default=0)
    
    # Lesson metrics
    total_lessons = Column(Integer, default=0)
    total_searches = Column(Integer, default=0)
    
    # Additional metrics (JSON for flexibility)
    extra_metrics = Column(JSON, nullable=True)
    
    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
