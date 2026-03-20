"""
Unit tests for quiz service.
"""
import pytest
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.services.quiz_service import (
    create_new_quiz,
    get_quiz_by_id,
    get_all_quizzes,
    update_existing_quiz,
    delete_existing_quiz,
)
from app.schemas.quiz import QuizCreate, QuizUpdate
from app.models.quiz import Quiz


class TestCreateNewQuiz:
    """Tests for quiz creation."""
    
    def test_create_quiz_success(self, db_session, test_creator_user):
        """Test successful quiz creation."""
        quiz_create = QuizCreate(
            title="Test Quiz",
            description="A test quiz"
        )
        
        quiz = create_new_quiz(db_session, quiz_create, test_creator_user)
        
        assert quiz is not None
        assert quiz.title == "Test Quiz"
        assert quiz.description == "A test quiz"
        assert quiz.creator_id == test_creator_user.id
    
    def test_create_quiz_with_empty_description(self, db_session, test_creator_user):
        """Test quiz creation with empty description."""
        quiz_create = QuizCreate(
            title="Test Quiz",
            description=""
        )
        
        quiz = create_new_quiz(db_session, quiz_create, test_creator_user)
        
        assert quiz is not None
        assert quiz.title == "Test Quiz"
        assert quiz.description == ""


class TestGetQuizById:
    """Tests for getting quiz by ID."""
    
    def test_get_quiz_success(self, db_session, test_quiz):
        """Test successful quiz retrieval."""
        quiz = get_quiz_by_id(db_session, test_quiz.id)
        
        assert quiz is not None
        assert quiz.id == test_quiz.id
        assert quiz.title == test_quiz.title
    
    def test_get_quiz_not_found(self, db_session):
        """Test getting non-existent quiz."""
        with pytest.raises(HTTPException) as exc_info:
            get_quiz_by_id(db_session, 9999)
        
        assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
        assert "Quiz not found" in str(exc_info.value.detail)


class TestGetAllQuizzes:
    """Tests for getting all quizzes."""
    
    def test_get_all_quizzes_empty(self, db_session):
        """Test getting quizzes when none exist."""
        quizzes = get_all_quizzes(db_session)
        
        assert quizzes == []
    
    def test_get_all_quizzes_with_data(self, db_session, test_quiz):
        """Test getting quizzes with existing data."""
        quizzes = get_all_quizzes(db_session)
        
        assert len(quizzes) == 1
        assert quizzes[0].id == test_quiz.id
    
    def test_get_all_quizzes_pagination(self, db_session, test_creator_user):
        """Test quiz pagination."""
        # Create multiple quizzes
        for i in range(5):
            quiz = Quiz(
                title=f"Quiz {i}",
                description=f"Description {i}",
                creator_id=test_creator_user.id
            )
            db_session.add(quiz)
        db_session.commit()
        
        # Get first 2
        quizzes = get_all_quizzes(db_session, skip=0, limit=2)
        assert len(quizzes) == 2
        
        # Get next 2
        quizzes = get_all_quizzes(db_session, skip=2, limit=2)
        assert len(quizzes) == 2
        
        # Get all
        quizzes = get_all_quizzes(db_session, skip=0, limit=100)
        assert len(quizzes) == 5


class TestUpdateExistingQuiz:
    """Tests for updating quizzes."""
    
    def test_update_quiz_success(self, db_session, test_quiz, test_creator_user):
        """Test successful quiz update by creator."""
        quiz_update = QuizUpdate(
            title="Updated Title",
            description="Updated description"
        )
        
        updated_quiz = update_existing_quiz(
            db_session, test_quiz.id, quiz_update, test_creator_user
        )
        
        assert updated_quiz.title == "Updated Title"
        assert updated_quiz.description == "Updated description"
    
    def test_update_quiz_not_found(self, db_session, test_creator_user):
        """Test updating non-existent quiz."""
        quiz_update = QuizUpdate(
            title="Updated Title",
            description="Updated description"
        )
        
        with pytest.raises(HTTPException) as exc_info:
            update_existing_quiz(db_session, 9999, quiz_update, test_creator_user)
        
        assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
    
    def test_update_quiz_not_authorized(self, db_session, test_quiz, test_user):
        """Test updating quiz without authorization."""
        quiz_update = QuizUpdate(
            title="Updated Title",
            description="Updated description"
        )
        
        with pytest.raises(HTTPException) as exc_info:
            update_existing_quiz(db_session, test_quiz.id, quiz_update, test_user)
        
        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
        assert "Not authorized" in str(exc_info.value.detail)
    
    def test_update_quiz_admin_can_update(self, db_session, test_quiz):
        """Test admin can update any quiz."""
        # Create admin user
        from app.core.security import get_password_hash
        admin = User(
            email="admin@example.com",
            username="adminuser",
            hashed_password=get_password_hash("password123"),
            role="admin"
        )
        db_session.add(admin)
        db_session.commit()
        
        quiz_update = QuizUpdate(
            title="Updated by Admin",
            description="Admin update"
        )
        
        updated_quiz = update_existing_quiz(
            db_session, test_quiz.id, quiz_update, admin
        )
        
        assert updated_quiz.title == "Updated by Admin"


class TestDeleteExistingQuiz:
    """Tests for deleting quizzes."""
    
    def test_delete_quiz_success(self, db_session, test_quiz, test_creator_user):
        """Test successful quiz deletion by creator."""
        result = delete_existing_quiz(db_session, test_quiz.id, test_creator_user)
        
        assert result is not None
        assert "message" in result
        
        # Verify quiz is deleted
        deleted_quiz = db_session.query(Quiz).filter(Quiz.id == test_quiz.id).first()
        assert deleted_quiz is None
    
    def test_delete_quiz_not_found(self, db_session, test_creator_user):
        """Test deleting non-existent quiz."""
        with pytest.raises(HTTPException) as exc_info:
            delete_existing_quiz(db_session, 9999, test_creator_user)
        
        assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
    
    def test_delete_quiz_not_authorized(self, db_session, test_quiz, test_user):
        """Test deleting quiz without authorization."""
        with pytest.raises(HTTPException) as exc_info:
            delete_existing_quiz(db_session, test_quiz.id, test_user)
        
        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
        assert "Not authorized" in str(exc_info.value.detail)
    
    def test_delete_quiz_admin_can_delete(self, db_session, test_quiz):
        """Test admin can delete any quiz."""
        from app.core.security import get_password_hash
        admin = User(
            email="admin@example.com",
            username="adminuser",
            hashed_password=get_password_hash("password123"),
            role="admin"
        )
        db_session.add(admin)
        db_session.commit()
        
        result = delete_existing_quiz(db_session, test_quiz.id, admin)
        
        assert result is not None
        deleted_quiz = db_session.query(Quiz).filter(Quiz.id == test_quiz.id).first()
        assert deleted_quiz is None
