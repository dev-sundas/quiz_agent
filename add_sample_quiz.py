#!/usr/bin/env python3
"""
Script to add a sample quiz to the database.
"""

import os
import sys
from dotenv import load_dotenv
from sqlalchemy.orm import Session

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import SessionLocal, engine, Base
# Import ALL models first to ensure relationships are resolved
from app.models.user import User
from app.models.quiz import Quiz
from app.models.question import Question
from app.models.option import Option
from app.models.attempt import Attempt
from app.models.attempt_answer import AttemptAnswer
from app.models.refresh_token import RefreshToken
from app.schemas.quiz import QuizCreate

load_dotenv()

def create_sample_quiz():
    """Create a sample quiz with questions and options."""
    
    db = SessionLocal()
    
    try:
        # Get or create a test user (creator)
        test_user = db.query(User).filter(User.email == "creator@quizagent.com").first()
        
        if not test_user:
            print("Creating test creator user...")
            test_user = User(
                email="creator@quizagent.com",
                username="quiz_creator",
                role="creator",
                hashed_password="$2b$12$EixkQS8RwZ9kZvZ8kZvZ8kZvZ8kZvZ8kZvZ8kZvZ8kZvZ8kZvZ8k"  # "password123"
            )
            db.add(test_user)
            db.commit()
            db.refresh(test_user)
            print("✓ Test creator user created")
        else:
            print("✓ Test creator user found")
        
        # Create sample quiz
        print("\nCreating sample quiz: 'Python Programming Basics'...")
        
        quiz = Quiz(
            title="Python Programming Basics",
            description="Test your knowledge of Python programming fundamentals including variables, data types, loops, and functions.",
            creator_id=test_user.id,
            time_limit=30,  # 30 minutes
            max_attempts=3,
            shuffle_questions=True,
            is_active=True
        )
        
        db.add(quiz)
        db.commit()
        db.refresh(quiz)
        print("✓ Quiz created")
        
        # Add questions
        questions_data = [
            {
                "text": "What is the correct way to create a variable in Python?",
                "options": [
                    {"text": "var x = 5", "is_correct": False},
                    {"text": "x = 5", "is_correct": True},
                    {"text": "int x = 5", "is_correct": False},
                    {"text": "dimension x as 5", "is_correct": False},
                ]
            },
            {
                "text": "Which of the following is NOT a valid Python data type?",
                "options": [
                    {"text": "List", "is_correct": False},
                    {"text": "Dictionary", "is_correct": False},
                    {"text": "Array", "is_correct": True},
                    {"text": "Tuple", "is_correct": False},
                ]
            },
            {
                "text": "What keyword is used to create a function in Python?",
                "options": [
                    {"text": "function", "is_correct": False},
                    {"text": "def", "is_correct": True},
                    {"text": "func", "is_correct": False},
                    {"text": "define", "is_correct": False},
                ]
            },
            {
                "text": "What is the output of: print(2 ** 3)?",
                "options": [
                    {"text": "6", "is_correct": False},
                    {"text": "8", "is_correct": True},
                    {"text": "9", "is_correct": False},
                    {"text": "5", "is_correct": False},
                ]
            },
            {
                "text": "Which loop is used to iterate over a sequence in Python?",
                "options": [
                    {"text": "while loop", "is_correct": False},
                    {"text": "for loop", "is_correct": True},
                    {"text": "do-while loop", "is_correct": False},
                    {"text": "foreach loop", "is_correct": False},
                ]
            },
            {
                "text": "What is the correct way to start a comment in Python?",
                "options": [
                    {"text": "//", "is_correct": False},
                    {"text": "/*", "is_correct": False},
                    {"text": "#", "is_correct": True},
                    {"text": "--", "is_correct": False},
                ]
            },
            {
                "text": "Which method is used to add an item to the end of a list?",
                "options": [
                    {"text": "insert()", "is_correct": False},
                    {"text": "add()", "is_correct": False},
                    {"text": "append()", "is_correct": True},
                    {"text": "extend()", "is_correct": False},
                ]
            },
            {
                "text": "What does len() function do?",
                "options": [
                    {"text": "Creates a list", "is_correct": False},
                    {"text": "Returns the length of an object", "is_correct": True},
                    {"text": "Converts to integer", "is_correct": False},
                    {"text": "Loops through items", "is_correct": False},
                ]
            },
            {
                "text": "Which operator is used for division with remainder?",
                "options": [
                    {"text": "/", "is_correct": False},
                    {"text": "//", "is_correct": False},
                    {"text": "%", "is_correct": True},
                    {"text": "**", "is_correct": False},
                ]
            },
            {
                "text": "What is the correct way to import a module in Python?",
                "options": [
                    {"text": "include module", "is_correct": False},
                    {"text": "import module", "is_correct": True},
                    {"text": "using module", "is_correct": False},
                    {"text": "require module", "is_correct": False},
                ]
            },
        ]
        
        print(f"\nAdding {len(questions_data)} questions...")
        
        for q_data in questions_data:
            question = Question(
                quiz_id=quiz.id,
                text=q_data["text"]
            )
            db.add(question)
            db.commit()
            db.refresh(question)
            
            for opt_data in q_data["options"]:
                option = Option(
                    question_id=question.id,
                    text=opt_data["text"],
                    is_correct=opt_data["is_correct"]
                )
                db.add(option)
            
            db.commit()
            print(f"  ✓ Added question: {question.text[:50]}...")
        
        print("\n" + "="*60)
        print("✅ Sample quiz created successfully!")
        print("="*60)
        print(f"\nQuiz Details:")
        print(f"  Title: {quiz.title}")
        print(f"  ID: {quiz.id}")
        print(f"  Questions: {len(questions_data)}")
        print(f"  Time Limit: {quiz.time_limit} minutes")
        print(f"  Max Attempts: {quiz.max_attempts}")
        print(f"  Active: {quiz.is_active}")
        print(f"  Shuffle Questions: {quiz.shuffle_questions}")
        print("\nYou can now access this quiz at:")
        print(f"  Frontend: http://localhost:3000/quizzes/{quiz.id}")
        print(f"  Backend API: http://localhost:8000/api/v1/quizzes/{quiz.id}")
        print("="*60)
        
        return quiz
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ Error creating quiz: {e}")
        import traceback
        traceback.print_exc()
        return None
    finally:
        db.close()

if __name__ == "__main__":
    create_sample_quiz()
