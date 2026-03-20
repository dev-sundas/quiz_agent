#!/usr/bin/env python3
"""
Migration script to add username column to users table.
Run this script once to update your existing database schema.
"""

import os
import random
import string
from dotenv import load_dotenv
from sqlalchemy import create_engine, text, inspect

load_dotenv()

SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", "")

def generate_random_username(length=8):
    """Generate a random username"""
    return "user_" + ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))

def migrate():
    if not SQLALCHEMY_DATABASE_URL:
        print("ERROR: DATABASE_URL not found in environment")
        return False

    print(f"Connecting to database...")
    engine = create_engine(SQLALCHEMY_DATABASE_URL)
    
    # Check if username column already exists
    inspector = inspect(engine)
    columns = [col['name'] for col in inspector.get_columns('users')]
    
    if 'username' in columns:
        print("✓ Username column already exists. Migration not needed.")
        return True
    
    if 'email' not in columns:
        print("ERROR: email column not found. Database schema issue.")
        return False

    print(f"Found columns: {columns}")
    print("Starting migration...")
    
    with engine.connect() as conn:
        try:
            # Step 1: Add username column (nullable temporarily)
            print("Step 1: Adding username column...")
            conn.execute(text("ALTER TABLE users ADD COLUMN username VARCHAR(50)"))
            conn.commit()
            print("✓ Username column added")
            
            # Step 2: Generate usernames for existing users
            print("Step 2: Generating usernames for existing users...")
            users = conn.execute(text("SELECT id, email FROM users WHERE username IS NULL")).fetchall()
            for user in users:
                random_username = generate_random_username()
                conn.execute(
                    text("UPDATE users SET username = :username WHERE id = :id"),
                    {"username": random_username, "id": user.id}
                )
            conn.commit()
            print(f"✓ Generated usernames for {len(users)} existing user(s)")
            
            # Step 3: Make username column NOT NULL
            print("Step 3: Making username column NOT NULL...")
            conn.execute(text("ALTER TABLE users ALTER COLUMN username SET NOT NULL"))
            conn.commit()
            print("✓ Username column set to NOT NULL")
            
            # Step 4: Create unique index on username
            print("Step 4: Creating unique index on username...")
            conn.execute(text("CREATE UNIQUE INDEX ix_users_username ON users (username)"))
            conn.commit()
            print("✓ Unique index created on username")
            
            print("\n✅ Migration completed successfully!")
            print("Note: Existing users have been assigned random usernames.")
            print("Users can update their usernames from their profile settings.")
            return True
            
        except Exception as e:
            conn.rollback()
            print(f"\n❌ Migration failed: {e}")
            return False

if __name__ == "__main__":
    success = migrate()
    exit(0 if success else 1)
