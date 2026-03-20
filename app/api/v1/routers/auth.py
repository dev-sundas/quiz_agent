from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.user import UserCreate, UserInDB
from app.schemas.token import Token
from app.services import auth_service # Import the auth_service

router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

@router.post(
    "/auth/register",
    response_model=UserInDB,
    status_code=status.HTTP_201_CREATED,
    summary="Register New User",
    description="""
Register a new user account with email, username, and password.

**Request Body:**
- `email`: Valid email address (must be unique)
- `username`: Username (3-50 characters, must be unique)
- `password`: Password (minimum 6 characters)
- `role`: User role - "user", "creator", or "admin" (default: "user")

**Response:**
Returns the created user object with ID and creation timestamp.

**Errors:**
- `400`: Email already registered or username already taken
- `422`: Validation error (invalid email format, short password, etc.)
    """,
    responses={
        201: {"description": "User successfully registered"},
        400: {"description": "Email or username already exists"},
        422: {"description": "Validation error"},
    },
)
async def register_user(user_create: UserCreate, db: Session = Depends(get_db)):
    """Register a new user account."""
    db_user = auth_service.register_new_user(db, user_create)
    return db_user

@router.post(
    "/auth/login",
    response_model=Token,
    summary="Login",
    description="""
Authenticate user and receive access and refresh tokens.

**Request Body:**
- `username`: User's email address
- `password`: User's password

**Response:**
- `access_token`: JWT token for authenticated requests (expires in 30 minutes)
- `refresh_token`: Token for obtaining new access tokens (expires in 7 days)
- `token_type`: Always "bearer"

**Usage:**
Include the access_token in the Authorization header for protected endpoints:
```
Authorization: Bearer <access_token>
```

**Errors:**
- `401`: Invalid email or password
- `422`: Missing credentials
    """,
    responses={
        200: {"description": "Successfully authenticated"},
        401: {"description": "Invalid credentials"},
        422: {"description": "Missing credentials"},
    },
)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Authenticate user and return JWT tokens."""
    user = auth_service.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    tokens = auth_service.create_user_tokens(db, user)
    return tokens

@router.post(
    "/auth/refresh",
    response_model=Token,
    summary="Refresh Access Token",
    description="""
Get a new access token using a valid refresh token.

**Authentication:**
Requires a valid refresh token in the Authorization header.

**Response:**
- `access_token`: New JWT access token
- `token_type`: "bearer"

**Errors:**
- `401`: Invalid or expired refresh token
    """,
    responses={
        200: {"description": "Token refreshed successfully"},
        401: {"description": "Invalid or expired refresh token"},
    },
)
async def refresh_access_token(refresh_token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """Refresh access token using refresh token."""
    new_tokens = auth_service.refresh_access_token_service(db, refresh_token)
    return new_tokens

@router.post(
    "/auth/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Logout",
    description="""
Invalidate the current refresh token (logout).

**Authentication:**
Requires a valid refresh token in the Authorization header.

**Response:**
- `204`: Successfully logged out (no content)

**Note:**
After logout, the refresh token will be invalidated and cannot be used to obtain new access tokens.
The client should also clear any stored tokens locally.
    """,
    responses={
        204: {"description": "Successfully logged out"},
        401: {"description": "Invalid token"},
    },
)
async def logout(refresh_token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """Logout and invalidate refresh token."""
    auth_service.revoke_refresh_token(db, refresh_token)
    return {"message": "Logged out successfully"}
