#!/usr/bin/env python3
"""
Add sample quizzes to the database for testing.
Run this script to populate your database with sample quizzes.
"""

import sys
import os

# Add the app directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from app.core.database import engine, Base
# Import ALL models first to ensure relationships are resolved
from app.models.user import User
from app.models.quiz import Quiz
from app.models.question import Question
from app.models.option import Option
from app.models.attempt import Attempt
from app.models.attempt_answer import AttemptAnswer
from app.models.refresh_token import RefreshToken

def create_sample_quizzes():
    """Create sample quizzes with questions and options."""
    
    # Create tables if they don't exist
    Base.metadata.create_all(bind=engine)
    
    with Session(engine) as db:
        # Check if quizzes already exist
        existing_quizzes = db.query(Quiz).count()
        if existing_quizzes > 0:
            print(f"Database already has {existing_quizzes} quizzes. Skipping...")
            return
        
        # Sample Quiz 1: Python Basics
        quiz1 = Quiz(
            title="Python Basics",
            description="Test your knowledge of Python programming fundamentals",
            creator_id=1,  # Default to first user or admin
        )
        db.add(quiz1)
        db.flush()
        
        # Question 1
        q1 = Question(quiz_id=quiz1.id, text="What is Python?")
        db.add(q1)
        db.flush()
        
        db.add(Option(question_id=q1.id, text="A snake", is_correct=False))
        db.add(Option(question_id=q1.id, text="A programming language", is_correct=True))
        db.add(Option(question_id=q1.id, text="A type of computer", is_correct=False))
        db.add(Option(question_id=q1.id, text="A web browser", is_correct=False))
        
        # Question 2
        q2 = Question(quiz_id=quiz1.id, text="Which keyword is used to define a function in Python?")
        db.add(q2)
        db.flush()
        
        db.add(Option(question_id=q2.id, text="function", is_correct=False))
        db.add(Option(question_id=q2.id, text="def", is_correct=True))
        db.add(Option(question_id=q2.id, text="define", is_correct=False))
        db.add(Option(question_id=q2.id, text="func", is_correct=False))
        
        # Question 3
        q3 = Question(quiz_id=quiz1.id, text="What data type is used to store text in Python?")
        db.add(q3)
        db.flush()
        
        db.add(Option(question_id=q3.id, text="int", is_correct=False))
        db.add(Option(question_id=q3.id, text="float", is_correct=False))
        db.add(Option(question_id=q3.id, text="str", is_correct=True))
        db.add(Option(question_id=q3.id, text="bool", is_correct=False))
        
        # Sample Quiz 2: Web Development
        quiz2 = Quiz(
            title="Web Development Fundamentals",
            description="Test your knowledge of HTML, CSS, and JavaScript",
            creator_id=1,
        )
        db.add(quiz2)
        db.flush()
        
        # Question 1
        q4 = Question(quiz_id=quiz2.id, text="What does HTML stand for?")
        db.add(q4)
        db.flush()
        
        db.add(Option(question_id=q4.id, text="Hyper Text Markup Language", is_correct=True))
        db.add(Option(question_id=q4.id, text="High Tech Modern Language", is_correct=False))
        db.add(Option(question_id=q4.id, text="Hyperlink Text Markup Language", is_correct=False))
        db.add(Option(question_id=q4.id, text="Home Tool Markup Language", is_correct=False))
        
        # Question 2
        q5 = Question(quiz_id=quiz2.id, text="Which CSS property controls text color?")
        db.add(q5)
        db.flush()
        
        db.add(Option(question_id=q5.id, text="text-color", is_correct=False))
        db.add(Option(question_id=q5.id, text="font-color", is_correct=False))
        db.add(Option(question_id=q5.id, text="color", is_correct=True))
        db.add(Option(question_id=q5.id, text="foreground", is_correct=False))
        
        # Sample Quiz 3: General Knowledge
        quiz3 = Quiz(
            title="General Knowledge Quiz",
            description="Test your general knowledge with these fun questions",
            creator_id=1,
        )
        db.add(quiz3)
        db.flush()
        
        # Question 1
        q6 = Question(quiz_id=quiz3.id, text="What is the capital of France?")
        db.add(q6)
        db.flush()
        
        db.add(Option(question_id=q6.id, text="London", is_correct=False))
        db.add(Option(question_id=q6.id, text="Berlin", is_correct=False))
        db.add(Option(question_id=q6.id, text="Paris", is_correct=True))
        db.add(Option(question_id=q6.id, text="Madrid", is_correct=False))
        
        # Question 2
        q7 = Question(quiz_id=quiz3.id, text="Which planet is known as the Red Planet?")
        db.add(q7)
        db.flush()
        
        db.add(Option(question_id=q7.id, text="Venus", is_correct=False))
        db.add(Option(question_id=q7.id, text="Mars", is_correct=True))
        db.add(Option(question_id=q7.id, text="Jupiter", is_correct=False))
        db.add(Option(question_id=q7.id, text="Saturn", is_correct=False))
        
        # Commit all changes
        db.commit()
        
        print("✓ Sample quizzes created successfully!")
        print(f"  - {quiz1.title} (3 questions)")
        print(f"  - {quiz2.title} (2 questions)")
        print(f"  - {quiz3.title} (2 questions)")
        print("\nYou can now view these quizzes on the homepage!")

if __name__ == "__main__":
    create_sample_quizzes()
