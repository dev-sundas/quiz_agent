from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
import bcrypt

from app.core.config import settings

# bcrypt has a 72-byte limit on passwords
BCRYPT_MAX_PASSWORD_LENGTH = 72
BCRYPT_ROUNDS = 12

def verify_password(plain_password: str, hashed_password: str) -> bool:
    # Truncate password to bcrypt limit for verification
    if len(plain_password) > BCRYPT_MAX_PASSWORD_LENGTH:
        plain_password = plain_password[:BCRYPT_MAX_PASSWORD_LENGTH]
    
    password_bytes = plain_password.encode('utf-8')
    hashed_bytes = hashed_password.encode('utf-8')
    
    try:
        # Try bcrypt check (new format)
        if hashed_password.startswith('$2'):
            return bcrypt.checkpw(password_bytes, hashed_bytes)
        # Fallback for any other format (shouldn't happen with our migration)
        return False
    except Exception:
        return False

def get_password_hash(password: str) -> str:
    # Truncate password to bcrypt limit before hashing
    if len(password) > BCRYPT_MAX_PASSWORD_LENGTH:
        password = password[:BCRYPT_MAX_PASSWORD_LENGTH]
    salt = bcrypt.gensalt(rounds=BCRYPT_ROUNDS)
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def decode_token(token: str):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None
