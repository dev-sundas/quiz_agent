#!/usr/bin/env python3
"""
Migration script to add max_attempts and shuffle_questions columns to quizzes table.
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
    columns = [col['name'] for col in inspector.get_columns('quizzes')]
    
    print(f"Found columns: {columns}")
    
    with engine.connect() as conn:
        try:
            # Add max_attempts column if not exists
            if 'max_attempts' not in columns:
                print("Step 1: Adding max_attempts column...")
                conn.execute(text("ALTER TABLE quizzes ADD COLUMN max_attempts INTEGER"))
                conn.commit()
                print("✓ max_attempts column added")
            else:
                print("✓ max_attempts column already exists")
            
            # Add shuffle_questions column if not exists
            if 'shuffle_questions' not in columns:
                print("Step 2: Adding shuffle_questions column...")
                conn.execute(text("ALTER TABLE quizzes ADD COLUMN shuffle_questions BOOLEAN DEFAULT FALSE"))
                conn.commit()
                print("✓ shuffle_questions column added")
            else:
                print("✓ shuffle_questions column already exists")
            
            print("\n✅ Migration completed successfully!")
            print("Note: Existing quizzes have unlimited attempts and no shuffling by default.")
            return True
            
        except Exception as e:
            conn.rollback()
            print(f"\n❌ Migration failed: {e}")
            return False

if __name__ == "__main__":
    success = migrate()
    exit(0 if success else 1)
