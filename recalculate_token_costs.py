"""
Migration: Recalculate token usage costs with correct pricing

This script updates all existing token_usage records to use the correct
Gemini API pricing structure.

Run with: uv run python recalculate_token_costs.py
"""

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session
import os
from dotenv import load_dotenv

load_dotenv()

# Import the pricing from token_tracking_service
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
    "default": {
        "prompt": 0.10,
        "completion": 0.30,
    }
}

EMBEDDING_PRICING = {
    "gemini-2.5-flash": 20.0,
    "default": 20.0,
}


def calculate_cost(operation_type: str, prompt_tokens: int, completion_tokens: int, model_name: str) -> float:
    """Calculate cost based on operation type and model."""
    if operation_type == "embedding":
        pricing = EMBEDDING_PRICING.get(model_name, EMBEDDING_PRICING["default"])
        cost = (prompt_tokens / 1000000) * pricing
    else:
        pricing = GEMINI_PRICING.get(model_name, GEMINI_PRICING["default"])
        prompt_cost = (prompt_tokens / 1000000) * pricing["prompt"]
        completion_cost = (completion_tokens / 1000000) * pricing["completion"]
        cost = prompt_cost + completion_cost
    
    return round(cost, 6)


def main():
    """Recalculate costs for all token_usage records."""
    database_url = os.getenv("DATABASE_URL")
    
    if not database_url:
        print("❌ DATABASE_URL not found in .env file")
        return
    
    engine = create_engine(database_url)
    
    with Session(engine) as session:
        # Get all token_usage records
        result = session.execute(text("SELECT id, operation_type, prompt_tokens, completion_tokens, model_name, cost FROM token_usage"))
        records = result.fetchall()
        
        print(f"📊 Found {len(records)} token_usage records")
        
        updated_count = 0
        total_cost_before = 0
        total_cost_after = 0
        
        for record in records:
            record_id, operation_type, prompt_tokens, completion_tokens, model_name, old_cost = record
            
            # Calculate new cost
            new_cost = calculate_cost(
                operation_type=operation_type or "generation",
                prompt_tokens=prompt_tokens or 0,
                completion_tokens=completion_tokens or 0,
                model_name=model_name or "default"
            )
            
            total_cost_before += old_cost or 0
            total_cost_after += new_cost
            
            # Update if cost is different or was zero
            if new_cost > 0 and (old_cost is None or abs(old_cost - new_cost) > 0.000001):
                session.execute(
                    text("UPDATE token_usage SET cost = :cost WHERE id = :id"),
                    {"cost": new_cost, "id": record_id}
                )
                updated_count += 1
                print(f"  ✓ Record {record_id}: ${old_cost or 0:.6f} → ${new_cost:.6f} ({model_name})")
        
        session.commit()
        
        print(f"\n✅ Migration complete!")
        print(f"   Records updated: {updated_count}/{len(records)}")
        print(f"   Total cost before: ${total_cost_before:.6f}")
        print(f"   Total cost after: ${total_cost_after:.6f}")
        print(f"   Difference: ${total_cost_after - total_cost_before:.6f}")


if __name__ == "__main__":
    main()
