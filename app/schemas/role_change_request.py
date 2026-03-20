from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
from enum import Enum


class RequestStatusEnum(str, Enum):
    """Status of a role change request."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class RoleChangeRequestCreate(BaseModel):
    """Schema for creating a role change request."""
    requested_role: str = Field("creator", description="Role being requested (typically 'creator')")
    reason: str = Field(..., min_length=20, max_length=1000, description="Reason for requesting role change")
    additional_info: Optional[str] = Field(None, max_length=2000, description="Additional information")

    @field_validator('requested_role')
    @classmethod
    def validate_requested_role(cls, v: str) -> str:
        """Validate the requested role."""
        if v not in ["creator"]:
            raise ValueError("Currently only 'creator' role can be requested")
        return v


class RoleChangeRequestResponse(BaseModel):
    """Schema for role change request response."""
    id: int
    user_id: int
    current_role: str
    requested_role: str
    reason: str
    additional_info: Optional[str] = None
    status: str
    reviewed_by: Optional[int] = None
    review_notes: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RoleChangeRequestReview(BaseModel):
    """Schema for admin to review a role change request."""
    status: RequestStatusEnum = Field(..., description="Approve or reject the request")
    review_notes: Optional[str] = Field(None, max_length=1000, description="Admin notes for the decision")


class RoleChangeRequestListResponse(BaseModel):
    """Schema for listing role change requests with user info."""
    id: int
    user_id: int
    username: str
    email: str
    current_role: str
    requested_role: str
    reason: str
    additional_info: Optional[str] = None
    status: str
    reviewed_by: Optional[int] = None
    review_notes: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
