"""
Unit tests for security module (password hashing, JWT tokens).
"""
import pytest
from datetime import datetime, timedelta, timezone

from app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    BCRYPT_MAX_PASSWORD_LENGTH,
)
from app.core.config import settings


class TestPasswordHashing:
    """Tests for password hashing functionality."""
    
    def test_hash_password_returns_string(self):
        """Test that hashing returns a string."""
        password = "testpassword123"
        hashed = get_password_hash(password)
        assert isinstance(hashed, str)
        assert len(hashed) > 0
    
    def test_hash_password_different_hashes_for_same_password(self):
        """Test that bcrypt generates different salts each time."""
        password = "testpassword123"
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)
        # Bcrypt includes random salt, so hashes should be different
        assert hash1 != hash2
    
    def test_verify_password_correct_password(self):
        """Test verifying correct password."""
        password = "testpassword123"
        hashed = get_password_hash(password)
        assert verify_password(password, hashed) is True
    
    def test_verify_password_incorrect_password(self):
        """Test verifying incorrect password."""
        password = "testpassword123"
        wrong_password = "wrongpassword"
        hashed = get_password_hash(password)
        assert verify_password(wrong_password, hashed) is False
    
    def test_verify_password_empty_password(self):
        """Test verifying empty password."""
        password = ""
        hashed = get_password_hash(password)
        assert verify_password(password, hashed) is True
        assert verify_password("notempty", hashed) is False
    
    def test_password_truncation_long_password(self):
        """Test that long passwords are truncated to bcrypt limit."""
        # Create a password longer than 72 bytes
        long_password = "a" * 100
        assert len(long_password) > BCRYPT_MAX_PASSWORD_LENGTH
        
        hashed = get_password_hash(long_password)
        assert verify_password(long_password, hashed) is True
    
    def test_password_truncation_similar_long_passwords(self):
        """Test that similar long passwords with same prefix are treated identically."""
        # Two passwords that are identical in first 72 chars
        base = "a" * BCRYPT_MAX_PASSWORD_LENGTH
        password1 = base + "extra1"
        password2 = base + "extra2"
        
        hashed1 = get_password_hash(password1)
        # Both should verify because they're truncated to same length
        assert verify_password(password1, hashed1) is True
        assert verify_password(password2, hashed1) is True
    
    def test_password_unicode_characters(self):
        """Test password with unicode characters."""
        password = "пароль123"  # Russian word for "password"
        hashed = get_password_hash(password)
        assert verify_password(password, hashed) is True
        assert verify_password("different", hashed) is False
    
    def test_password_special_characters(self):
        """Test password with special characters."""
        password = "p@$$w0rd!#$%^&*()"
        hashed = get_password_hash(password)
        assert verify_password(password, hashed) is True
        assert verify_password("p@$$w0rd", hashed) is False


class TestAccessToken:
    """Tests for access token creation and decoding."""
    
    def test_create_access_token_returns_string(self):
        """Test that creating access token returns a string."""
        data = {"sub": "test@example.com", "user_id": 1}
        token = create_access_token(data)
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_create_access_token_contains_payload(self):
        """Test that token contains the original data."""
        data = {"sub": "test@example.com", "user_id": 1, "role": "user"}
        token = create_access_token(data)
        decoded = decode_token(token)
        assert decoded is not None
        assert decoded["sub"] == "test@example.com"
        assert decoded["user_id"] == 1
        assert decoded["role"] == "user"
    
    def test_create_access_token_with_expiry(self):
        """Test that token includes expiration time."""
        data = {"sub": "test@example.com"}
        expires_delta = timedelta(hours=2)
        token = create_access_token(data, expires_delta=expires_delta)
        decoded = decode_token(token)
        assert decoded is not None
        assert "exp" in decoded
        
        # Check expiration is approximately 2 hours from now
        exp_time = datetime.fromtimestamp(decoded["exp"], tz=timezone.utc)
        expected_exp = datetime.now(timezone.utc) + expires_delta
        time_diff = abs((exp_time - expected_exp).total_seconds())
        assert time_diff < 5  # Allow 5 seconds tolerance
    
    def test_create_access_token_default_expiry(self):
        """Test that token uses default expiry when not specified."""
        data = {"sub": "test@example.com"}
        token = create_access_token(data)
        decoded = decode_token(token)
        assert decoded is not None
        assert "exp" in decoded
    
    def test_decode_invalid_token(self):
        """Test decoding an invalid token."""
        invalid_token = "invalid.token.here"
        decoded = decode_token(invalid_token)
        assert decoded is None
    
    def test_decode_expired_token(self):
        """Test decoding an expired token."""
        data = {"sub": "test@example.com"}
        # Create token that expired 1 hour ago
        expires_delta = timedelta(hours=-1)
        token = create_access_token(data, expires_delta=expires_delta)
        decoded = decode_token(token)
        # Token is expired but decode_token doesn't check expiry
        # This is typically checked in the dependency
        assert decoded is not None
        assert decoded["sub"] == "test@example.com"
    
    def test_decode_tampered_token(self):
        """Test decoding a tampered token."""
        data = {"sub": "test@example.com", "user_id": 1}
        token = create_access_token(data)
        
        # Tamper with the token
        tampered_token = token[:-5] + "xxxxx"
        decoded = decode_token(tampered_token)
        assert decoded is None


class TestRefreshToken:
    """Tests for refresh token creation and decoding."""
    
    def test_create_refresh_token_returns_string(self):
        """Test that creating refresh token returns a string."""
        data = {"sub": "test@example.com", "user_id": 1}
        token = create_refresh_token(data)
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_create_refresh_token_contains_payload(self):
        """Test that refresh token contains the original data."""
        data = {"sub": "test@example.com", "user_id": 1}
        token = create_refresh_token(data)
        decoded = decode_token(token)
        assert decoded is not None
        assert decoded["sub"] == "test@example.com"
        assert decoded["user_id"] == 1
    
    def test_create_refresh_token_longer_expiry(self):
        """Test that refresh token has longer expiry than access token."""
        data = {"sub": "test@example.com"}
        
        access_token = create_access_token(data)
        refresh_token = create_refresh_token(data)
        
        access_decoded = decode_token(access_token)
        refresh_decoded = decode_token(refresh_token)
        
        # Refresh token should expire later
        assert refresh_decoded["exp"] > access_decoded["exp"]
