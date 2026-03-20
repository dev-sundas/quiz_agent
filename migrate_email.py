#!/usr/bin/env python3
"""
Migration script to add email column to users table and migrate username data.
Run this script once to update your existing database schema.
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
    
    # Check if email column already exists
    inspector = inspect(engine)
    columns = [col['name'] for col in inspector.get_columns('users')]
    
    if 'email' in columns:
        print("✓ Email column already exists. Migration not needed.")
        return True
    
    if 'username' not in columns:
        print("ERROR: username column not found. Database may already be migrated or corrupted.")
        return False

    print(f"Found columns: {columns}")
    print("Starting migration...")
    
    with engine.connect() as conn:
        try:
            # Step 1: Add email column
            print("Step 1: Adding email column...")
            conn.execute(text("ALTER TABLE users ADD COLUMN email VARCHAR(100)"))
            conn.commit()
            print("✓ Email column added")
            
            # Step 2: Migrate username data to email (for existing users)
            print("Step 2: Migrating username data to email...")
            conn.execute(text("""
                UPDATE users 
                SET email = username || '@localhost'
                WHERE email IS NULL
            """))
            conn.commit()
            print("✓ Username data migrated to email")
            
            # Step 3: Make email column NOT NULL
            print("Step 3: Making email column NOT NULL...")
            conn.execute(text("ALTER TABLE users ALTER COLUMN email SET NOT NULL"))
            conn.commit()
            print("✓ Email column set to NOT NULL")
            
            # Step 4: Create unique index on email
            print("Step 4: Creating unique index on email...")
            conn.execute(text("CREATE UNIQUE INDEX ix_users_email ON users (email)"))
            conn.commit()
            print("✓ Unique index created on email")
            
            # Step 5: Drop username column (optional - comment out if you want to keep it)
            print("Step 5: Dropping username column...")
            conn.execute(text("ALTER TABLE users DROP COLUMN username"))
            conn.commit()
            print("✓ Username column dropped")
            
            print("\n✅ Migration completed successfully!")
            print("Note: Existing users now have emails in the format: username@localhost")
            return True
            
        except Exception as e:
            conn.rollback()
            print(f"\n❌ Migration failed: {e}")
            return False

if __name__ == "__main__":
    success = migrate()
    exit(0 if success else 1)
