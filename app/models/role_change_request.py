from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.core.database import Base


class RequestStatus(str, enum.Enum):
    """Status of a role change request."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class RoleChangeRequest(Base):
    __tablename__ = "role_change_requests"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Current and requested roles
    current_role = Column(String, nullable=False)
    requested_role = Column(String, nullable=False)  # Typically "creator"
    
    # Request details
    reason = Column(Text, nullable=False)  # Why user wants to become creator
    additional_info = Column(Text, nullable=True)  # Additional information from user
    
    # Status tracking
    status = Column(String, default=RequestStatus.PENDING.value, nullable=False)
    
    # Admin review
    reviewed_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    review_notes = Column(Text, nullable=True)  # Admin's notes for approval/rejection
    reviewed_at = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User", foreign_keys=[user_id], back_populates="role_change_requests")
    reviewer = relationship("User", foreign_keys=[reviewed_by])
