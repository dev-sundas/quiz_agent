"""
Service for Role Change Request Management

Handles business logic for role change requests.
"""

from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List, Optional

from app.models.user import User
from app.models.role_change_request import RequestStatus
from app.schemas.role_change_request import RoleChangeRequestCreate, RoleChangeRequestReview
from app.repositories import role_change_request_repository


class RoleChangeRequestService:
    def __init__(self, db: Session):
        self.db = db

    def request_role_change(
        self,
        current_user: User,
        request_data: RoleChangeRequestCreate
    ):
        """
        Submit a request to change user role.
        
        Requirements:
        - User must have 'user' role currently
        - User cannot have a pending request already
        - Can only request 'creator' role
        """
        # Check if user already has a pending request
        existing_pending = role_change_request_repository.get_pending_request_by_user(
            self.db, current_user.id
        )
        if existing_pending:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You already have a pending role change request. Please wait for it to be reviewed."
            )
        
        # Check if user is already a creator or admin
        if current_user.role in ["creator", "admin"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"You are already a {current_user.role}. Cannot request role change."
            )
        
        # Create the request
        db_request = role_change_request_repository.create_role_change_request(
            db=self.db,
            user_id=current_user.id,
            current_role=current_user.role,
            requested_role=request_data.requested_role,
            reason=request_data.reason,
            additional_info=request_data.additional_info
        )
        
        return db_request

    def get_my_requests(self, current_user: User, skip: int = 0, limit: int = 100):
        """Get all role change requests for the current user."""
        return role_change_request_repository.get_user_requests(
            self.db, current_user.id, skip=skip, limit=limit
        )

    def get_pending_requests_count(self) -> int:
        """Get count of pending requests (for admin badge/notification)."""
        return role_change_request_repository.get_pending_requests_count(self.db)

    def get_all_pending_requests(self, skip: int = 0, limit: int = 100):
        """Get all pending role change requests (admin only)."""
        return role_change_request_repository.get_all_pending_requests(
            self.db, skip=skip, limit=limit
        )

    def get_all_requests(self, skip: int = 0, limit: int = 100):
        """Get all role change requests (admin only)."""
        return role_change_request_repository.get_all_requests(
            self.db, skip=skip, limit=limit
        )

    def review_request(
        self,
        request_id: int,
        review_data: RoleChangeRequestReview,
        admin_user: User
    ):
        """
        Review a role change request (admin only).
        
        Requirements:
        - Admin must have 'admin' role
        - Request must exist
        - Request must be in PENDING status
        """
        # Check admin role
        if admin_user.role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins can review role change requests"
            )
        
        # Get request
        db_request = role_change_request_repository.get_request_by_id(self.db, request_id)
        if not db_request:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Role change request not found"
            )
        
        # Check if already reviewed
        if db_request.status != RequestStatus.PENDING.value:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Request has already been {db_request.status}"
            )
        
        # Approve or reject
        if review_data.status == RequestStatus.APPROVED.value:
            db_request = role_change_request_repository.approve_request(
                self.db, request_id, admin_user.id, review_data.review_notes
            )
        else:
            db_request = role_change_request_repository.reject_request(
                self.db, request_id, admin_user.id, review_data.review_notes
            )
        
        return db_request
