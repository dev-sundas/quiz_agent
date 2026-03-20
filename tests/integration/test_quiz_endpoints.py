"""
Integration tests for quiz endpoints.
"""
import pytest
from fastapi import status


class TestCreateQuiz:
    """Integration tests for POST /api/v1/quizzes."""
    
    def test_create_quiz_success(self, client, creator_auth_headers):
        """Test successful quiz creation by creator."""
        response = client.post(
            "/api/v1/quizzes",
            json={
                "title": "New Quiz",
                "description": "A new test quiz"
            },
            headers=creator_auth_headers
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["title"] == "New Quiz"
        assert data["description"] == "A new test quiz"
        assert "id" in data
        assert "creator_id" in data
    
    def test_create_quiz_unauthorized(self, client, auth_headers):
        """Test quiz creation by non-creator user."""
        response = client.post(
            "/api/v1/quizzes",
            json={
                "title": "New Quiz",
                "description": "A new test quiz"
            },
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_create_quiz_no_auth(self, client):
        """Test quiz creation without authentication."""
        response = client.post(
            "/api/v1/quizzes",
            json={
                "title": "New Quiz",
                "description": "A new test quiz"
            }
        )
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_create_quiz_missing_title(self, client, creator_auth_headers):
        """Test quiz creation with missing title."""
        response = client.post(
            "/api/v1/quizzes",
            json={
                "description": "A new test quiz"
            },
            headers=creator_auth_headers
        )
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


class TestGetQuizzes:
    """Integration tests for GET /api/v1/quizzes."""
    
    def test_get_quizzes_empty(self, client):
        """Test getting quizzes when none exist."""
        response = client.get("/api/v1/quizzes")
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == []
    
    def test_get_quizzes_with_data(self, client, test_quiz):
        """Test getting quizzes with existing data."""
        response = client.get("/api/v1/quizzes")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 1
        assert data[0]["title"] == test_quiz.title
    
    def test_get_quizzes_pagination(self, client, test_creator_user, creator_auth_headers):
        """Test quiz pagination."""
        # Create multiple quizzes
        for i in range(5):
            client.post(
                "/api/v1/quizzes",
                json={"title": f"Quiz {i}", "description": f"Desc {i}"},
                headers=creator_auth_headers
            )
        
        # Get first 2
        response = client.get("/api/v1/quizzes?skip=0&limit=2")
        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == 2
        
        # Get next 2
        response = client.get("/api/v1/quizzes?skip=2&limit=2")
        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == 2
    
    def test_get_quizzes_large_limit(self, client):
        """Test getting quizzes with large limit."""
        response = client.get("/api/v1/quizzes?limit=1000")
        
        assert response.status_code == status.HTTP_200_OK


class TestGetQuizById:
    """Integration tests for GET /api/v1/quizzes/{id}."""
    
    def test_get_quiz_success(self, client, test_quiz):
        """Test successful quiz retrieval."""
        response = client.get(f"/api/v1/quizzes/{test_quiz.id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == test_quiz.id
        assert data["title"] == test_quiz.title
    
    def test_get_quiz_not_found(self, client):
        """Test getting non-existent quiz."""
        response = client.get("/api/v1/quizzes/9999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestUpdateQuiz:
    """Integration tests for PUT /api/v1/quizzes/{id}."""
    
    def test_update_quiz_success(self, client, test_quiz, creator_auth_headers):
        """Test successful quiz update by creator."""
        response = client.put(
            f"/api/v1/quizzes/{test_quiz.id}",
            json={
                "title": "Updated Title",
                "description": "Updated description"
            },
            headers=creator_auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["title"] == "Updated Title"
        assert data["description"] == "Updated description"
    
    def test_update_quiz_not_authorized(self, client, test_quiz, auth_headers):
        """Test quiz update by non-creator."""
        response = client.put(
            f"/api/v1/quizzes/{test_quiz.id}",
            json={"title": "Updated", "description": "Updated"},
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_update_quiz_not_found(self, client, creator_auth_headers):
        """Test updating non-existent quiz."""
        response = client.put(
            "/api/v1/quizzes/9999",
            json={"title": "Updated", "description": "Updated"},
            headers=creator_auth_headers
        )
        
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestDeleteQuiz:
    """Integration tests for DELETE /api/v1/quizzes/{id}."""
    
    def test_delete_quiz_success(self, client, test_quiz, creator_auth_headers):
        """Test successful quiz deletion by creator."""
        response = client.delete(
            f"/api/v1/quizzes/{test_quiz.id}",
            headers=creator_auth_headers
        )
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        
        # Verify deletion
        get_response = client.get(f"/api/v1/quizzes/{test_quiz.id}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_delete_quiz_not_authorized(self, client, test_quiz, auth_headers):
        """Test quiz deletion by non-creator."""
        response = client.delete(
            f"/api/v1/quizzes/{test_quiz.id}",
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_delete_quiz_not_found(self, client, creator_auth_headers):
        """Test deleting non-existent quiz."""
        response = client.delete(
            "/api/v1/quizzes/9999",
            headers=creator_auth_headers
        )
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
