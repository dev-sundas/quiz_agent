from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.schemas.attempt import AttemptCreate, AttemptInDB, AttemptSubmit, AttemptResultInDB, AttemptSummary
from app.services.quiz_taking_service import QuizTakingService
from app.models.user import User

router = APIRouter()

@router.post(
    "/quizzes/{quiz_id}/start",
    response_model=AttemptInDB,
    status_code=status.HTTP_201_CREATED,
    summary="Start Quiz Attempt",
    description="""
Start a new attempt for a quiz.

**Requirements:**
- User must be authenticated

**Path Parameters:**
- `quiz_id`: The ID of the quiz to start

**Response:**
Returns the new attempt object with:
- `id`: Attempt ID (use this for submitting answers)
- `quiz_id`: Quiz ID
- `user_id`: Your user ID
- `attempt_number`: Which attempt this is for you
- `start_time`: When the attempt started
- `end_time`: null (not yet submitted)

**Errors:**
- `404`: Quiz not found
- `409`: You already have an active attempt for this quiz

**Note:**
You can only have one active (unsubmitted) attempt per quiz at a time.
    """,
    responses={
        201: {"description": "Attempt started successfully"},
        404: {"description": "Quiz not found"},
        409: {"description": "Active attempt already exists"},
    },
)
async def start_quiz_attempt(
    quiz_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Start a new quiz attempt."""
    quiz_taking_service = QuizTakingService(db)
    return quiz_taking_service.start_new_quiz_attempt(quiz_id, current_user)

@router.post(
    "/attempts/{attempt_id}/submit",
    response_model=AttemptInDB,
    summary="Submit Quiz Attempt",
    description="""
Submit answers for a quiz attempt and receive your score.

**Requirements:**
- User must be authenticated
- User must own this attempt
- Attempt must not already be submitted

**Path Parameters:**
- `attempt_id`: The ID of the attempt to submit

**Request Body:**
- `answers`: Array of answer objects
  - `question_id`: ID of the question
  - `option_id`: ID of the selected option

**Example:**
```json
{
  "answers": [
    {"question_id": 1, "option_id": 3},
    {"question_id": 2, "option_id": 7}
  ]
}
```

**Response:**
Returns the submitted attempt with:
- `score`: Your score (number of correct answers)
- `end_time`: When you submitted
- `submitted_at`: Submission timestamp

**Errors:**
- `403`: Not authorized to submit this attempt
- `404`: Attempt not found
- `400`: Attempt already submitted
    """,
    responses={
        200: {"description": "Attempt submitted successfully"},
        403: {"description": "Not authorized"},
        404: {"description": "Attempt not found"},
        400: {"description": "Attempt already submitted"},
    },
)
async def submit_quiz_attempt(
    attempt_id: int,
    attempt_submit: AttemptSubmit,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit a quiz attempt with answers."""
    quiz_taking_service = QuizTakingService(db)
    return quiz_taking_service.submit_quiz_attempt(attempt_id, attempt_submit, current_user)

@router.get(
    "/attempts/{attempt_id}",
    response_model=AttemptResultInDB,
    summary="Get Attempt Results",
    description="""
Get detailed results for a quiz attempt including score and question-by-question breakdown.

**Requirements:**
- User must be authenticated
- User must own this attempt

**Path Parameters:**
- `attempt_id`: The ID of the attempt

**Response:**
Returns detailed attempt results including:
- `id`: Attempt ID
- `quiz_id`: Quiz ID
- `quiz_title`: Title of the quiz
- `score`: Your score
- `attempt_number`: Which attempt this was
- `start_time`: When started
- `end_time`: When submitted
- `questions`: Array of questions with:
  - `id`: Question ID
  - `text`: Question text
  - `options`: All options with `is_selected` and `is_correct` flags
  - `is_correct`: Whether you answered correctly

**Errors:**
- `403`: Not authorized to view this attempt
- `404`: Attempt not found
    """,
    responses={
        200: {"description": "Attempt details returned successfully"},
        403: {"description": "Not authorized"},
        404: {"description": "Attempt not found"},
    },
)
async def get_attempt_details(
    attempt_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get detailed results for a quiz attempt."""
    quiz_taking_service = QuizTakingService(db)
    return quiz_taking_service.get_attempt_details(attempt_id, current_user)

@router.get(
    "/users/me/attempts",
    response_model=List[AttemptSummary],
    summary="Get My Attempt History",
    description="""
Get a history of all your quiz attempts.

**Requirements:**
- User must be authenticated

**Query Parameters:**
- `skip`: Number of attempts to skip (default: 0)
- `limit`: Maximum attempts to return (default: 100)

**Response:**
Returns a list of attempt summaries with:
- `id`: Attempt ID
- `quiz_title`: Title of the quiz
- `score`: Your score
- `submitted_at`: When submitted

**Note:**
Attempts are ordered by submission date (most recent first).
    """,
    responses={
        200: {"description": "Attempt history returned successfully"},
    },
)
async def get_user_attempts(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's attempt history."""
    quiz_taking_service = QuizTakingService(db)
    return quiz_taking_service.get_user_attempts(current_user.id, skip=skip, limit=limit)