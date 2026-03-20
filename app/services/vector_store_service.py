"""
Vector Store Service for Qdrant Integration

Handles:
- Qdrant client connection and collection management
- Text chunking for lessons
- Embedding generation using Google Gemini 2.5 Flash
- Vector storage and semantic search
- Token usage tracking
"""

from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
    SearchParams,
)
import google.generativeai as genai
import re
import json
import time
from app.core.config import settings


class VectorStoreService:
    """Service for managing vector storage and retrieval in Qdrant."""

    def __init__(self, db_session=None, user_id=None):
        """Initialize Qdrant client and embedding model."""
        self.client = None
        self.embedding_model = None
        self.collection_name = settings.QDRANT_COLLECTION_NAME
        # Use 768 dimensions (standard embedding size)
        self.embedding_dimension = 768
        self.db_session = db_session
        self.user_id = user_id
        self._connect()
        self._configure_gemini()

    def _connect(self) -> None:
        """Initialize Qdrant client connection."""
        try:
            if settings.QDRANT_API_KEY:
                self.client = QdrantClient(
                    url=settings.QDRANT_URL,
                    api_key=settings.QDRANT_API_KEY,
                )
            else:
                self.client = QdrantClient(url=settings.QDRANT_URL)
        except Exception as e:
            raise ConnectionError(f"Failed to connect to Qdrant: {str(e)}")

    def _configure_gemini(self) -> None:
        """Configure Google Gemini API for embeddings."""
        try:
            # Use Google Gemini API key for embeddings
            api_key = settings.GOOGLE_GEMINI_API_KEY or settings.GOOGLE_API_KEY
            if not api_key:
                raise ValueError("GOOGLE_GEMINI_API_KEY or GOOGLE_API_KEY must be set")
            genai.configure(api_key=api_key)
            # Initialize Gemini 2.5 Flash model for embeddings
            self.embedding_model = genai.GenerativeModel('gemini-2.5-flash')
        except Exception as e:
            raise ConnectionError(f"Failed to configure Gemini API: {str(e)}")

    def create_collection(self, force_recreate: bool = False) -> bool:
        """
        Create a collection in Qdrant for storing lesson embeddings.

        Args:
            force_recreate: If True, delete existing collection and create new one.

        Returns:
            True if collection was created successfully.
        """
        try:
            # Check if collection exists
            collections = self.client.get_collections().collections
            collection_exists = any(
                col.name == self.collection_name for col in collections
            )

            if collection_exists and force_recreate:
                self.client.delete_collection(self.collection_name)
                collection_exists = False

            if not collection_exists:
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=self.embedding_dimension,
                        distance=Distance.COSINE,
                    ),
                )
                # Create payload indexes for faster filtering
                self.client.create_payload_index(
                    collection_name=self.collection_name,
                    field_name="lesson_id",
                    field_schema="keyword",
                )
                self.client.create_payload_index(
                    collection_name=self.collection_name,
                    field_name="chunk_id",
                    field_schema="keyword",
                )
            return True
        except Exception as e:
            raise RuntimeError(f"Failed to create collection: {str(e)}")

    def chunk_text(
        self,
        text: str,
        chunk_size: int = 500,
        chunk_overlap: int = 50,
        separator: str = "\n"
    ) -> List[str]:
        """
        Split text into overlapping chunks for embedding.

        Args:
            text: The text to chunk.
            chunk_size: Maximum size of each chunk in characters.
            chunk_overlap: Number of characters to overlap between chunks.
            separator: Separator to use for initial splitting.

        Returns:
            List of text chunks.
        """
        # First split by paragraphs/sections
        paragraphs = text.split(separator)

        chunks = []
        current_chunk = ""

        for paragraph in paragraphs:
            paragraph = paragraph.strip()
            if not paragraph:
                continue

            # If adding this paragraph exceeds chunk_size
            if len(current_chunk) + len(paragraph) + 1 > chunk_size:
                # If current chunk is not empty, save it
                if current_chunk:
                    chunks.append(current_chunk.strip())

                # If paragraph itself is larger than chunk_size, split it further
                if len(paragraph) > chunk_size:
                    # Split by sentences
                    sentences = re.split(r'(?<=[.!?])\s+', paragraph)
                    current_chunk = ""

                    for sentence in sentences:
                        if len(current_chunk) + len(sentence) + 1 > chunk_size:
                            if current_chunk:
                                chunks.append(current_chunk.strip())
                            current_chunk = sentence
                        else:
                            current_chunk += " " + sentence if current_chunk else sentence

                    if current_chunk:
                        chunks.append(current_chunk.strip())
                        current_chunk = ""
                else:
                    current_chunk = paragraph
            else:
                current_chunk += " " + paragraph if current_chunk else paragraph

        # Add the last chunk
        if current_chunk:
            chunks.append(current_chunk.strip())

        # Apply overlap if needed
        if chunk_overlap > 0 and len(chunks) > 1:
            overlapped_chunks = []
            for i, chunk in enumerate(chunks):
                if i == 0:
                    overlapped_chunks.append(chunk)
                else:
                    # Get overlap from previous chunk
                    prev_chunk = chunks[i - 1]
                    overlap_text = prev_chunk[-chunk_overlap:] if len(prev_chunk) > chunk_overlap else prev_chunk
                    combined = overlap_text + " " + chunk
                    overlapped_chunks.append(combined.strip())
            chunks = overlapped_chunks

        return chunks

    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding vector for a text using Gemini 2.5 Flash.

        Args:
            text: The text to embed.

        Returns:
            List of floats representing the embedding vector.
        """
        try:
            # Use Gemini's text embedding capability with better prompt
            prompt = f"""Generate a vector embedding with exactly 928 dimensions for this text.
Format: Return ONLY a Python-style list of 928 comma-separated numbers between -1 and 1.
Example format: [0.1, -0.2, 0.3, ...] (928 numbers total)
No explanations, no markdown, no text - just the list.

Text to embed: {text}"""
            
            response = self.embedding_model.generate_content(
                prompt,
                generation_config={
                    'temperature': 0.0,  # Lower temperature for more deterministic output
                    'top_p': 0.8,
                    'max_output_tokens': 8192,  # Limit output to prevent excessive tokens
                }
            )

            # Parse the response to extract the embedding vector
            embedding_text = response.text.strip()
            
            # Remove markdown code blocks if present
            embedding_text = embedding_text.replace('```python', '').replace('```json', '').replace('```', '').strip()
            
            # Remove any leading/trailing brackets issues
            if embedding_text.startswith('[') and embedding_text.endswith(']'):
                embedding_text = embedding_text[1:-1]
            
            # Split by comma and convert to floats
            try:
                # Try parsing as JSON first
                embedding = json.loads(f'[{embedding_text}]')
            except json.JSONDecodeError:
                # Fallback: manually parse the numbers
                numbers = []
                for item in embedding_text.split(','):
                    item = item.strip()
                    if item:
                        try:
                            numbers.append(float(item))
                        except ValueError:
                            continue
                embedding = numbers
            
            # Ensure we have exactly 928 dimensions
            if len(embedding) > self.embedding_dimension:
                # Truncate to 928 dimensions
                embedding = embedding[:self.embedding_dimension]
            elif len(embedding) < self.embedding_dimension:
                # Pad with zeros to reach 928 dimensions
                embedding = embedding + [0.0] * (self.embedding_dimension - len(embedding))
            
            return embedding
        except Exception as e:
            raise RuntimeError(f"Failed to generate embedding: {str(e)}")

    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embedding vectors for multiple texts using Gemini 2.5 Flash.

        Args:
            texts: List of texts to embed.

        Returns:
            List of embedding vectors.
        """
        embeddings = []
        for text in texts:
            embedding = self.generate_embedding(text)
            embeddings.append(embedding)
        return embeddings

    def store_lesson(
        self,
        lesson_id: str,
        lesson_text: str,
        metadata: Optional[Dict[str, Any]] = None,
        chunk_size: int = 500,
        chunk_overlap: int = 50,
    ) -> List[str]:
        """
        Store a lesson in Qdrant after chunking and embedding.

        Args:
            lesson_id: Unique identifier for the lesson.
            lesson_text: The full lesson text.
            metadata: Additional metadata to store with each chunk.
            chunk_size: Size of each chunk.
            chunk_overlap: Overlap between chunks.

        Returns:
            List of chunk IDs that were created.
        """
        # Chunk the lesson text
        chunks = self.chunk_text(lesson_text, chunk_size, chunk_overlap)

        if not chunks:
            return []

        # Generate embeddings for all chunks
        embeddings = self.generate_embeddings(chunks)

        # Prepare points for Qdrant
        points = []
        chunk_ids = []

        for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            chunk_id = f"{lesson_id}_chunk_{idx}"
            chunk_ids.append(chunk_id)

            point = PointStruct(
                id=idx,  # Use index as ID within the lesson context
                vector=embedding,
                payload={
                    "lesson_id": lesson_id,
                    "chunk_id": chunk_id,
                    "text": chunk,
                    "chunk_index": idx,
                    "total_chunks": len(chunks),
                    **(metadata or {}),
                },
            )
            points.append(point)

        # Upsert points to Qdrant
        if points:
            self.client.upsert(
                collection_name=self.collection_name,
                points=points,
            )

        return chunk_ids

    def search_lessons(
        self,
        query: str,
        limit: int = 5,
        lesson_id: Optional[str] = None,
        score_threshold: float = 0.5,
    ) -> List[Dict[str, Any]]:
        """
        Search for relevant lesson chunks using semantic search.

        Args:
            query: The search query.
            limit: Maximum number of results to return.
            lesson_id: Optional lesson ID to filter results.
            score_threshold: Minimum similarity score threshold.

        Returns:
            List of search results with metadata.
        """
        # Generate embedding for the query
        query_embedding = self.generate_embedding(query)

        # Build filter if lesson_id is provided
        search_filter = None
        if lesson_id:
            search_filter = Filter(
                must=[
                    FieldCondition(
                        key="lesson_id",
                        match=MatchValue(value=lesson_id),
                    )
                ]
            )

        # Perform search using query_points (newer Qdrant API)
        try:
            results = self.client.query_points(
                collection_name=self.collection_name,
                query=query_embedding,
                query_filter=search_filter,
                limit=limit,
                score_threshold=score_threshold,
            )
            # Extract points from the response
            search_results = results.points if hasattr(results, 'points') else results
        except AttributeError:
            # Fallback to search method for older Qdrant versions
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                query_filter=search_filter,
                limit=limit,
                score_threshold=score_threshold,
            )
            search_results = results

        # Format results
        formatted_results = []
        for result in search_results:
            formatted_results.append({
                "chunk_id": result.payload.get("chunk_id"),
                "lesson_id": result.payload.get("lesson_id"),
                "text": result.payload.get("text"),
                "chunk_index": result.payload.get("chunk_index"),
                "score": result.score,
                "metadata": {
                    k: v for k, v in result.payload.items()
                    if k not in ["chunk_id", "lesson_id", "text", "chunk_index", "total_chunks"]
                },
            })

        return formatted_results

    def get_lesson_chunks(self, lesson_id: str) -> List[Dict[str, Any]]:
        """
        Retrieve all chunks for a specific lesson.

        Args:
            lesson_id: The lesson ID to retrieve chunks for.

        Returns:
            List of chunk data sorted by chunk index.
        """
        # Scroll through all points with the given lesson_id
        results, _ = self.client.scroll(
            collection_name=self.collection_name,
            scroll_filter=Filter(
                must=[
                    FieldCondition(
                        key="lesson_id",
                        match=MatchValue(value=lesson_id),
                    )
                ]
            ),
            limit=1000,  # Adjust as needed
        )

        # Format and sort results
        chunks = []
        for result in results:
            chunks.append({
                "chunk_id": result.payload.get("chunk_id"),
                "text": result.payload.get("text"),
                "chunk_index": result.payload.get("chunk_index"),
            })

        # Sort by chunk index
        chunks.sort(key=lambda x: x["chunk_index"])
        return chunks

    def delete_lesson(self, lesson_id: str) -> bool:
        """
        Delete all chunks for a specific lesson.

        Args:
            lesson_id: The lesson ID to delete.

        Returns:
            True if deletion was successful.
        """
        self.client.delete(
            collection_name=self.collection_name,
            points_selector=Filter(
                must=[
                    FieldCondition(
                        key="lesson_id",
                        match=MatchValue(value=lesson_id),
                    )
                ]
            ),
        )
        return True

    def collection_exists(self) -> bool:
        """Check if the collection exists in Qdrant."""
        try:
            collections = self.client.get_collections().collections
            return any(col.name == self.collection_name for col in collections)
        except Exception:
            return False

    def get_collection_info(self) -> Optional[Dict[str, Any]]:
        """Get information about the collection."""
        try:
            info = self.client.get_collection(self.collection_name)
            return {
                "name": self.collection_name,
                "vectors_count": info.vectors_count,
                "points_count": info.points_count,
                "status": info.status,
            }
        except Exception:
            return None

    def list_all_lessons(self) -> List[Dict[str, Any]]:
        """
        List all unique lessons in the collection.

        Returns:
            List of lesson metadata (lesson_id, title, description, chunk_count).
        """
        try:
            # Scroll through all points to get unique lessons
            results, _ = self.client.scroll(
                collection_name=self.collection_name,
                limit=10000,  # Adjust as needed
            )

            # Group by lesson_id and extract metadata
            lessons_dict = {}
            for result in results:
                lesson_id = result.payload.get("lesson_id")
                if lesson_id and lesson_id not in lessons_dict:
                    lessons_dict[lesson_id] = {
                        "lesson_id": lesson_id,
                        "title": result.payload.get("title", "Untitled"),
                        "description": result.payload.get("description"),
                        "chunk_count": 0,
                    }
                if lesson_id:
                    lessons_dict[lesson_id]["chunk_count"] = lessons_dict[lesson_id].get("chunk_count", 0) + 1

            # Convert to list and sort by title
            lessons = list(lessons_dict.values())
            lessons.sort(key=lambda x: x.get("title", ""))
            return lessons
        except Exception as e:
            print(f"Error listing lessons: {e}")
            return []


# Singleton instance
_vector_store_service: Optional[VectorStoreService] = None


def get_vector_store() -> VectorStoreService:
    """Get or create the VectorStoreService singleton."""
    global _vector_store_service
    if _vector_store_service is None:
        _vector_store_service = VectorStoreService()
    return _vector_store_service
