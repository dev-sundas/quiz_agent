#!/usr/bin/env python3
"""
Migration script to add time_limit and is_active columns to quizzes table.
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
            # Add time_limit column if not exists
            if 'time_limit' not in columns:
                print("Step 1: Adding time_limit column...")
                conn.execute(text("ALTER TABLE quizzes ADD COLUMN time_limit INTEGER"))
                conn.commit()
                print("✓ time_limit column added (NULL = no time limit)")
            else:
                print("✓ time_limit column already exists")

            # Add is_active column if not exists
            if 'is_active' not in columns:
                print("Step 2: Adding is_active column...")
                conn.execute(text("ALTER TABLE quizzes ADD COLUMN is_active BOOLEAN DEFAULT TRUE"))
                conn.commit()
                print("✓ is_active column added")
            else:
                print("✓ is_active column already exists")

            # Add max_attempts column if not exists (from previous migration)
            if 'max_attempts' not in columns:
                print("Step 3: Adding max_attempts column...")
                conn.execute(text("ALTER TABLE quizzes ADD COLUMN max_attempts INTEGER"))
                conn.commit()
                print("✓ max_attempts column added")
            else:
                print("✓ max_attempts column already exists")

            print("\n✅ Migration completed successfully!")
            print("New features:")
            print("  - time_limit: Set time limit in minutes (NULL = unlimited)")
            print("  - is_active: Enable/disable quiz (TRUE = enabled)")
            print("  - max_attempts: Max attempts per user (NULL = unlimited)")
            return True

        except Exception as e:
            conn.rollback()
            print(f"\n❌ Migration failed: {e}")
            return False

if __name__ == "__main__":
    success = migrate()
    exit(0 if success else 1)
