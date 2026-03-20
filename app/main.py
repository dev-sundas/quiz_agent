from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html
from app.core.config import settings
from app.core.database import engine, Base
from app.core.security_middleware import (
    SecurityHeadersMiddleware,
    HTTPSRedirectMiddleware,
    RateLimitMiddleware,
    RequestValidationMiddleware,
)
from app.models.user import User # Ensure User model is imported for Base.metadata.create_all
from app.models.refresh_token import RefreshToken # Import RefreshToken model
from app.models.quiz import Quiz # Import Quiz model
from app.models.question import Question # Import Question model
from app.models.option import Option # Import Option model
from app.models.attempt import Attempt # Import Attempt model
from app.models.attempt_answer import AttemptAnswer # Import AttemptAnswer model
from app.models.token_usage import TokenUsage # Import TokenUsage model
from app.models.analytics import AnalyticsEvent, QuizAnalytics, UsageDashboard # Import Analytics models
from app.models.role_change_request import RoleChangeRequest # Import RoleChangeRequest model
from app.api.v1.routers import auth, quizzes, questions, attempts, users, admin, lessons, analytics, role_change_requests # Import all routers including admin and role_change_requests
from app.core.dependencies import get_current_user # Import get_current_user
from app.schemas.user import UserInDB # Import UserInDB schema

# Function to create database tables
def create_db_tables():
    Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup event
    print("Creating database tables...")
    create_db_tables()
    yield
    # Shutdown event (if any)
    print("Shutting down...")

app = FastAPI(
    lifespan=lifespan,
    title="Quiz Agent API",
    description="""
## Quiz Agent API Documentation

Quiz Agent is a comprehensive quiz management and taking platform with AI-powered quiz generation.

### Features
- **User Authentication**: Secure JWT-based authentication with access and refresh tokens
- **Quiz Management**: Create, update, delete, and browse quizzes
- **AI Quiz Generation**: Generate quizzes automatically using AI based on topics
- **Quiz Taking**: Start attempts, submit answers, and view results
- **Score Tracking**: Automatic scoring with detailed result breakdowns
- **Role-Based Access**: Different permissions for users, creators, and admins

### Authentication
Most endpoints require authentication using JWT tokens. Include the token in the Authorization header:
```
Authorization: Bearer <your_access_token>
```

### User Roles
- **user**: Can take quizzes and view their own attempt history
- **creator**: Can create and manage their own quizzes
- **admin**: Full access to all features and content
    """,
    version="1.0.0",
    contact={
        "name": "Quiz Agent Support",
        "email": "support@quizagent.com",
    },
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT",
    },
    docs_url=None,  # Disable default docs
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    openapi_tags=[
        {
            "name": "Authentication",
            "description": "User authentication endpoints including registration, login, and token management.",
        },
        {
            "name": "Quizzes",
            "description": "Quiz management endpoints for creating, browsing, and managing quizzes.",
        },
        {
            "name": "Questions",
            "description": "Question management endpoints for adding and modifying quiz questions.",
        },
        {
            "name": "Attempts",
            "description": "Quiz attempt endpoints for starting quizzes, submitting answers, and viewing results.",
        },
        {
            "name": "Users",
            "description": "User management endpoints for viewing and updating user profiles.",
        },
    ],
)

# Configure CORS - Production ready with environment variable
ALLOWED_ORIGINS = settings.ALLOWED_ORIGINS.split(",") if settings.ALLOWED_ORIGINS else [
    "http://localhost:3000",
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=["Authorization", "Content-Type"],
    expose_headers=["X-RateLimit-Remaining-Minute", "X-RateLimit-Remaining-Hour"],
    max_age=600,  # Cache preflight results for 10 minutes
)

# Security Middleware (order matters - added from outside in)
app.add_middleware(SecurityHeadersMiddleware)  # Adds security headers to responses
app.add_middleware(RateLimitMiddleware, requests_per_minute=60, requests_per_hour=1000)  # Rate limiting
app.add_middleware(RequestValidationMiddleware)  # Validates request data
app.add_middleware(
    HTTPSRedirectMiddleware,
    https_only=settings.HTTPS_ONLY  # Redirect to HTTPS in production
)

# Include API routers
app.include_router(auth.router, prefix="/api/v1", tags=["Authentication"])
app.include_router(quizzes.router, prefix="/api/v1", tags=["Quizzes"])
app.include_router(questions.router, prefix="/api/v1", tags=["Questions"])
app.include_router(attempts.router, prefix="/api/v1", tags=["Attempts"])
app.include_router(users.router, prefix="/api/v1/users", tags=["Users"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["Admin"])
app.include_router(lessons.router, prefix="/api/v1", tags=["lessons"])
app.include_router(analytics.router, prefix="/api/v1", tags=["Analytics"])
app.include_router(role_change_requests.router, prefix="/api/v1", tags=["Role Change Requests"])

@app.get("/", summary="Root Endpoint", description="Health check endpoint to verify the API is running.")
async def root():
    return {"message": "Quiz Agent API is running!"}

@app.get("/health", summary="Health Check", description="Detailed health check for monitoring.")
async def health_check():
    return {
        "status": "healthy",
        "service": "quiz-agent-api",
        "version": "1.0.0"
    }

@app.get("/settings", summary="Get Settings", description="Get current application settings (for debugging).")
async def get_settings():
    # Don't expose sensitive settings in production
    if settings.ENVIRONMENT == "production":
        return {"environment": "production"}
    return {"database_url": settings.DATABASE_URL}

@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui_html():
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title="Quiz Agent API - Swagger UI",
        swagger_js_url="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.17/swagger-ui-bundle.js",
        swagger_css_url="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.17/swagger-ui.css",
    )
