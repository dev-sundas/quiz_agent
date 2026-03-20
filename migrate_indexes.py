#!/usr/bin/env python3
"""
Migration script to add database indexes for performance optimization.
"""

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text, inspect

load_dotenv()

SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", "")

def migrate():
    if not SQLALCHEMY_DATABASE_URL:
        print("ERROR: DATABASE_URL not found in environment")
        return False

    print(f"Connecting to database...")
    engine = create_engine(SQLALCHEMY_DATABASE_URL)
    
    inspector = inspect(engine)
    
    with engine.connect() as conn:
        try:
            # Get existing indexes
            existing_indexes = inspector.get_indexes('attempts')
            existing_index_names = [idx['name'] for idx in existing_indexes]
            
            print(f"Existing indexes on attempts: {existing_index_names}")
            
            # Create index on attempts (user_id, quiz_id) for faster lookups
            if 'ix_attempts_user_quiz' not in existing_index_names:
                print("Step 1: Creating index on attempts(user_id, quiz_id)...")
                conn.execute(text("CREATE INDEX ix_attempts_user_quiz ON attempts (user_id, quiz_id)"))
                conn.commit()
                print("✓ Index created")
            else:
                print("✓ Index ix_attempts_user_quiz already exists")
            
            # Create index on attempts (quiz_id) for analytics
            if 'ix_attempts_quiz_id' not in existing_index_names:
                print("Step 2: Creating index on attempts(quiz_id)...")
                conn.execute(text("CREATE INDEX ix_attempts_quiz_id ON attempts (quiz_id)"))
                conn.commit()
                print("✓ Index created")
            else:
                print("✓ Index ix_attempts_quiz_id already exists")
            
            # Create index on attempts (submitted_at) for ordering
            if 'ix_attempts_submitted_at' not in existing_index_names:
                print("Step 3: Creating index on attempts(submitted_at)...")
                conn.execute(text("CREATE INDEX ix_attempts_submitted_at ON attempts (submitted_at DESC)"))
                conn.commit()
                print("✓ Index created")
            else:
                print("✓ Index ix_attempts_submitted_at already exists")
            
            # Get quizzes indexes
            quiz_indexes = inspector.get_indexes('quizzes')
            quiz_index_names = [idx['name'] for idx in quiz_indexes]
            
            print(f"\nExisting indexes on quizzes: {quiz_index_names}")
            
            # Create index on quizzes (creator_id) for filtering
            if 'ix_quizzes_creator' not in quiz_index_names:
                print("Step 4: Creating index on quizzes(creator_id)...")
                conn.execute(text("CREATE INDEX ix_quizzes_creator ON quizzes (creator_id)"))
                conn.commit()
                print("✓ Index created")
            else:
                print("✓ Index ix_quizzes_creator already exists")
            
            print("\n✅ Index optimization completed successfully!")
            print("Database queries should now be faster for:")
            print("  - User attempt lookups")
            print("  - Quiz analytics queries")
            print("  - Attempt history ordering")
            print("  - Creator quiz filtering")
            return True
            
        except Exception as e:
            conn.rollback()
            print(f"\n❌ Migration failed: {e}")
            return False

if __name__ == "__main__":
    success = migrate()
    exit(0 if success else 1)
