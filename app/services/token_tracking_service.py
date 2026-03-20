"""
Token Tracking Service

Tracks token usage and costs for LLM API calls (Gemini, etc.)
"""

from typing import Optional, Dict, Any
from datetime import datetime
import uuid
from sqlalchemy.orm import Session

from app.models.token_usage import TokenUsage


# Gemini pricing (as of 2024, adjust as needed)
# Prices per 1 million tokens
GEMINI_PRICING = {
    "gemini-2.5-flash": {
        "prompt": 0.075,  # $0.075 per 1M tokens
        "completion": 0.30,  # $0.30 per 1M tokens
    },
    "gemini-1.5-flash": {
        "prompt": 0.075,
        "completion": 0.30,
    },
    "gemini-1.5-pro": {
        "prompt": 1.25,  # $1.25 per 1M tokens
        "completion": 5.0,  # $5.00 per 1M tokens
    },
    # Default fallback
    "default": {
        "prompt": 0.10,
        "completion": 0.30,
    }
}

# Embedding pricing (Gemini embeddings)
# Price per 1 million tokens
EMBEDDING_PRICING = {
    "gemini-2.5-flash": 20.0,  # $20 per 1M tokens
    "default": 20.0,
}


class TokenTrackingService:
    """Service for tracking LLM token usage and costs."""

    def __init__(self, db: Session):
        self.db = db

    def record_usage(
        self,
        user_id: int,
        operation_type: str,
        prompt_tokens: int,
        completion_tokens: int,
        total_tokens: int,
        model_name: str,
        context_id: Optional[str] = None,
        context_type: Optional[str] = None,
        duration_ms: Optional[int] = None,
        request_id: Optional[str] = None,
    ) -> TokenUsage:
        """
        Record token usage for an LLM API call.

        Args:
            user_id: ID of the user who made the request
            operation_type: Type of operation (embedding, generation, chat, etc.)
            prompt_tokens: Number of tokens in the prompt
            completion_tokens: Number of tokens in the completion
            total_tokens: Total tokens used
            model_name: Name of the model used
            context_id: Optional ID of related resource (lesson, quiz, etc.)
            context_type: Optional type of context resource
            duration_ms: Request duration in milliseconds
            request_id: Unique request identifier

        Returns:
            Created TokenUsage record
        """
        # Calculate cost
        cost = self.calculate_cost(
            operation_type=operation_type,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            model_name=model_name,
        )

        # Create token usage record
        token_usage = TokenUsage(
            user_id=user_id,
            operation_type=operation_type,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
            cost=cost,
            model_name=model_name,
            context_id=context_id,
            context_type=context_type,
            duration_ms=duration_ms,
            request_id=request_id or str(uuid.uuid4()),
        )

        self.db.add(token_usage)
        self.db.commit()
        self.db.refresh(token_usage)

        return token_usage

    def calculate_cost(
        self,
        operation_type: str,
        prompt_tokens: int,
        completion_tokens: int,
        model_name: str,
    ) -> float:
        """
        Calculate the cost of an API call.

        Args:
            operation_type: Type of operation (embedding, generation, etc.)
            prompt_tokens: Number of prompt tokens
            completion_tokens: Number of completion tokens
            model_name: Name of the model used

        Returns:
            Cost in USD
        """
        if operation_type == "embedding":
            # Embedding pricing (charged per input token)
            pricing = EMBEDDING_PRICING.get(
                model_name,
                EMBEDDING_PRICING["default"]
            )
            cost = (prompt_tokens / 1000) * pricing
        else:
            # Generation/chat pricing
            pricing = GEMINI_PRICING.get(
                model_name,
                GEMINI_PRICING["default"]
            )
            prompt_cost = (prompt_tokens / 1000000) * pricing["prompt"]
            completion_cost = (completion_tokens / 1000000) * pricing["completion"]
            cost = prompt_cost + completion_cost

        return round(cost, 6)

    def estimate_tokens(self, text: str) -> int:
        """
        Estimate the number of tokens in a text.

        Simple estimation: ~4 characters per token for English text.
        For more accurate counting, use the model's tokenizer.

        Args:
            text: The text to estimate tokens for

        Returns:
            Estimated token count
        """
        # Rough estimation: 1 token ≈ 4 characters for English
        return len(text) // 4

    def get_user_usage(
        self,
        user_id: int,
        days: int = 30,
    ) -> Dict[str, Any]:
        """
        Get token usage statistics for a user.

        Args:
            user_id: User ID to get usage for
            days: Number of days to look back

        Returns:
            Dictionary with usage statistics
        """
        from datetime import timedelta
        from sqlalchemy import func, and_

        cutoff_date = datetime.utcnow() - timedelta(days=days)

        # Query usage records
        query = self.db.query(TokenUsage).filter(
            and_(
                TokenUsage.user_id == user_id,
                TokenUsage.created_at >= cutoff_date,
            )
        )

        usage_records = query.all()

        # Calculate statistics
        total_tokens = sum(record.total_tokens for record in usage_records)
        total_cost = sum(record.cost for record in usage_records)
        prompt_tokens = sum(record.prompt_tokens for record in usage_records)
        completion_tokens = sum(record.completion_tokens for record in usage_records)

        # Group by operation type
        by_operation = {}
        for record in usage_records:
            op_type = record.operation_type
            if op_type not in by_operation:
                by_operation[op_type] = {
                    "total_tokens": 0,
                    "cost": 0.0,
                    "count": 0,
                }
            by_operation[op_type]["total_tokens"] += record.total_tokens
            by_operation[op_type]["cost"] += record.cost
            by_operation[op_type]["count"] += 1

        # Group by model
        by_model = {}
        for record in usage_records:
            model = record.model_name
            if model not in by_model:
                by_model[model] = {
                    "total_tokens": 0,
                    "cost": 0.0,
                    "count": 0,
                }
            by_model[model]["total_tokens"] += record.total_tokens
            by_model[model]["cost"] += record.cost
            by_model[model]["count"] += 1

        return {
            "user_id": user_id,
            "period_days": days,
            "total_tokens": total_tokens,
            "total_cost": round(total_cost, 6),
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "request_count": len(usage_records),
            "by_operation": by_operation,
            "by_model": by_model,
        }

    def get_total_usage(self, days: int = 30) -> Dict[str, Any]:
        """
        Get total token usage statistics for all users.

        Args:
            days: Number of days to look back

        Returns:
            Dictionary with usage statistics
        """
        from datetime import timedelta
        from sqlalchemy import func, and_

        cutoff_date = datetime.utcnow() - timedelta(days=days)

        # Query usage records
        query = self.db.query(TokenUsage).filter(
            TokenUsage.created_at >= cutoff_date
        )

        usage_records = query.all()

        # Calculate statistics
        total_tokens = sum(record.total_tokens for record in usage_records)
        total_cost = sum(record.cost for record in usage_records)
        prompt_tokens = sum(record.prompt_tokens for record in usage_records)
        completion_tokens = sum(record.completion_tokens for record in usage_records)

        # Unique users
        unique_users = len(set(record.user_id for record in usage_records))

        return {
            "period_days": days,
            "total_tokens": total_tokens,
            "total_cost": round(total_cost, 6),
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "request_count": len(usage_records),
            "unique_users": unique_users,
        }


# Helper function to get service
def get_token_tracking_service(db: Session) -> TokenTrackingService:
    """Get token tracking service instance."""
    return TokenTrackingService(db)
