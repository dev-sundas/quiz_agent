"""
Analytics Service

Provides analytics and reporting for quiz usage, token consumption, and user activity.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, cast, Date

from app.models.analytics import AnalyticsEvent, QuizAnalytics, UsageDashboard
from app.models.token_usage import TokenUsage
from app.models.quiz import Quiz
from app.models.attempt import Attempt
from app.models.user import User


class AnalyticsService:
    """Service for analytics and reporting."""

    def __init__(self, db: Session):
        self.db = db

    # ========== Event Tracking ==========

    def track_event(
        self,
        event_type: str,
        category: str,
        user_id: Optional[int] = None,
        context_id: Optional[str] = None,
        context_type: Optional[str] = None,
        properties: Optional[Dict[str, Any]] = None,
    ) -> AnalyticsEvent:
        """
        Track an analytics event.

        Args:
            event_type: Type of event (e.g., 'quiz_created', 'search_performed')
            category: Category (e.g., 'quiz', 'user', 'lesson')
            user_id: Optional user ID
            context_id: Optional related resource ID
            context_type: Optional resource type
            properties: Optional event properties

        Returns:
            Created AnalyticsEvent record
        """
        event = AnalyticsEvent(
            user_id=user_id,
            event_type=event_type,
            category=category,
            context_id=context_id,
            context_type=context_type,
            properties=properties,
        )
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        return event

    # ========== Quiz Analytics ==========

    def record_quiz_attempt(
        self,
        quiz_id: int,
        user_id: int,
        attempt_id: int,
        score: int,
        total_questions: int,
        time_spent_seconds: Optional[int] = None,
        started_at: Optional[datetime] = None,
        completed_at: Optional[datetime] = None,
        question_breakdown: Optional[List[Dict]] = None,
    ) -> QuizAnalytics:
        """
        Record analytics for a quiz attempt.

        Args:
            quiz_id: Quiz ID
            user_id: User ID
            attempt_id: Attempt ID
            score: Score achieved
            total_questions: Total questions in quiz
            time_spent_seconds: Time spent in seconds
            started_at: Attempt start time
            completed_at: Attempt end time
            question_breakdown: Per-question analytics

        Returns:
            Created QuizAnalytics record
        """
        percentage = (score / total_questions * 100) if total_questions > 0 else 0

        analytics = QuizAnalytics(
            quiz_id=quiz_id,
            user_id=user_id,
            attempt_id=attempt_id,
            score=score,
            total_questions=total_questions,
            percentage=percentage,
            time_spent_seconds=time_spent_seconds,
            started_at=started_at or datetime.utcnow(),
            completed_at=completed_at,
            question_breakdown=question_breakdown,
        )
        self.db.add(analytics)
        self.db.commit()
        self.db.refresh(analytics)
        return analytics

    def get_quiz_analytics(self, quiz_id: int) -> Dict[str, Any]:
        """
        Get analytics for a specific quiz.

        Args:
            quiz_id: Quiz ID

        Returns:
            Quiz analytics summary
        """
        analytics = self.db.query(QuizAnalytics).filter(
            QuizAnalytics.quiz_id == quiz_id
        ).all()

        if not analytics:
            return {"quiz_id": quiz_id, "total_attempts": 0}

        scores = [a.percentage for a in analytics]
        times = [a.time_spent_seconds for a in analytics if a.time_spent_seconds]

        return {
            "quiz_id": quiz_id,
            "total_attempts": len(analytics),
            "average_score": sum(scores) / len(scores),
            "highest_score": max(scores),
            "lowest_score": min(scores),
            "average_time_seconds": sum(times) / len(times) if times else None,
            "completion_rate": len([a for a in analytics if a.completed_at]) / len(analytics),
        }

    # ========== Usage Statistics ==========

    def get_usage_summary(
        self,
        days: int = 30,
        user_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Get usage summary for token consumption.

        Args:
            days: Number of days to look back
            user_id: Optional user ID to filter by

        Returns:
            Usage summary statistics
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)

        query = self.db.query(TokenUsage).filter(
            TokenUsage.created_at >= cutoff_date
        )

        if user_id:
            query = query.filter(TokenUsage.user_id == user_id)

        records = query.all()

        if not records:
            return {
                "period_days": days,
                "total_tokens": 0,
                "total_cost": 0.0,
                "request_count": 0,
            }

        total_tokens = sum(r.total_tokens for r in records)
        total_cost = sum(r.cost for r in records)
        prompt_tokens = sum(r.prompt_tokens for r in records)
        completion_tokens = sum(r.completion_tokens for r in records)

        # Group by operation type
        by_operation = {}
        for record in records:
            op = record.operation_type
            if op not in by_operation:
                by_operation[op] = {"tokens": 0, "cost": 0.0, "count": 0}
            by_operation[op]["tokens"] += record.total_tokens
            by_operation[op]["cost"] += record.cost
            by_operation[op]["count"] += 1

        # Group by model
        by_model = {}
        for record in records:
            model = record.model_name
            if model not in by_model:
                by_model[model] = {"tokens": 0, "cost": 0.0, "count": 0}
            by_model[model]["tokens"] += record.total_tokens
            by_model[model]["cost"] += record.cost
            by_model[model]["count"] += 1

        return {
            "period_days": days,
            "total_tokens": total_tokens,
            "total_cost": round(total_cost, 6),
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "request_count": len(records),
            "by_operation": by_operation,
            "by_model": by_model,
        }

    def get_dashboard_stats(self) -> Dict[str, Any]:
        """
        Get overall dashboard statistics.

        Returns:
            Dashboard statistics
        """
        # User stats
        total_users = self.db.query(func.count(User.id)).scalar()
        active_users_30d = self.db.query(func.count(func.distinct(TokenUsage.user_id))).filter(
            TokenUsage.created_at >= datetime.utcnow() - timedelta(days=30)
        ).scalar()

        # Quiz stats
        total_quizzes = self.db.query(func.count(Quiz.id)).scalar()
        total_attempts = self.db.query(func.count(Attempt.id)).scalar()

        # Token stats (last 30 days)
        token_stats = self.get_usage_summary(days=30)

        return {
            "users": {
                "total": total_users,
                "active_last_30_days": active_users_30d,
            },
            "quizzes": {
                "total": total_quizzes,
                "total_attempts": total_attempts,
            },
            "tokens": {
                "last_30_days": token_stats["total_tokens"],
                "cost_last_30_days": token_stats["total_cost"],
            },
        }

    def get_daily_usage(self, days: int = 30) -> List[Dict[str, Any]]:
        """
        Get daily usage breakdown.

        Args:
            days: Number of days to look back

        Returns:
            List of daily usage records
        """
        from datetime import timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=days)

        # Group by date
        daily_stats = self.db.query(
            cast(TokenUsage.created_at, Date).label('date'),
            func.sum(TokenUsage.total_tokens).label('total_tokens'),
            func.sum(TokenUsage.cost).label('total_cost'),
            func.count(TokenUsage.id).label('request_count'),
        ).filter(
            TokenUsage.created_at >= cutoff_date
        ).group_by(
            cast(TokenUsage.created_at, Date)
        ).order_by(
            cast(TokenUsage.created_at, Date)
        ).all()

        # Convert to list of dicts with proper formatting
        result = []
        for stat in daily_stats:
            result.append({
                "date": str(stat.date),
                "total_tokens": int(stat.total_tokens) if stat.total_tokens else 0,
                "total_cost": float(round(stat.total_cost or 0, 6)),
                "request_count": int(stat.request_count) if stat.request_count else 0,
            })
        
        return result

    def get_user_activity(
        self,
        user_id: int,
        days: int = 30,
    ) -> Dict[str, Any]:
        """
        Get activity summary for a specific user.

        Args:
            user_id: User ID
            days: Number of days to look back

        Returns:
            User activity summary
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)

        # Token usage
        token_usage = self.db.query(TokenUsage).filter(
            and_(
                TokenUsage.user_id == user_id,
                TokenUsage.created_at >= cutoff_date,
            )
        ).all()

        total_tokens = sum(r.total_tokens for r in token_usage)
        total_cost = sum(r.cost for r in token_usage)

        # Quiz attempts
        attempts = self.db.query(Attempt).filter(
            and_(
                Attempt.user_id == user_id,
                Attempt.submitted_at >= cutoff_date,
            )
        ).all()

        # Events
        events = self.db.query(AnalyticsEvent).filter(
            and_(
                AnalyticsEvent.user_id == user_id,
                AnalyticsEvent.created_at >= cutoff_date,
            )
        ).all()

        return {
            "user_id": user_id,
            "period_days": days,
            "token_usage": {
                "total_tokens": total_tokens,
                "total_cost": round(total_cost, 6),
                "request_count": len(token_usage),
            },
            "quiz_attempts": len(attempts),
            "events": len(events),
        }


def get_analytics_service(db: Session) -> AnalyticsService:
    """Get analytics service instance."""
    return AnalyticsService(db)
