"""
Repository for Role Change Requests

Handles all database operations for role change requests.
"""

from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from datetime import datetime

from app.models.role_change_request import RoleChangeRequest, RequestStatus
from app.models.user import User


def create_role_change_request(
    db: Session,
    user_id: int,
    current_role: str,
    requested_role: str,
    reason: str,
    additional_info: Optional[str] = None
) -> RoleChangeRequest:
    """Create a new role change request."""
    db_request = RoleChangeRequest(
        user_id=user_id,
        current_role=current_role,
        requested_role=requested_role,
        reason=reason,
        additional_info=additional_info,
        status=RequestStatus.PENDING.value
    )
    db.add(db_request)
    db.commit()
    db.refresh(db_request)
    return db_request


def get_pending_request_by_user(db: Session, user_id: int) -> Optional[RoleChangeRequest]:
    """Get pending role change request for a user."""
    return db.query(RoleChangeRequest).filter(
        RoleChangeRequest.user_id == user_id,
        RoleChangeRequest.status == RequestStatus.PENDING.value
    ).first()


def get_request_by_id(db: Session, request_id: int) -> Optional[RoleChangeRequest]:
    """Get role change request by ID."""
    return db.query(RoleChangeRequest).filter(
        RoleChangeRequest.id == request_id
    ).first()


def get_all_pending_requests(db: Session, skip: int = 0, limit: int = 100) -> List[RoleChangeRequest]:
    """Get all pending role change requests."""
    return db.query(RoleChangeRequest).filter(
        RoleChangeRequest.status == RequestStatus.PENDING.value
    ).order_by(
        desc(RoleChangeRequest.created_at)
    ).offset(skip).limit(limit).all()


def get_all_requests(db: Session, skip: int = 0, limit: int = 100) -> List[RoleChangeRequest]:
    """Get all role change requests (for admin dashboard)."""
    return db.query(RoleChangeRequest).order_by(
        desc(RoleChangeRequest.created_at)
    ).offset(skip).limit(limit).all()


def get_user_requests(db: Session, user_id: int, skip: int = 0, limit: int = 100) -> List[RoleChangeRequest]:
    """Get all role change requests for a specific user."""
    return db.query(RoleChangeRequest).filter(
        RoleChangeRequest.user_id == user_id
    ).order_by(
        desc(RoleChangeRequest.created_at)
    ).offset(skip).limit(limit).all()


def approve_request(
    db: Session,
    request_id: int,
    reviewed_by: int,
    review_notes: Optional[str] = None
) -> Optional[RoleChangeRequest]:
    """Approve a role change request."""
    db_request = get_request_by_id(db, request_id)
    if not db_request:
        return None
    
    db_request.status = RequestStatus.APPROVED.value
    db_request.reviewed_by = reviewed_by
    db_request.review_notes = review_notes
    db_request.reviewed_at = datetime.utcnow()
    
    # Update user's role
    user = db.query(User).filter(User.id == db_request.user_id).first()
    if user:
        user.role = db_request.requested_role
    
    db.commit()
    db.refresh(db_request)
    return db_request


def reject_request(
    db: Session,
    request_id: int,
    reviewed_by: int,
    review_notes: Optional[str] = None
) -> Optional[RoleChangeRequest]:
    """Reject a role change request."""
    db_request = get_request_by_id(db, request_id)
    if not db_request:
        return None
    
    db_request.status = RequestStatus.REJECTED.value
    db_request.reviewed_by = reviewed_by
    db_request.review_notes = review_notes
    db_request.reviewed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(db_request)
    return db_request


def get_pending_requests_count(db: Session) -> int:
    """Get count of pending role change requests."""
    return db.query(RoleChangeRequest).filter(
        RoleChangeRequest.status == RequestStatus.PENDING.value
    ).count()
