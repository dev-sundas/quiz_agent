from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.dependencies import get_current_creator_user, get_current_user
from app.schemas.quiz import QuizCreate, QuizInDB, QuizUpdate, QuizGenerate
from app.services import quiz_service
from app.services.agent_service import AgentService
from app.models.user import User

router = APIRouter()

@router.post(
    "/quizzes/generate-from-lesson",
    response_model=None,
    status_code=status.HTTP_201_CREATED,
    summary="Generate Quiz from Lesson (RAG)",
    description="""
Generate a new quiz using AI based on uploaded lesson content (RAG).

**Requirements:**
- User must have "creator" or "admin" role

**Request Body:**
- `lesson_id`: The ID of the lesson to generate questions from
- `num_questions`: Number of questions to generate (recommended: 5-20)
- `difficulty`: Difficulty level - "easy", "medium", or "hard" (default: "medium")

**Response:**
Returns the newly created quiz with AI-generated questions and options.

**Errors:**
- `403`: User doesn't have creator permissions
- `500`: AI generation failed
    """,
    responses={
        201: {"description": "Quiz successfully generated from lesson"},
        403: {"description": "Not authorized to create quizzes"},
        500: {"description": "AI generation failed"},
    },
)
async def generate_quiz_from_lesson(
    request: dict,
    current_user: User = Depends(get_current_creator_user),
    db: Session = Depends(get_db)
):
    """Generate a new quiz using AI based on lesson content (RAG)."""
    from app.services.vector_store_service import get_vector_store

    lesson_id = request.get("lesson_id")
    num_questions = request.get("num_questions", 5)
    difficulty = request.get("difficulty", "medium")

    if not lesson_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="lesson_id is required")

    agent_service = AgentService()
    
    try:
        # Try to get vector store and search for lesson content
        vector_store = get_vector_store()
        
        # Search for relevant content from the lesson
        search_results = vector_store.search_lessons(
            query=f"Generate quiz questions about this lesson content",
            lesson_id=lesson_id,
            limit=20,
            score_threshold=0.3
        )

        if not search_results:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No content found for this lesson. Please make sure the lesson has been uploaded and processed."
            )

        # Combine lesson content for context
        lesson_content = "\n\n".join([result["text"] for result in search_results])
        lesson_title = search_results[0].get("metadata", {}).get("title", "Lesson")

    except Exception as vector_error:
        # If Qdrant/vector store fails, use fallback message
        error_msg = str(vector_error)
        print(f"Vector store error: {error_msg}")
        
        # Check if it's a connection error
        if "name resolution" in error_msg or "connection" in error_msg.lower() or "Qdrant" in error_msg:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Vector database (Qdrant) is not available. Please ensure Qdrant is running and accessible. You can still generate quizzes by topic instead of from lessons."
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to retrieve lesson content: {error_msg}"
            )

    try:
        # Generate quiz with questions using AI based on lesson content (async)
        quiz_create = await agent_service.generate_quiz_from_lesson(
            lesson_title=lesson_title,
            lesson_content=lesson_content,
            num_questions=num_questions,
            difficulty=difficulty,
            user_id=current_user.id,
            db=db
        )

        # Create the quiz in database (this saves the quiz AND questions)
        db_quiz = quiz_service.create_new_quiz(db, quiz_create, current_user)

        # Reload the quiz with questions from database
        quiz_with_questions = quiz_service.get_quiz_by_id(db, db_quiz.id)

        return quiz_with_questions

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"Error generating quiz from lesson: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@router.post(
    "/quizzes/generate",
    # Don't use response_model validation since we're returning a custom dict with questions
    response_model=None,
    status_code=status.HTTP_201_CREATED,
    summary="Generate Quiz with AI",
    description="""
Generate a new quiz automatically using AI based on a topic.

**Requirements:**
- User must have "creator" or "admin" role

**Request Body:**
- `topic`: The subject or topic for the quiz (e.g., "Python Programming", "World History")
- `num_questions`: Number of questions to generate (recommended: 5-20)
- `difficulty`: Difficulty level - "easy", "medium", or "hard" (default: "medium")

**Response:**
Returns the newly created quiz with AI-generated questions and options.

**Errors:**
- `403`: User doesn't have creator permissions
- `500`: AI generation failed
    """,
    responses={
        201: {"description": "Quiz successfully generated"},
        403: {"description": "Not authorized to create quizzes"},
        500: {"description": "AI generation failed"},
    },
)
async def generate_quiz(
    quiz_generate: QuizGenerate,
    current_user: User = Depends(get_current_creator_user),
    db: Session = Depends(get_db)
):
    """Generate a new quiz using AI based on topic."""
    agent_service = AgentService()
    try:
        # Generate quiz with questions using AI (async)
        quiz_create = await agent_service.generate_quiz(
            topic=quiz_generate.topic,
            num_questions=quiz_generate.num_questions,
            difficulty=quiz_generate.difficulty if hasattr(quiz_generate, 'difficulty') else "medium",
            user_id=current_user.id,
            db=db
        )

        # Create the quiz in database (this saves the quiz AND questions)
        db_quiz = quiz_service.create_new_quiz(db, quiz_create, current_user)

        # Reload the quiz with questions from database
        quiz_with_questions = quiz_service.get_quiz_by_id(db, db_quiz.id)

        return quiz_with_questions

    except Exception as e:
        import traceback
        print(f"Error generating quiz: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@router.post(
    "/quizzes",
    response_model=QuizInDB,
    status_code=status.HTTP_201_CREATED,
    summary="Create Quiz",
    description="""
Create a new quiz manually.

**Requirements:**
- User must have "creator" or "admin" role

**Request Body:**
- `title`: Quiz title (required)
- `description`: Quiz description (optional)
- `max_attempts`: Maximum attempts allowed per user (optional, null = unlimited)
- `shuffle_questions`: Whether to shuffle questions on each attempt (default: false)

**Response:**
Returns the newly created quiz object.

**Errors:**
- `403`: User doesn't have creator permissions
- `422`: Validation error (missing title, etc.)
    """,
    responses={
        201: {"description": "Quiz successfully created"},
        403: {"description": "Not authorized to create quizzes"},
        422: {"description": "Validation error"},
    },
)
async def create_quiz(
    quiz_create: QuizCreate,
    current_user: User = Depends(get_current_creator_user),
    db: Session = Depends(get_db)
):
    """Create a new quiz."""
    return quiz_service.create_new_quiz(db, quiz_create, current_user)

@router.get(
    "/quizzes",
    response_model=List[QuizInDB],
    summary="List All Quizzes",
    description="""
Get a paginated list of all available quizzes.

**Query Parameters:**
- `skip`: Number of quizzes to skip (default: 0)
- `limit`: Maximum number of quizzes to return (default: 100, max: 1000)
- `active_only`: Only return active quizzes (default: true)

**Response:**
Returns a list of quizzes with their basic information.

**Note:**
This endpoint is public - no authentication required.
    """,
    responses={
        200: {"description": "List of quizzes returned successfully"},
    },
)
async def read_quizzes(
    skip: int = 0,
    limit: int = 100,
    active_only: bool = True,
    db: Session = Depends(get_db)
):
    """Get all quizzes with pagination."""
    quizzes = quiz_service.get_all_quizzes(db, skip=skip, limit=limit, active_only=active_only)
    return quizzes

@router.get(
    "/quizzes/{quiz_id}",
    response_model=QuizInDB,
    summary="Get Quiz by ID",
    description="""
Get detailed information about a specific quiz including all questions and options.

**Path Parameters:**
- `quiz_id`: The ID of the quiz to retrieve

**Response:**
Returns the full quiz object with all questions and their options.

**Errors:**
- `404`: Quiz not found
    """,
    responses={
        200: {"description": "Quiz details returned successfully"},
        404: {"description": "Quiz not found"},
    },
)
async def read_quiz(quiz_id: int, db: Session = Depends(get_db)):
    """Get a specific quiz by ID."""
    quiz = quiz_service.get_quiz_by_id(db, quiz_id)
    return quiz

@router.get(
    "/quizzes/{quiz_id}/analytics",
    summary="Get Quiz Analytics",
    description="""
Get analytics data for a specific quiz (creator/admin only).

**Path Parameters:**
- `quiz_id`: The ID of the quiz

**Response:**
Returns analytics including:
- Total attempts
- Unique users
- Average/max/min scores
- Score distribution
- Recent attempts

**Errors:**
- `403`: Not authorized to view analytics
- `404`: Quiz not found
    """,
    responses={
        200: {"description": "Analytics returned successfully"},
        403: {"description": "Not authorized"},
        404: {"description": "Quiz not found"},
    },
)
async def get_quiz_analytics(
    quiz_id: int,
    current_user: User = Depends(get_current_creator_user),
    db: Session = Depends(get_db)
):
    """Get analytics for a specific quiz."""
    return quiz_service.get_quiz_analytics(db, quiz_id, current_user)

@router.put(
    "/quizzes/{quiz_id}",
    response_model=QuizInDB,
    summary="Update Quiz",
    description="""
Update an existing quiz's title and/or description.

**Requirements:**
- User must be the quiz creator OR have "admin" role

**Path Parameters:**
- `quiz_id`: The ID of the quiz to update

**Request Body:**
- `title`: New quiz title (optional)
- `description`: New quiz description (optional)
- `max_attempts`: Update maximum attempts (optional)
- `shuffle_questions`: Update shuffle setting (optional)

**Response:**
Returns the updated quiz object.

**Errors:**
- `403`: Not authorized to update this quiz
- `404`: Quiz not found
    """,
    responses={
        200: {"description": "Quiz successfully updated"},
        403: {"description": "Not authorized to update this quiz"},
        404: {"description": "Quiz not found"},
    },
)
async def update_quiz(
    quiz_id: int,
    quiz_update: QuizUpdate,
    current_user: User = Depends(get_current_creator_user),
    db: Session = Depends(get_db)
):
    """Update an existing quiz."""
    quiz = quiz_service.update_existing_quiz(db, quiz_id, quiz_update, current_user)
    return quiz

@router.delete(
    "/quizzes/{quiz_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete Quiz",
    description="""
Delete an existing quiz permanently.

**Requirements:**
- User must be the quiz creator OR have "admin" role

**Path Parameters:**
- `quiz_id`: The ID of the quiz to delete

**Response:**
- `204`: Quiz successfully deleted (no content)

**Errors:**
- `403`: Not authorized to delete this quiz
- `404`: Quiz not found

**Warning:**
This action is irreversible. All questions, options, and attempts associated with the quiz will also be deleted.
    """,
    responses={
        204: {"description": "Quiz successfully deleted"},
        403: {"description": "Not authorized to delete this quiz"},
        404: {"description": "Quiz not found"},
    },
)
async def delete_quiz(
    quiz_id: int,
    current_user: User = Depends(get_current_creator_user),
    db: Session = Depends(get_db)
):
    """Delete a quiz."""
    quiz_service.delete_existing_quiz(db, quiz_id, current_user)
    return {"message": "Quiz deleted successfully"}
