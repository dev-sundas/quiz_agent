"""
Unit tests for auth service.
"""
import pytest
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.services.auth_service import (
    register_new_user,
    authenticate_user,
    create_user_tokens,
    refresh_access_token_service,
    revoke_refresh_token,
)
from app.schemas.user import UserCreate
from app.models.user import User
from app.models.refresh_token import RefreshToken
from app.core.security import get_password_hash, verify_password


class TestRegisterNewUser:
    """Tests for user registration."""
    
    def test_register_new_user_success(self, db_session):
        """Test successful user registration."""
        user_create = UserCreate(
            email="newuser@example.com",
            username="newuser",
            password="password123",
            role="user"
        )
        
        user = register_new_user(db_session, user_create)
        
        assert user is not None
        assert user.email == "newuser@example.com"
        assert user.username == "newuser"
        assert user.role == "user"
        assert verify_password("password123", user.hashed_password)
    
    def test_register_new_user_email_already_exists(self, db_session, test_user):
        """Test registration fails when email already exists."""
        user_create = UserCreate(
            email=test_user.email,  # Same email as existing user
            username="differentuser",
            password="password123",
            role="user"
        )
        
        with pytest.raises(HTTPException) as exc_info:
            register_new_user(db_session, user_create)
        
        assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
        assert "Email already registered" in str(exc_info.value.detail)
    
    def test_register_new_user_username_already_exists(self, db_session, test_user):
        """Test registration fails when username already exists."""
        user_create = UserCreate(
            email="different@example.com",
            username=test_user.username,  # Same username as existing user
            password="password123",
            role="user"
        )
        
        with pytest.raises(HTTPException) as exc_info:
            register_new_user(db_session, user_create)
        
        assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
        assert "Username already taken" in str(exc_info.value.detail)
    
    def test_register_new_user_password_is_hashed(self, db_session):
        """Test that password is hashed before storing."""
        user_create = UserCreate(
            email="test@example.com",
            username="testuser",
            password="plaintext_password",
            role="user"
        )
        
        user = register_new_user(db_session, user_create)
        
        # Password should be hashed, not stored in plaintext
        assert user.hashed_password != "plaintext_password"
        assert len(user.hashed_password) > 50  # bcrypt hashes are long
        assert verify_password("plaintext_password", user.hashed_password)


class TestAuthenticateUser:
    """Tests for user authentication."""
    
    def test_authenticate_user_success(self, db_session, test_user):
        """Test successful authentication with correct credentials."""
        user = authenticate_user(db_session, test_user.email, "testpassword123")
        
        assert user is not None
        assert user.id == test_user.id
        assert user.email == test_user.email
    
    def test_authenticate_user_wrong_password(self, db_session, test_user):
        """Test authentication fails with wrong password."""
        user = authenticate_user(db_session, test_user.email, "wrongpassword")
        
        assert user is False
    
    def test_authenticate_user_nonexistent_email(self, db_session):
        """Test authentication fails with non-existent email."""
        user = authenticate_user(db_session, "nonexistent@example.com", "anypassword")
        
        assert user is False
    
    def test_authenticate_user_empty_credentials(self, db_session):
        """Test authentication with empty credentials."""
        user = authenticate_user(db_session, "", "")
        
        assert user is False


class TestCreateUserTokens:
    """Tests for token creation."""
    
    def test_create_user_tokens_returns_tokens(self, db_session, test_user):
        """Test that token creation returns access and refresh tokens."""
        tokens = create_user_tokens(db_session, test_user)
        
        assert "access_token" in tokens
        assert "token_type" in tokens
        assert tokens["token_type"] == "bearer"
        assert len(tokens["access_token"]) > 0
    
    def test_create_user_tokens_stores_refresh_token(self, db_session, test_user):
        """Test that refresh token is stored in database."""
        tokens = create_user_tokens(db_session, test_user)
        
        # Check that refresh token was stored
        db_token = db_session.query(RefreshToken).filter(
            RefreshToken.user_id == test_user.id
        ).first()
        
        assert db_token is not None
        assert db_token.refresh_token is not None
        assert db_token.is_revoked is False


class TestRefreshTokenService:
    """Tests for refresh token functionality."""
    
    def test_refresh_access_token_success(self, db_session, test_user):
        """Test successful token refresh."""
        # First create tokens
        tokens = create_user_tokens(db_session, test_user)
        refresh_token = tokens.get("refresh_token")
        
        # Refresh the access token
        new_tokens = refresh_access_token_service(db_session, refresh_token)
        
        assert "access_token" in new_tokens
        assert new_tokens["access_token"] != tokens["access_token"]
        assert new_tokens["token_type"] == "bearer"
    
    def test_refresh_access_token_invalid_token(self, db_session):
        """Test token refresh with invalid token."""
        with pytest.raises(HTTPException) as exc_info:
            refresh_access_token_service(db_session, "invalid_token")
        
        assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_refresh_access_token_revoked_token(self, db_session, test_user):
        """Test token refresh with revoked token."""
        # Create and revoke token
        tokens = create_user_tokens(db_session, test_user)
        refresh_token = tokens.get("refresh_token")
        
        # Revoke the token
        revoke_refresh_token(db_session, refresh_token)
        
        # Try to refresh
        with pytest.raises(HTTPException) as exc_info:
            refresh_access_token_service(db_session, refresh_token)
        
        assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_refresh_access_token_expired_token(self, db_session, test_user):
        """Test token refresh with expired token."""
        from datetime import datetime, timezone, timedelta
        
        # Create an expired refresh token manually
        expired_token = RefreshToken(
            user_id=test_user.id,
            refresh_token="expired_refresh_token",
            expires_at=datetime.now(timezone.utc) - timedelta(days=1),  # Expired
            is_revoked=False
        )
        db_session.add(expired_token)
        db_session.commit()
        
        with pytest.raises(HTTPException) as exc_info:
            refresh_access_token_service(db_session, "expired_refresh_token")
        
        assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED


class TestRevokeRefreshToken:
    """Tests for token revocation."""
    
    def test_revoke_refresh_token_success(self, db_session, test_user):
        """Test successful token revocation."""
        # Create tokens
        tokens = create_user_tokens(db_session, test_user)
        refresh_token = tokens.get("refresh_token")
        
        # Revoke
        result = revoke_refresh_token(db_session, refresh_token)
        
        assert result is True
        
        # Verify token is revoked
        db_token = db_session.query(RefreshToken).filter(
            RefreshToken.refresh_token == refresh_token
        ).first()
        assert db_token.is_revoked is True
    
    def test_revoke_refresh_token_invalid_token(self, db_session):
        """Test revoking invalid token."""
        result = revoke_refresh_token(db_session, "invalid_token")
        
        assert result is True  # Should not raise error
    
    def test_revoke_refresh_token_already_revoked(self, db_session, test_user):
        """Test revoking already revoked token."""
        # Create and revoke token
        tokens = create_user_tokens(db_session, test_user)
        refresh_token = tokens.get("refresh_token")
        revoke_refresh_token(db_session, refresh_token)
        
        # Try to revoke again
        result = revoke_refresh_token(db_session, refresh_token)
        
        assert result is True
