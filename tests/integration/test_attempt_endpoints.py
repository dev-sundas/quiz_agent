"""
Integration tests for attempt endpoints.
"""
import pytest
from fastapi import status


class TestStartQuizAttempt:
    """Integration tests for POST /api/v1/quizzes/{id}/start."""
    
    def test_start_attempt_success(self, client, test_quiz, auth_headers):
        """Test successfully starting a quiz attempt."""
        response = client.post(
            f"/api/v1/quizzes/{test_quiz.id}/start",
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["quiz_id"] == test_quiz.id
        assert data["user_id"] is not None
        assert data["attempt_number"] == 1
        assert data["end_time"] is None
    
    def test_start_attempt_quiz_not_found(self, client, auth_headers):
        """Test starting attempt for non-existent quiz."""
        response = client.post(
            "/api/v1/quizzes/9999/start",
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_start_attempt_unauthorized(self, client, test_quiz):
        """Test starting attempt without authentication."""
        response = client.post(f"/api/v1/quizzes/{test_quiz.id}/start")
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_start_attempt_multiple(self, client, test_quiz, auth_headers):
        """Test starting multiple attempts increments number."""
        # Start first attempt
        response1 = client.post(
            f"/api/v1/quizzes/{test_quiz.id}/start",
            headers=auth_headers
        )
        
        # Start second attempt (without submitting first)
        response2 = client.post(
            f"/api/v1/quizzes/{test_quiz.id}/start",
            headers=auth_headers
        )
        
        assert response1.status_code == status.HTTP_200_OK
        assert response2.status_code == status.HTTP_200_OK
        assert response1.json()["attempt_number"] == 1
        assert response2.json()["attempt_number"] == 2


class TestSubmitQuizAttempt:
    """Integration tests for POST /api/v1/attempts/{id}/submit."""
    
    def test_submit_attempt_success(self, client, test_quiz_with_questions, auth_headers):
        """Test successfully submitting a quiz attempt."""
        # Start attempt
        start_response = client.post(
            f"/api/v1/quizzes/{test_quiz_with_questions.id}/start",
            headers=auth_headers
        )
        attempt_id = start_response.json()["id"]
        
        # Submit answers
        response = client.post(
            f"/api/v1/attempts/{attempt_id}/submit",
            json={
                "answers": [
                    {"question_id": 1, "option_id": 1},  # Correct
                    {"question_id": 2, "option_id": 6},  # Correct
                ]
            },
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["score"] == 2
        assert data["end_time"] is not None
    
    def test_submit_attempt_partial_correct(self, client, test_quiz_with_questions, auth_headers):
        """Test submitting with partial correct answers."""
        start_response = client.post(
            f"/api/v1/quizzes/{test_quiz_with_questions.id}/start",
            headers=auth_headers
        )
        attempt_id = start_response.json()["id"]
        
        response = client.post(
            f"/api/v1/attempts/{attempt_id}/submit",
            json={
                "answers": [
                    {"question_id": 1, "option_id": 1},  # Correct
                    {"question_id": 2, "option_id": 5},  # Incorrect
                ]
            },
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["score"] == 1
    
    def test_submit_attempt_not_found(self, client, auth_headers):
        """Test submitting non-existent attempt."""
        response = client.post(
            "/api/v1/attempts/9999/submit",
            json={"answers": []},
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_submit_attempt_unauthorized(self, client, test_quiz, auth_headers):
        """Test submitting without authentication."""
        response = client.post(
            f"/api/v1/attempts/9999/submit",
            json={"answers": []}
        )
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestGetAttemptDetails:
    """Integration tests for GET /api/v1/attempts/{id}."""
    
    def test_get_attempt_details_success(self, client, test_quiz_with_questions, auth_headers):
        """Test successfully getting attempt details."""
        # Start and submit attempt
        start_response = client.post(
            f"/api/v1/quizzes/{test_quiz_with_questions.id}/start",
            headers=auth_headers
        )
        attempt_id = start_response.json()["id"]
        
        client.post(
            f"/api/v1/attempts/{attempt_id}/submit",
            json={
                "answers": [
                    {"question_id": 1, "option_id": 1},
                    {"question_id": 2, "option_id": 6},
                ]
            },
            headers=auth_headers
        )
        
        # Get details
        response = client.get(
            f"/api/v1/attempts/{attempt_id}",
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == attempt_id
        assert data["score"] == 2
        assert len(data["questions"]) == 2
    
    def test_get_attempt_details_not_found(self, client, auth_headers):
        """Test getting non-existent attempt."""
        response = client.get(
            "/api/v1/attempts/9999",
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_get_attempt_details_unauthorized(self, client, test_quiz, auth_headers):
        """Test getting attempt details without auth."""
        response = client.get("/api/v1/attempts/9999")
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestGetUserAttempts:
    """Integration tests for GET /api/v1/users/me/attempts."""
    
    def test_get_user_attempts_empty(self, client, auth_headers):
        """Test getting attempts when none exist."""
        response = client.get(
            "/api/v1/users/me/attempts",
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == []
    
    def test_get_user_attempts_with_data(self, client, test_quiz, auth_headers):
        """Test getting attempts with existing data."""
        # Start an attempt
        client.post(
            f"/api/v1/quizzes/{test_quiz.id}/start",
            headers=auth_headers
        )
        
        response = client.get(
            "/api/v1/users/me/attempts",
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) >= 1
    
    def test_get_user_attempts_pagination(self, client, test_quiz, auth_headers):
        """Test attempts pagination."""
        # Create multiple attempts
        for _ in range(5):
            client.post(
                f"/api/v1/quizzes/{test_quiz.id}/start",
                headers=auth_headers
            )
        
        # Get first 2
        response = client.get(
            "/api/v1/users/me/attempts?skip=0&limit=2",
            headers=auth_headers
        )
        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == 2
        
        # Get next 2
        response = client.get(
            "/api/v1/users/me/attempts?skip=2&limit=2",
            headers=auth_headers
        )
        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == 2
    
    def test_get_user_attempts_unauthorized(self, client):
        """Test getting attempts without authentication."""
        response = client.get("/api/v1/users/me/attempts")
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
