from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.core.security import get_password_hash, verify_password, create_access_token, create_refresh_token, decode_token
from app.repositories import user_repository
from app.models.refresh_token import RefreshToken
from app.schemas.user import UserCreate
from app.schemas.token import Token
from app.core.config import settings

def register_new_user(db: Session, user_create: UserCreate):
    db_user = user_repository.get_user_by_email(db, email=user_create.email)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    db_user = user_repository.get_user_by_username(db, username=user_create.username)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken"
        )

    hashed_password = get_password_hash(user_create.password)
    return user_repository.create_user(db=db, email=user_create.email, username=user_create.username, hashed_password=hashed_password, role=user_create.role)

def authenticate_user(db: Session, email: str, password: str):
    user = user_repository.get_user_by_email(db, email=email)
    if not user or not verify_password(password, user.hashed_password):
        return False
    return user

def create_user_tokens(db: Session, user: user_repository.User):
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email, "user_id": user.id, "role": user.role}, expires_delta=access_token_expires
    )

    refresh_token_expires = timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
    refresh_token_str = create_refresh_token(
        data={"sub": user.email, "user_id": user.id}, expires_delta=refresh_token_expires
    )

    db_refresh_token = RefreshToken(
        user_id=user.id,
        refresh_token=refresh_token_str,
        expires_at=datetime.now(timezone.utc) + refresh_token_expires
    )
    db.add(db_refresh_token)
    db.commit()
    db.refresh(db_refresh_token)

    return {"access_token": access_token, "token_type": "bearer"}

def refresh_access_token_service(db: Session, refresh_token: str):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = decode_token(refresh_token)
    if payload is None:
        raise credentials_exception
    
    user_id: int = payload.get("user_id")
    if user_id is None:
        raise credentials_exception
    
    db_refresh_token = db.query(RefreshToken).filter(
        RefreshToken.user_id == user_id,
        RefreshToken.refresh_token == refresh_token,
        RefreshToken.expires_at > datetime.now(timezone.utc),
        RefreshToken.is_revoked == False
    ).first()

    if not db_refresh_token:
        raise credentials_exception
    
    user = user_repository.get_user_by_id(db, user_id=user_id)
    if user is None:
        raise credentials_exception
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    new_access_token = create_access_token(
        data={"sub": user.email, "user_id": user.id, "role": user.role}, expires_delta=access_token_expires
    )

    return {"access_token": new_access_token, "token_type": "bearer"}

def revoke_refresh_token(db: Session, refresh_token: str):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = decode_token(refresh_token)
    if payload is None:
        raise credentials_exception
    
    user_id: int = payload.get("user_id")
    if user_id is None:
        raise credentials_exception
    
    db_refresh_token = db.query(RefreshToken).filter(
        RefreshToken.user_id == user_id,
        RefreshToken.refresh_token == refresh_token,
        RefreshToken.is_revoked == False
    ).first()

    if db_refresh_token:
        db_refresh_token.is_revoked = True
        db.add(db_refresh_token)
        db.commit()
    
    return True
