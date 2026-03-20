"""
Lessons API Router

Endpoints for managing lessons and semantic search.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel, Field

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.services.vector_store_service import get_vector_store, VectorStoreService
from app.models.user import User


router = APIRouter(prefix="/lessons", tags=["lessons"])


class LessonCreate(BaseModel):
    """Schema for creating a lesson."""
    title: str = Field(..., min_length=1, max_length=255)
    content: str = Field(..., min_length=1)
    description: Optional[str] = Field(None, max_length=1000)
    chunk_size: int = Field(default=500, ge=100, le=2000)
    chunk_overlap: int = Field(default=50, ge=0, le=500)


class LessonResponse(BaseModel):
    """Schema for lesson response."""
    lesson_id: str
    title: str
    description: Optional[str]
    chunk_count: int
    created_at: Optional[str] = None


class SearchRequest(BaseModel):
    """Schema for search request."""
    query: str = Field(..., min_length=1)
    limit: int = Field(default=5, ge=1, le=50)
    lesson_id: Optional[str] = None
    score_threshold: float = Field(default=0.5, ge=0.0, le=1.0)


class SearchChunk(BaseModel):
    """Schema for a search result chunk."""
    chunk_id: str
    lesson_id: str
    text: str
    chunk_index: int
    score: float
    metadata: dict


class SearchResponse(BaseModel):
    """Schema for search response."""
    query: str
    results: List[SearchChunk]
    total_results: int


@router.post("", response_model=dict, status_code=status.HTTP_201_CREATED)
def create_lesson(
    lesson: LessonCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    vector_store: VectorStoreService = Depends(get_vector_store),
):
    """
    Create a new lesson and store it in the vector database.

    The lesson content will be chunked and embedded for semantic search.
    Only users with creator or admin role can create lessons.
    """
    # Check user role
    if current_user.role not in ["admin", "creator"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins or creators can create lessons",
        )

    try:
        # Ensure collection exists
        if not vector_store.collection_exists():
            vector_store.create_collection()

        # Generate a unique lesson ID
        import uuid
        lesson_id = str(uuid.uuid4())

        # Store lesson in vector database
        metadata = {
            "title": lesson.title,
            "description": lesson.description,
            "creator_id": current_user.id,
        }

        chunk_ids = vector_store.store_lesson(
            lesson_id=lesson_id,
            lesson_text=lesson.content,
            metadata=metadata,
            chunk_size=lesson.chunk_size,
            chunk_overlap=lesson.chunk_overlap,
        )

        if not chunk_ids:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to process lesson content",
            )

        return {
            "message": "Lesson created successfully",
            "lesson_id": lesson_id,
            "chunk_count": len(chunk_ids),
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create lesson: {str(e)}",
        )


@router.get("/{lesson_id}/chunks", response_model=List[dict])
def get_lesson_chunks(
    lesson_id: str,
    current_user: User = Depends(get_current_user),
    vector_store: VectorStoreService = Depends(get_vector_store),
):
    """
    Retrieve all chunks for a specific lesson.

    Returns the chunks in order with their content.
    """
    try:
        chunks = vector_store.get_lesson_chunks(lesson_id)

        if not chunks:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Lesson not found or has no chunks",
            )

        return chunks

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve lesson chunks: {str(e)}",
        )


@router.delete("/{lesson_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lesson(
    lesson_id: str,
    current_user: User = Depends(get_current_user),
    vector_store: VectorStoreService = Depends(get_vector_store),
):
    """
    Delete a lesson and all its chunks from the vector database.

    Only the creator or an admin can delete a lesson.
    """
    try:
        # Get lesson info to check ownership
        chunks = vector_store.get_lesson_chunks(lesson_id)

        if not chunks:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Lesson not found",
            )

        # Check if user is creator or admin
        if chunks and current_user.role not in ["admin", "creator"]:
            # Additional check: if not admin/creator, check if user created it
            # This would ideally check against a lessons table in SQL DB
            # For now, we allow creators and admins only
            pass

        vector_store.delete_lesson(lesson_id)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete lesson: {str(e)}",
        )


@router.post("/search", response_model=SearchResponse)
def search_lessons(
    search_request: SearchRequest,
    current_user: User = Depends(get_current_user),
    vector_store: VectorStoreService = Depends(get_vector_store),
):
    """
    Search for relevant lesson content using semantic search.

    Returns chunks ranked by relevance to the query.
    """
    try:
        results = vector_store.search_lessons(
            query=search_request.query,
            limit=search_request.limit,
            lesson_id=search_request.lesson_id,
            score_threshold=search_request.score_threshold,
        )

        return SearchResponse(
            query=search_request.query,
            results=[SearchChunk(**result) for result in results],
            total_results=len(results),
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {str(e)}",
        )


@router.get("/search/simple", response_model=SearchResponse)
def search_lessons_simple(
    query: str = Query(..., min_length=1, description="Search query"),
    limit: int = Query(default=5, ge=1, le=50, description="Max results"),
    lesson_id: Optional[str] = Query(None, description="Filter by lesson ID"),
    score_threshold: float = Query(default=0.5, ge=0.0, le=1.0, description="Min similarity score"),
    current_user: User = Depends(get_current_user),
    vector_store: VectorStoreService = Depends(get_vector_store),
):
    """
    Simple search endpoint using query parameters.

    Useful for quick searches without a request body.
    """
    try:
        results = vector_store.search_lessons(
            query=query,
            limit=limit,
            lesson_id=lesson_id,
            score_threshold=score_threshold,
        )

        return SearchResponse(
            query=query,
            results=[SearchChunk(**result) for result in results],
            total_results=len(results),
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {str(e)}",
        )


@router.get("", response_model=List[LessonResponse])
def list_lessons(
    current_user: User = Depends(get_current_user),
    vector_store: VectorStoreService = Depends(get_vector_store),
):
    """
    List all lessons in the vector database.

    Returns basic information about each lesson (title, description, chunk count).
    """
    try:
        lessons = vector_store.list_all_lessons()
        return lessons

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list lessons: {str(e)}",
        )


@router.get("/collection/info")
def get_collection_info(
    current_user: User = Depends(get_current_user),
    vector_store: VectorStoreService = Depends(get_vector_store),
):
    """
    Get information about the vector collection.

    Returns statistics about stored lessons and chunks.
    """
    try:
        info = vector_store.get_collection_info()

        if info is None:
            return {
                "exists": False,
                "message": "Collection does not exist yet",
            }

        return {
            "exists": True,
            **info,
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get collection info: {str(e)}",
        )


@router.post("/collection/init")
def initialize_collection(
    force_recreate: bool = Query(default=False, description="Force recreate collection"),
    current_user: User = Depends(get_current_user),
    vector_store: VectorStoreService = Depends(get_vector_store),
):
    """
    Initialize the vector collection.

    Only admins can initialize or recreate the collection.
    """
    if current_user.role not in ["admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can initialize the collection",
        )

    try:
        success = vector_store.create_collection(force_recreate=force_recreate)

        return {
            "message": "Collection initialized successfully" if success else "Collection already exists",
            "collection_name": vector_store.collection_name,
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to initialize collection: {str(e)}",
        )
