"""
Database Migration: Add Role Change Requests Table

This script adds the role_change_requests table for admin approval workflow.
Run this to add the new table to your existing database.

Usage:
    python migrate_role_change_requests.py
"""

import sys
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from datetime import datetime

# Add the parent directory to the path so we can import app modules
sys.path.insert(0, '.')

from app.core.config import settings
from app.core.database import Base, engine, SessionLocal

# Import ALL models first to ensure they're registered with Base
from app.models.user import User
from app.models.refresh_token import RefreshToken
from app.models.quiz import Quiz
from app.models.question import Question
from app.models.option import Option
from app.models.attempt import Attempt
from app.models.attempt_answer import AttemptAnswer
from app.models.token_usage import TokenUsage
from app.models.analytics import AnalyticsEvent, QuizAnalytics
from app.models.role_change_request import RoleChangeRequest, RequestStatus


def create_role_change_requests_table():
    """Create the role_change_requests table."""
    print("📊 Creating role_change_requests table...")
    
    try:
        # Create only the role_change_requests table (not all tables)
        RoleChangeRequest.__table__.create(bind=engine)
        print("✅ role_change_requests table created successfully!")
        
        # Verify the table was created
        with SessionLocal() as db:
            result = db.execute(text("SELECT COUNT(*) FROM role_change_requests"))
            count = result.scalar()
            print(f"📈 Table verified: {count} existing records")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating table: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def verify_model():
    """Verify the model can be queried."""
    print("\n🔍 Verifying model...")
    
    try:
        with SessionLocal() as db:
            # Try to query the table
            requests = db.query(RoleChangeRequest).limit(5).all()
            print(f"✅ Model verification successful! Found {len(requests)} requests")
        return True
    except Exception as e:
        print(f"❌ Model verification failed: {str(e)}")
        return False


def main():
    """Run the migration."""
    print("=" * 80)
    print("🚀 Database Migration: Role Change Requests Table")
    print("=" * 80)
    print(f"\n📍 Database: {settings.DATABASE_URL.split('@')[-1] if '@' in settings.DATABASE_URL else settings.DATABASE_URL}")
    print()
    
    # Step 1: Create table
    if not create_role_change_requests_table():
        print("\n❌ Migration failed!")
        print("\n💡 Note: If the table already exists, this is expected.")
        print("   You can manually create it or continue if it's already there.")
        # Continue anyway to verify
    else:
        print("\n✅ Table creation successful!")
    
    # Step 2: Verify model
    if not verify_model():
        print("\n⚠️  Table created but model verification failed")
        sys.exit(1)
    
    print("\n" + "=" * 80)
    print("✅ Migration completed successfully!")
    print("=" * 80)
    print("\n📋 Next steps:")
    print("1. Restart your backend server")
    print("2. Users can now request role changes via API")
    print("3. Admins can review requests in the admin panel")
    print("\n📚 API Endpoints:")
    print("  POST   /api/v1/role-change-requests          - Request role change")
    print("  GET    /api/v1/role-change-requests/my-requests - Get my requests")
    print("  GET    /api/v1/role-change-requests/pending  - Get pending (admin)")
    print("  POST   /api/v1/role-change-requests/{id}/review - Review request (admin)")
    print()


if __name__ == "__main__":
    main()
