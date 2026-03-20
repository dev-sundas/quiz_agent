"""
Token Usage Model

Tracks token consumption for LLM API calls (Gemini, etc.)
"""

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Float, Text
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class TokenUsage(Base):
    """Token usage tracking for LLM API calls."""

    __tablename__ = "token_usage"

    id = Column(Integer, primary_key=True, index=True)
    
    # User who made the request
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Type of operation (embedding, generation, chat, etc.)
    operation_type = Column(String(50), nullable=False, index=True)
    
    # Token counts
    prompt_tokens = Column(Integer, nullable=False, default=0)
    completion_tokens = Column(Integer, nullable=False, default=0)
    total_tokens = Column(Integer, nullable=False, default=0)
    
    # Cost tracking (in USD)
    cost = Column(Float, nullable=False, default=0.0)
    
    # Model used
    model_name = Column(String(100), nullable=False)
    
    # Optional context (lesson_id, quiz_id, etc.)
    context_id = Column(String(255), nullable=True, index=True)
    context_type = Column(String(50), nullable=True)  # 'lesson', 'quiz', 'search', etc.
    
    # Request metadata
    request_id = Column(String(255), nullable=True, unique=True)
    duration_ms = Column(Integer, nullable=True)  # Request duration in milliseconds
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    user = relationship("User", back_populates="token_usages")
