"""
Test configuration and fixtures for Quiz Agent tests.
"""
import os
import pytest
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.main import app
from app.core.database import Base, get_db
from app.core.config import settings
from app.models.user import User
from app.models.quiz import Quiz
from app.models.question import Question
from app.models.option import Option
from app.models.attempt import Attempt
from app.models.attempt_answer import AttemptAnswer
from app.models.refresh_token import RefreshToken

# Test database URL - using SQLite for fast in-memory tests
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture(scope="session")
def test_engine():
    """Create a test database engine."""
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def db_session(test_engine) -> Generator:
    """Create a test database session."""
    SessionTesting = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    session = SessionTesting()
    
    # Create tables for each test
    Base.metadata.create_all(bind=test_engine)
    
    try:
        yield session
    finally:
        session.close()
        # Drop tables after each test
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def client(db_session) -> Generator:
    """Create a test client with database override."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def test_user(db_session):
    """Create a test user."""
    from app.core.security import get_password_hash
    
    user = User(
        email="test@example.com",
        username="testuser",
        hashed_password=get_password_hash("testpassword123"),
        role="user"
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_creator_user(db_session):
    """Create a test creator user."""
    from app.core.security import get_password_hash
    
    user = User(
        email="creator@example.com",
        username="creatoruser",
        hashed_password=get_password_hash("testpassword123"),
        role="creator"
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_quiz(db_session, test_creator_user):
    """Create a test quiz."""
    quiz = Quiz(
        title="Test Quiz",
        description="A test quiz for unit testing",
        creator_id=test_creator_user.id
    )
    db_session.add(quiz)
    db_session.commit()
    db_session.refresh(quiz)
    return quiz


@pytest.fixture
def test_quiz_with_questions(db_session, test_quiz):
    """Create a test quiz with questions and options."""
    # Create questions
    question1 = Question(
        quiz_id=test_quiz.id,
        text="What is the capital of France?"
    )
    question2 = Question(
        quiz_id=test_quiz.id,
        text="Which planet is known as the Red Planet?"
    )
    db_session.add_all([question1, question2])
    db_session.commit()
    
    # Create options for question 1
    option1_q1 = Option(question_id=question1.id, text="Paris", is_correct=True)
    option2_q1 = Option(question_id=question1.id, text="London", is_correct=False)
    option3_q1 = Option(question_id=question1.id, text="Berlin", is_correct=False)
    option4_q1 = Option(question_id=question1.id, text="Madrid", is_correct=False)
    
    # Create options for question 2
    option1_q2 = Option(question_id=question2.id, text="Venus", is_correct=False)
    option2_q2 = Option(question_id=question2.id, text="Mars", is_correct=True)
    option3_q2 = Option(question_id=question2.id, text="Jupiter", is_correct=False)
    option4_q2 = Option(question_id=question2.id, text="Saturn", is_correct=False)
    
    db_session.add_all([
        option1_q1, option2_q1, option3_q1, option4_q1,
        option1_q2, option2_q2, option3_q2, option4_q2
    ])
    db_session.commit()
    
    return test_quiz


@pytest.fixture
def auth_headers(client, test_user):
    """Get authentication headers for test user."""
    from app.core.security import create_access_token, create_refresh_token
    from app.core.config import settings
    from datetime import timedelta
    
    access_token = create_access_token(
        data={"sub": test_user.email, "user_id": test_user.id, "role": test_user.role},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture
def creator_auth_headers(client, test_creator_user):
    """Get authentication headers for test creator user."""
    from app.core.security import create_access_token, create_refresh_token
    from app.core.config import settings
    from datetime import timedelta
    
    access_token = create_access_token(
        data={"sub": test_creator_user.email, "user_id": test_creator_user.id, "role": test_creator_user.role},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    
    return {"Authorization": f"Bearer {access_token}"}
