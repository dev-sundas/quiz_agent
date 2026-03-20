"""
API endpoints for Role Change Requests

Allows users to request role changes and admins to review them.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.dependencies import get_current_user, get_current_admin_user
from app.models.user import User
from app.schemas.role_change_request import (
    RoleChangeRequestCreate,
    RoleChangeRequestResponse,
    RoleChangeRequestReview,
    RoleChangeRequestListResponse
)
from app.services.role_change_request_service import RoleChangeRequestService
from app.repositories import role_change_request_repository

router = APIRouter()


@router.post(
    "/role-change-requests",
    response_model=RoleChangeRequestResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Request Role Change",
    description="""
Submit a request to change your role from 'user' to 'creator'.

**Requirements:**
- User must be authenticated
- User must currently have 'user' role
- User cannot have a pending request already

**Request Body:**
- `requested_role`: Role being requested (currently only 'creator' is supported)
- `reason`: Detailed reason why you want to become a creator (20-1000 characters)
- `additional_info`: Optional additional information (max 2000 characters)

**Response:**
Returns the created role change request with status 'pending'.

**Errors:**
- `400`: Already have pending request or already a creator/admin
- `422`: Validation error (invalid role, short reason, etc.)

**Process:**
1. Submit your request with a detailed reason
2. Wait for admin review (you'll be notified)
3. Admin will approve or reject based on your reason
4. If approved, your role will be automatically updated to 'creator'
    """,
    responses={
        201: {"description": "Role change request submitted successfully"},
        400: {"description": "Already have pending request or already a creator"},
        422: {"description": "Validation error"},
    },
)
async def request_role_change(
    request_data: RoleChangeRequestCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit a request to change user role."""
    service = RoleChangeRequestService(db)
    return service.request_role_change(current_user, request_data)


@router.get(
    "/role-change-requests/my-requests",
    response_model=List[RoleChangeRequestResponse],
    summary="Get My Role Change Requests",
    description="""
Get all your role change requests (both pending and reviewed).

**Requirements:**
- User must be authenticated

**Response:**
Returns a list of your role change requests with their status.

**Note:**
Requests are ordered by creation date (most recent first).
    """,
    responses={
        200: {"description": "Requests retrieved successfully"},
    },
)
async def get_my_role_change_requests(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's role change requests."""
    service = RoleChangeRequestService(db)
    return service.get_my_requests(current_user, skip=skip, limit=limit)


@router.get(
    "/role-change-requests/pending-count",
    response_model=dict,
    summary="Get Pending Requests Count",
    description="""
Get the count of pending role change requests (for admin dashboard badge).

**Requirements:**
- User must have 'admin' role

**Response:**
Returns the count of pending requests.
    """,
    responses={
        200: {"description": "Count retrieved successfully"},
        403: {"description": "Not authorized (admin only)"},
    },
)
async def get_pending_requests_count(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get count of pending role change requests."""
    service = RoleChangeRequestService(db)
    count = service.get_pending_requests_count()
    return {"pending_count": count}


@router.get(
    "/role-change-requests/pending",
    response_model=List[RoleChangeRequestListResponse],
    summary="Get Pending Role Change Requests (Admin)",
    description="""
Get all pending role change requests awaiting admin review.

**Requirements:**
- User must have 'admin' role

**Query Parameters:**
- `skip`: Number of requests to skip (default: 0)
- `limit`: Maximum requests to return (default: 100)

**Response:**
Returns a list of pending role change requests with user information.

**Note:**
Requests are ordered by creation date (most recent first).
    """,
    responses={
        200: {"description": "Pending requests retrieved successfully"},
        403: {"description": "Not authorized (admin only)"},
    },
)
async def get_pending_role_change_requests(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get all pending role change requests."""
    from sqlalchemy.orm import joinedload
    
    requests = role_change_request_repository.get_all_pending_requests(db, skip=skip, limit=limit)
    
    # Build response with user data
    result = []
    for req in requests:
        user = db.query(User).filter(User.id == req.user_id).first()
        result.append({
            "id": req.id,
            "user_id": req.user_id,
            "username": user.username if user else "Unknown",
            "email": user.email if user else "unknown@example.com",
            "current_role": req.current_role,
            "requested_role": req.requested_role,
            "reason": req.reason,
            "additional_info": req.additional_info,
            "status": req.status,
            "reviewed_by": req.reviewed_by,
            "review_notes": req.review_notes,
            "reviewed_at": req.reviewed_at,
            "created_at": req.created_at,
            "updated_at": req.updated_at,
        })
    
    return result


@router.get(
    "/role-change-requests",
    response_model=List[RoleChangeRequestListResponse],
    summary="Get All Role Change Requests (Admin)",
    description="""
Get all role change requests (pending, approved, and rejected).

**Requirements:**
- User must have 'admin' role

**Query Parameters:**
- `skip`: Number of requests to skip (default: 0)
- `limit`: Maximum requests to return (default: 100)

**Response:**
Returns a list of all role change requests with user information and status.

**Note:**
Requests are ordered by creation date (most recent first).
    """,
    responses={
        200: {"description": "All requests retrieved successfully"},
        403: {"description": "Not authorized (admin only)"},
    },
)
async def get_all_role_change_requests(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get all role change requests."""
    service = RoleChangeRequestService(db)
    return service.get_all_requests(skip=skip, limit=limit)


@router.post(
    "/role-change-requests/{request_id}/review",
    response_model=RoleChangeRequestResponse,
    summary="Review Role Change Request (Admin)",
    description="""
Review and approve/reject a role change request.

**Requirements:**
- User must have 'admin' role
- Request must exist and be in 'pending' status

**Path Parameters:**
- `request_id`: ID of the role change request to review

**Request Body:**
- `status`: 'approved' or 'rejected'
- `review_notes`: Optional notes explaining the decision (max 1000 characters)

**Response:**
Returns the updated role change request with new status.

**Effects:**
- If approved: User's role is automatically updated to 'creator'
- If rejected: User's role remains unchanged
- User can submit a new request after rejection

**Errors:**
- `403`: Not authorized (admin only)
- `404`: Request not found
- `400`: Request already reviewed
    """,
    responses={
        200: {"description": "Request reviewed successfully"},
        403: {"description": "Not authorized (admin only)"},
        404: {"description": "Request not found"},
        400: {"description": "Request already reviewed"},
    },
)
async def review_role_change_request(
    request_id: int,
    review_data: RoleChangeRequestReview,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Review a role change request."""
    service = RoleChangeRequestService(db)
    return service.review_request(request_id, review_data, current_user)
