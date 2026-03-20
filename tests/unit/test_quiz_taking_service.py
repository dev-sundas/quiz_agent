"""
Unit tests for quiz taking service and scoring logic.
"""
import pytest
from datetime import datetime, timezone
from fastapi import HTTPException, status

from app.services.quiz_taking_service import QuizTakingService
from app.models.attempt import Attempt
from app.schemas.attempt import AttemptSubmit, AttemptAnswerCreate


class TestCalculateScore:
    """Tests for score calculation logic."""
    
    def test_calculate_score_all_correct(self, db_session, test_quiz_with_questions, test_user):
        """Test score calculation when all answers are correct."""
        # Create an attempt
        attempt = Attempt(
            quiz_id=test_quiz_with_questions.id,
            user_id=test_user.id,
            attempt_number=1,
            start_time=datetime.now(timezone.utc),
            score=0
        )
        db_session.add(attempt)
        db_session.commit()
        
        # Submit correct answers (Paris for Q1, Mars for Q2)
        submitted_answers = [
            AttemptAnswerCreate(question_id=1, option_id=1),  # Paris (correct)
            AttemptAnswerCreate(question_id=2, option_id=6),  # Mars (correct)
        ]
        
        service = QuizTakingService(db_session)
        score = service.calculate_score(attempt, submitted_answers)
        
        assert score == 2
    
    def test_calculate_score_all_incorrect(self, db_session, test_quiz_with_questions, test_user):
        """Test score calculation when all answers are incorrect."""
        attempt = Attempt(
            quiz_id=test_quiz_with_questions.id,
            user_id=test_user.id,
            attempt_number=1,
            start_time=datetime.now(timezone.utc),
            score=0
        )
        db_session.add(attempt)
        db_session.commit()
        
        # Submit incorrect answers
        submitted_answers = [
            AttemptAnswerCreate(question_id=1, option_id=2),  # London (incorrect)
            AttemptAnswerCreate(question_id=2, option_id=5),  # Venus (incorrect)
        ]
        
        service = QuizTakingService(db_session)
        score = service.calculate_score(attempt, submitted_answers)
        
        assert score == 0
    
    def test_calculate_score_partial_correct(self, db_session, test_quiz_with_questions, test_user):
        """Test score calculation when some answers are correct."""
        attempt = Attempt(
            quiz_id=test_quiz_with_questions.id,
            user_id=test_user.id,
            attempt_number=1,
            start_time=datetime.now(timezone.utc),
            score=0
        )
        db_session.add(attempt)
        db_session.commit()
        
        # Submit mixed answers
        submitted_answers = [
            AttemptAnswerCreate(question_id=1, option_id=1),  # Paris (correct)
            AttemptAnswerCreate(question_id=2, option_id=5),  # Venus (incorrect)
        ]
        
        service = QuizTakingService(db_session)
        score = service.calculate_score(attempt, submitted_answers)
        
        assert score == 1
    
    def test_calculate_score_no_answers(self, db_session, test_quiz_with_questions, test_user):
        """Test score calculation with no answers submitted."""
        attempt = Attempt(
            quiz_id=test_quiz_with_questions.id,
            user_id=test_user.id,
            attempt_number=1,
            start_time=datetime.now(timezone.utc),
            score=0
        )
        db_session.add(attempt)
        db_session.commit()
        
        service = QuizTakingService(db_session)
        score = service.calculate_score(attempt, [])
        
        assert score == 0
    
    def test_calculate_score_empty_quiz(self, db_session, test_quiz, test_user):
        """Test score calculation for quiz with no questions."""
        attempt = Attempt(
            quiz_id=test_quiz.id,
            user_id=test_user.id,
            attempt_number=1,
            start_time=datetime.now(timezone.utc),
            score=0
        )
        db_session.add(attempt)
        db_session.commit()
        
        service = QuizTakingService(db_session)
        score = service.calculate_score(attempt, [])
        
        assert score == 0


class TestStartNewQuizAttempt:
    """Tests for starting quiz attempts."""
    
    def test_start_attempt_success(self, db_session, test_quiz, test_user):
        """Test successfully starting a new quiz attempt."""
        service = QuizTakingService(db_session)
        attempt = service.start_new_quiz_attempt(test_quiz.id, test_user)
        
        assert attempt is not None
        assert attempt.quiz_id == test_quiz.id
        assert attempt.user_id == test_user.id
        assert attempt.attempt_number == 1
        assert attempt.end_time is None
    
    def test_start_attempt_quiz_not_found(self, db_session, test_user):
        """Test starting attempt for non-existent quiz."""
        service = QuizTakingService(db_session)
        
        with pytest.raises(HTTPException) as exc_info:
            service.start_new_quiz_attempt(9999, test_user)
        
        assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
    
    def test_start_attempt_multiple_attempts(self, db_session, test_quiz, test_user):
        """Test starting multiple attempts increments attempt number."""
        service = QuizTakingService(db_session)
        
        attempt1 = service.start_new_quiz_attempt(test_quiz.id, test_user)
        attempt2 = service.start_new_quiz_attempt(test_quiz.id, test_user)
        
        assert attempt1.attempt_number == 1
        assert attempt2.attempt_number == 2
    
    def test_start_attempt_active_attempt_exists(self, db_session, test_quiz, test_user):
        """Test starting attempt when active attempt exists."""
        service = QuizTakingService(db_session)
        
        # Start first attempt (don't submit)
        service.start_new_quiz_attempt(test_quiz.id, test_user)
        
        # Try to start another
        with pytest.raises(HTTPException) as exc_info:
            service.start_new_quiz_attempt(test_quiz.id, test_user)
        
        assert exc_info.value.status_code == status.HTTP_409_CONFLICT
        assert "active attempt" in str(exc_info.value.detail).lower()


class TestSubmitQuizAttempt:
    """Tests for submitting quiz attempts."""
    
    def test_submit_attempt_success(self, db_session, test_quiz_with_questions, test_user):
        """Test successfully submitting a quiz attempt."""
        service = QuizTakingService(db_session)
        
        # Start attempt
        attempt = service.start_new_quiz_attempt(test_quiz_with_questions.id, test_user)
        
        # Submit answers
        attempt_submit = AttemptSubmit(
            answers=[
                AttemptAnswerCreate(question_id=1, option_id=1),  # Correct
                AttemptAnswerCreate(question_id=2, option_id=6),  # Correct
            ]
        )
        
        submitted_attempt = service.submit_quiz_attempt(attempt.id, attempt_submit, test_user)
        
        assert submitted_attempt is not None
        assert submitted_attempt.score == 2
        assert submitted_attempt.end_time is not None
        assert submitted_attempt.submitted_at is not None
    
    def test_submit_attempt_not_found(self, db_session, test_user):
        """Test submitting non-existent attempt."""
        service = QuizTakingService(db_session)
        attempt_submit = AttemptSubmit(answers=[])
        
        with pytest.raises(HTTPException) as exc_info:
            service.submit_quiz_attempt(9999, attempt_submit, test_user)
        
        assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
    
    def test_submit_attempt_not_authorized(self, db_session, test_quiz, test_user, test_creator_user):
        """Test submitting attempt for another user."""
        service = QuizTakingService(db_session)
        
        # Start attempt as test_user
        attempt = service.start_new_quiz_attempt(test_quiz.id, test_user)
        
        # Try to submit as different user
        attempt_submit = AttemptSubmit(answers=[])
        
        with pytest.raises(HTTPException) as exc_info:
            service.submit_quiz_attempt(attempt.id, attempt_submit, test_creator_user)
        
        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
    
    def test_submit_attempt_already_submitted(self, db_session, test_quiz, test_user):
        """Test submitting already submitted attempt."""
        service = QuizTakingService(db_session)
        
        # Start and submit attempt
        attempt = service.start_new_quiz_attempt(test_quiz.id, test_user)
        attempt.end_time = datetime.now(timezone.utc)
        attempt.submitted_at = datetime.now(timezone.utc)
        db_session.commit()
        
        attempt_submit = AttemptSubmit(answers=[])
        
        with pytest.raises(HTTPException) as exc_info:
            service.submit_quiz_attempt(attempt.id, attempt_submit, test_user)
        
        assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
        assert "already submitted" in str(exc_info.value.detail).lower()


class TestGetAttemptDetails:
    """Tests for getting attempt details."""
    
    def test_get_attempt_details_success(self, db_session, test_quiz_with_questions, test_user):
        """Test successfully getting attempt details."""
        service = QuizTakingService(db_session)
        
        # Start and submit attempt
        attempt = service.start_new_quiz_attempt(test_quiz_with_questions.id, test_user)
        attempt_submit = AttemptSubmit(
            answers=[
                AttemptAnswerCreate(question_id=1, option_id=1),
                AttemptAnswerCreate(question_id=2, option_id=6),
            ]
        )
        submitted_attempt = service.submit_quiz_attempt(attempt.id, attempt_submit, test_user)
        
        # Get details
        details = service.get_attempt_details(attempt.id, test_user)
        
        assert details is not None
        assert details.quiz_id == test_quiz_with_questions.id
        assert details.score == 2
        assert len(details.questions) == 2
    
    def test_get_attempt_details_not_authorized(self, db_session, test_quiz, test_user, test_creator_user):
        """Test getting attempt details for another user."""
        service = QuizTakingService(db_session)
        attempt = service.start_new_quiz_attempt(test_quiz.id, test_user)
        
        with pytest.raises(HTTPException) as exc_info:
            service.get_attempt_details(attempt.id, test_creator_user)
        
        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN


class TestGetUserAttempts:
    """Tests for getting user attempts."""
    
    def test_get_user_attempts_empty(self, db_session, test_user):
        """Test getting attempts when none exist."""
        service = QuizTakingService(db_session)
        attempts = service.get_user_attempts(test_user.id)
        
        assert attempts == []
    
    def test_get_user_attempts_with_data(self, db_session, test_quiz, test_user):
        """Test getting attempts with existing data."""
        service = QuizTakingService(db_session)
        
        # Create and submit attempts
        attempt1 = service.start_new_quiz_attempt(test_quiz.id, test_user)
        attempt2 = service.start_new_quiz_attempt(test_quiz.id, test_user)
        
        attempts = service.get_user_attempts(test_user.id)
        
        assert len(attempts) == 2
