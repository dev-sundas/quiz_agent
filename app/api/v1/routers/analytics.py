"""
Analytics API Router

Endpoints for analytics, token tracking, and usage dashboards.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.services.token_tracking_service import TokenTrackingService, get_token_tracking_service
from app.services.analytics_service import AnalyticsService, get_analytics_service


router = APIRouter(prefix="/analytics", tags=["Analytics"])


# ========== Token Usage Endpoints ==========

@router.get("/tokens/usage")
def get_token_usage(
    days: int = Query(default=30, ge=1, le=365, description="Number of days to look back"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get token usage statistics for the current user.

    Returns token consumption, costs, and breakdown by operation/model.
    """
    tracker = get_token_tracking_service(db)
    usage = tracker.get_user_usage(user_id=current_user.id, days=days)

    return {
        "success": True,
        "data": usage,
    }


@router.get("/tokens/usage/all")
def get_all_token_usage(
    days: int = Query(default=30, ge=1, le=365, description="Number of days to look back"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get total token usage for all users (admin only).

    Returns aggregated token consumption across all users.
    """
    if current_user.role not in ["admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )

    tracker = get_token_tracking_service(db)
    usage = tracker.get_total_usage(days=days)

    return {
        "success": True,
        "data": usage,
    }


# ========== Analytics Dashboard Endpoints ==========

@router.get("/dashboard")
def get_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get overall dashboard statistics.

    Returns user counts, quiz stats, and token usage summary.
    """
    # Only admins can see full dashboard
    if current_user.role not in ["admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )

    analytics = AnalyticsService(db)
    stats = analytics.get_dashboard_stats()

    return {
        "success": True,
        "data": stats,
    }


@router.get("/dashboard/daily")
def get_daily_usage(
    days: int = Query(default=30, ge=1, le=90, description="Number of days"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get daily usage breakdown.

    Returns token usage, costs, and request counts per day.
    """
    if current_user.role not in ["admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )

    analytics = AnalyticsService(db)
    daily_data = analytics.get_daily_usage(days=days)

    return {
        "success": True,
        "data": daily_data,
    }


@router.get("/usage/summary")
def get_usage_summary(
    days: int = Query(default=30, ge=1, le=365, description="Number of days"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get usage summary for token consumption.

    Returns aggregated statistics with breakdowns.
    """
    analytics = AnalyticsService(db)
    summary = analytics.get_usage_summary(days=days, user_id=current_user.id)

    return {
        "success": True,
        "data": summary,
    }


@router.get("/user/activity")
def get_user_activity(
    days: int = Query(default=30, ge=1, le=365, description="Number of days"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get activity summary for the current user.

    Returns token usage, quiz attempts, and events.
    """
    analytics = AnalyticsService(db)
    activity = analytics.get_user_activity(user_id=current_user.id, days=days)

    return {
        "success": True,
        "data": activity,
    }


# ========== Quiz Analytics Endpoints ==========

@router.get("/quizzes/{quiz_id}/analytics")
def get_quiz_analytics(
    quiz_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get analytics for a specific quiz.

    Returns attempt statistics, scores, and completion rates.
    """
    analytics = AnalyticsService(db)
    quiz_analytics = analytics.get_quiz_analytics(quiz_id=quiz_id)

    return {
        "success": True,
        "data": quiz_analytics,
    }


# ========== Event Tracking Endpoints ==========

@router.post("/events/track")
def track_event(
    event_type: str,
    category: str,
    context_id: Optional[str] = None,
    context_type: Optional[str] = None,
    properties: Optional[dict] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Track an analytics event.

    Use this to record user actions for analytics purposes.
    """
    analytics = AnalyticsService(db)
    event = analytics.track_event(
        event_type=event_type,
        category=category,
        user_id=current_user.id,
        context_id=context_id,
        context_type=context_type,
        properties=properties,
    )

    return {
        "success": True,
        "message": "Event tracked successfully",
        "event_id": event.id,
    }


# ========== Cost Analytics ==========

@router.get("/costs/summary")
def get_cost_summary(
    days: int = Query(default=30, ge=1, le=365, description="Number of days"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get cost summary for API usage.

    Returns total costs, breakdown by operation, and projections.
    """
    if current_user.role not in ["admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )

    analytics = AnalyticsService(db)
    usage = analytics.get_usage_summary(days=days)

    # Calculate daily average and project monthly cost
    daily_avg = usage["total_cost"] / days if days > 0 else 0
    monthly_projection = daily_avg * 30

    return {
        "success": True,
        "data": {
            "period_days": days,
            "total_cost": usage["total_cost"],
            "daily_average": round(daily_avg, 6),
            "monthly_projection": round(monthly_projection, 6),
            "by_operation": usage.get("by_operation", {}),
            "by_model": usage.get("by_model", {}),
        },
    }


@router.get("/costs/breakdown")
def get_cost_breakdown(
    days: int = Query(default=30, ge=1, le=365, description="Number of days"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get detailed cost breakdown.

    Returns costs grouped by operation type and model.
    """
    if current_user.role not in ["admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )

    analytics = AnalyticsService(db)
    usage = analytics.get_usage_summary(days=days)

    return {
        "success": True,
        "data": {
            "period_days": days,
            "total_cost": usage["total_cost"],
            "embedding_cost": usage.get("by_operation", {}).get("embedding", {}).get("cost", 0),
            "generation_cost": usage.get("by_operation", {}).get("generation", {}).get("cost", 0),
            "by_model": usage.get("by_model", {}),
        },
    }
