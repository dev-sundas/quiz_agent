from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Dict, Any
from datetime import datetime, timedelta

from app.core.database import get_db
from app.models.user import User
from app.models.quiz import Quiz
from app.models.attempt import Attempt
from app.models.question import Question
from app.models.option import Option

router = APIRouter()

@router.get("/stats")
async def get_admin_stats(db: Session = Depends(get_db)):
    """Get overall statistics for admin dashboard."""
    
    # Total counts
    total_users = db.query(User).count()
    total_quizzes = db.query(Quiz).count()
    total_attempts = db.query(Attempt).count()
    total_questions = db.query(Question).count()
    
    # Active users (users who attempted a quiz in the last 7 days)
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    active_users = db.query(func.count(func.distinct(Attempt.user_id))).filter(
        Attempt.start_time >= seven_days_ago
    ).scalar() or 0
    
    # Recent activity count (last 24 hours)
    one_day_ago = datetime.utcnow() - timedelta(days=1)
    new_users_today = db.query(User).filter(User.created_at >= one_day_ago).count()
    quizzes_created_today = db.query(Quiz).filter(Quiz.created_at >= one_day_ago).count()
    attempts_today = db.query(Attempt).filter(Attempt.start_time >= one_day_ago).count()
    
    # Average score
    avg_score_result = db.query(func.avg(Attempt.score)).filter(
        Attempt.score.isnot(None)
    ).scalar()
    avg_score = round(avg_score_result, 2) if avg_score_result else 0
    
    return {
        "total_users": total_users,
        "total_quizzes": total_quizzes,
        "total_attempts": total_attempts,
        "total_questions": total_questions,
        "active_users": active_users,
        "new_users_today": new_users_today,
        "quizzes_created_today": quizzes_created_today,
        "attempts_today": attempts_today,
        "average_score": avg_score,
    }

@router.get("/analytics/attempts-by-day")
async def get_attempts_by_day(days: int = 7, db: Session = Depends(get_db)):
    """Get attempt counts by day for the last N days."""
    start_date = datetime.utcnow() - timedelta(days=days)
    
    attempts_by_day = db.query(
        func.date(Attempt.start_time).label('date'),
        func.count(Attempt.id).label('count')
    ).filter(
        Attempt.start_time >= start_date
    ).group_by(
        func.date(Attempt.start_time)
    ).order_by(
        func.date(Attempt.start_time)
    ).all()
    
    # Fill in missing days with 0
    result = []
    for i in range(days):
        date = start_date + timedelta(days=i)
        date_str = date.strftime('%Y-%m-%d')
        day_name = date.strftime('%a')
        count = next((a.count for a in attempts_by_day if str(a.date) == date_str), 0)
        result.append({"day": day_name, "date": date_str, "count": count})
    
    return result

@router.get("/analytics/scores-by-day")
async def get_scores_by_day(days: int = 7, db: Session = Depends(get_db)):
    """Get average scores by day for the last N days."""
    start_date = datetime.utcnow() - timedelta(days=days)
    
    scores_by_day = db.query(
        func.date(Attempt.submitted_at).label('date'),
        func.avg(Attempt.score).label('avg_score')
    ).filter(
        Attempt.submitted_at >= start_date,
        Attempt.score.isnot(None)
    ).group_by(
        func.date(Attempt.submitted_at)
    ).order_by(
        func.date(Attempt.submitted_at)
    ).all()
    
    # Fill in missing days
    result = []
    for i in range(days):
        date = start_date + timedelta(days=i)
        date_str = date.strftime('%Y-%m-%d')
        day_name = date.strftime('%a')
        avg_score = next((s.avg_score for s in scores_by_day if str(s.date) == date_str), 0)
        result.append({
            "day": day_name,
            "date": date_str,
            "avg_score": round(avg_score, 2) if avg_score else 0
        })
    
    return result

@router.get("/analytics/user-activity")
async def get_user_activity(days: int = 7, db: Session = Depends(get_db)):
    """Get active users count by day for the last N days."""
    start_date = datetime.utcnow() - timedelta(days=days)
    
    activity_by_day = db.query(
        func.date(Attempt.start_time).label('date'),
        func.count(func.distinct(Attempt.user_id)).label('user_count')
    ).filter(
        Attempt.start_time >= start_date
    ).group_by(
        func.date(Attempt.start_time)
    ).order_by(
        func.date(Attempt.start_time)
    ).all()
    
    # Fill in missing days
    result = []
    for i in range(days):
        date = start_date + timedelta(days=i)
        date_str = date.strftime('%Y-%m-%d')
        day_name = date.strftime('%a')
        user_count = next((a.user_count for a in activity_by_day if str(a.date) == date_str), 0)
        result.append({"day": day_name, "date": date_str, "users": user_count})
    
    return result

@router.get("/analytics/top-quizzes")
async def get_top_quizzes(limit: int = 5, db: Session = Depends(get_db)):
    """Get top performing quizzes by attempt count."""
    top_quizzes = db.query(
        Quiz.id,
        Quiz.title,
        func.count(Attempt.id).label('attempt_count'),
        func.avg(Attempt.score).label('avg_score')
    ).outerjoin(Attempt, Quiz.id == Attempt.quiz_id).group_by(
        Quiz.id, Quiz.title
    ).order_by(
        desc('attempt_count')
    ).limit(limit).all()
    
    return [
        {
            "id": q.id,
            "title": q.title,
            "attempts": q.attempt_count or 0,
            "avgScore": round(q.avg_score, 2) if q.avg_score else 0
        }
        for q in top_quizzes
    ]

@router.get("/analytics/engagement-metrics")
async def get_engagement_metrics(db: Session = Depends(get_db)):
    """Get engagement and completion metrics."""
    total_users = db.query(User).count()
    total_attempts = db.query(Attempt).count()
    
    # Users who have attempted at least one quiz
    engaged_users = db.query(func.count(func.distinct(Attempt.user_id))).scalar() or 0
    engagement_rate = round((engaged_users / total_users * 100), 2) if total_users > 0 else 0
    
    # Completion rate (attempts with score / total attempts)
    completed_attempts = db.query(Attempt).filter(Attempt.score.isnot(None)).count()
    completion_rate = round((completed_attempts / total_attempts * 100), 2) if total_attempts > 0 else 0
    
    # Average time per quiz (difference between start_time and end_time)
    avg_time_result = db.query(
        func.avg(
            func.extract('epoch', Attempt.end_time) - func.extract('epoch', Attempt.start_time)
        )
    ).filter(
        Attempt.end_time.isnot(None)
    ).scalar()
    
    avg_time_seconds = avg_time_result or 0
    avg_time_minutes = int(avg_time_seconds // 60)
    avg_time_secs = int(avg_time_seconds % 60)
    
    return {
        "engagement_rate": engagement_rate,
        "completion_rate": completion_rate,
        "avg_time_minutes": avg_time_minutes,
        "avg_time_seconds": avg_time_secs,
    }

@router.get("/users/stats")
async def get_user_stats(db: Session = Depends(get_db)):
    """Get user statistics."""
    total = db.query(User).count()
    by_role = db.query(
        User.role, func.count(User.id)
    ).group_by(User.role).all()
    
    role_stats = {role: count for role, count in by_role}
    
    # Recent users (last 7 days)
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    recent_users = db.query(User).filter(User.created_at >= seven_days_ago).count()
    
    return {
        "total": total,
        "by_role": role_stats,
        "recent_users": recent_users,
    }

@router.get("/quizzes/stats")
async def get_quiz_stats(db: Session = Depends(get_db)):
    """Get quiz statistics."""
    total = db.query(Quiz).count()
    
    # Quizzes with most attempts
    popular_quizzes = db.query(
        Quiz.id,
        Quiz.title,
        func.count(Attempt.id).label('attempt_count')
    ).outerjoin(Attempt, Quiz.id == Attempt.quiz_id).group_by(Quiz.id, Quiz.title).order_by(
        func.count(Attempt.id).desc()
    ).limit(5).all()
    
    # Average attempts per quiz
    avg_attempts = db.query(func.avg(func.count(Attempt.id))).scalar() or 0
    
    return {
        "total": total,
        "popular_quizzes": [
            {"id": q.id, "title": q.title, "attempts": q.attempt_count}
            for q in popular_quizzes
        ],
        "avg_attempts_per_quiz": round(avg_attempts, 2),
    }

@router.get("/attempts/stats")
async def get_attempt_stats(db: Session = Depends(get_db)):
    """Get attempt statistics."""
    total = db.query(Attempt).count()
    
    # Completed attempts (with score)
    completed = db.query(Attempt).filter(Attempt.score.isnot(None)).count()
    
    # Average score
    avg_score_result = db.query(func.avg(Attempt.score)).filter(
        Attempt.score.isnot(None)
    ).scalar()
    avg_score = round(avg_score_result, 2) if avg_score_result else 0
    
    # Attempts by day (last 7 days)
    seven_days_ago = datetime.utcnow() - timedelta(days=6)
    attempts_by_day = db.query(
        func.date(Attempt.start_time).label('date'),
        func.count(Attempt.id).label('count')
    ).filter(
        Attempt.start_time >= seven_days_ago
    ).group_by(
        func.date(Attempt.start_time)
    ).order_by(
        func.date(Attempt.start_time)
    ).all()
    
    # Format dates for frontend
    attempts_trend = [
        {"date": str(day.date), "count": day.count}
        for day in attempts_by_day
    ]
    
    return {
        "total": total,
        "completed": completed,
        "average_score": avg_score,
        "attempts_by_day": attempts_trend,
    }

@router.get("/recent-activity")
async def get_recent_activity(db: Session = Depends(get_db), limit: int = 10):
    """Get recent activity for dashboard."""
    activities = []
    
    # Recent users
    recent_users = db.query(User).order_by(User.created_at.desc()).limit(limit).all()
    for user in recent_users:
        activities.append({
            "type": "user_registered",
            "title": f"New user registered: {user.username}",
            "time": user.created_at,
            "icon": "user"
        })
    
    # Recent quizzes
    recent_quizzes = db.query(Quiz).order_by(Quiz.created_at.desc()).limit(limit).all()
    for quiz in recent_quizzes:
        activities.append({
            "type": "quiz_created",
            "title": f"Quiz created: {quiz.title}",
            "time": quiz.created_at,
            "icon": "quiz"
        })
    
    # Recent attempts
    recent_attempts = db.query(Attempt).order_by(Attempt.start_time.desc()).limit(limit).all()
    for attempt in recent_attempts:
        user = db.query(User).filter(User.id == attempt.user_id).first()
        quiz = db.query(Quiz).filter(Quiz.id == attempt.quiz_id).first()
        if user and quiz:
            activities.append({
                "type": "attempt_started",
                "title": f"{user.username} started {quiz.title}",
                "time": attempt.start_time,
                "icon": "attempt"
            })
    
    # Sort by time and return top 10
    activities.sort(key=lambda x: x["time"], reverse=True)
    return activities[:limit]
