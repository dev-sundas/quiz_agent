# Qdrant Vector Database Integration

This document explains how to set up and use the Qdrant **Cloud** vector database for semantic search in Quiz Agent.

## Overview

The Quiz Agent now supports:
- **Lesson Storage**: Store educational content as vector embeddings
- **Semantic Search**: Find relevant content using natural language queries
- **Text Chunking**: Automatically split long documents into searchable chunks
- **RAG (Retrieval Augmented Generation)**: Use retrieved content for AI quiz generation
- **Gemini 2.5 Flash Embeddings**: High-quality embeddings using Google's latest model
- **Qdrant Cloud**: Fully managed vector database service

## Prerequisites

### 1. Qdrant Cloud Cluster

You need a Qdrant Cloud cluster. Sign up at [cloud.qdrant.io](https://cloud.qdrant.io)

### 2. Configure Environment Variables

Add the following to your `.env` file:

```env
# Qdrant Vector Database Configuration
QDRANT_URL=https://your-cluster-id.sa-east-1-0.aws.cloud.qdrant.io:6333
QDRANT_API_KEY=your-api-key
QDRANT_COLLECTION_NAME=lessons
EMBEDDING_MODEL=gemini-2.5-flash
EMBEDDING_DIMENSION=928
```

**Important**: The Qdrant Cloud URL must include the port `:6333`. Gemini 2.5 Flash produces **928-dimensional** embeddings.

Example:
```env
QDRANT_URL=https://9b71bbe8-2848-4100-a783-9c7e57e99852.sa-east-1-0.aws.cloud.qdrant.io:6333
```

### 3. Google Gemini API Key

Ensure you have a valid Google Gemini API key in your `.env`:

```env
GOOGLE_GEMINI_API_KEY=your_gemini_api_key
```

## Initialization

Run the initialization script to create the Qdrant collection:

```bash
python init_qdrant.py
```

This will:
- Connect to Qdrant Cloud
- Create the `lessons` collection with 768-dimensional vectors
- Set up payload indexes for fast filtering

## API Endpoints

### Create a Lesson

```bash
POST /api/v1/lessons
Content-Type: application/json
Authorization: Bearer <token>

{
  "title": "Python Basics",
  "content": "Python is a high-level programming language...",
  "description": "Introduction to Python programming",
  "chunk_size": 500,
  "chunk_overlap": 50
}
```

### Search Lessons

```bash
POST /api/v1/lessons/search
Content-Type: application/json
Authorization: Bearer <token>

{
  "query": "What is Python?",
  "limit": 5,
  "score_threshold": 0.5
}
```

Or using query parameters:

```bash
GET /api/v1/lessons/search/simple?query=What%20is%20Python?&limit=5
Authorization: Bearer <token>
```

### Get Lesson Chunks

```bash
GET /api/v1/lessons/{lesson_id}/chunks
Authorization: Bearer <token>
```

### Delete a Lesson

```bash
DELETE /api/v1/lessons/{lesson_id}
Authorization: Bearer <token>
```

### Get Collection Info

```bash
GET /api/v1/lessons/collection/info
Authorization: Bearer <token>
```

### Initialize Collection (Admin Only)

```bash
POST /api/v1/lessons/collection/init?force_recreate=false
Authorization: Bearer <admin_token>
```

## Architecture

### Vector Store Service

Located at: `app/services/vector_store_service.py`

Key components:
- **QdrantClient**: Manages connection to Qdrant Cloud
- **Gemini 2.5 Flash**: Generates high-quality 768-dimensional embeddings
- **Text Chunking**: Splits long documents into overlapping chunks

### Embedding Model: Gemini 2.5 Flash

The system uses Google's Gemini 2.5 Flash which:
- Produces 768-dimensional vectors
- Provides state-of-the-art semantic understanding
- Handles multiple languages
- Captures nuanced context and meaning

### Text Chunking Strategy

Lessons are split into chunks with:
- **Chunk Size**: 500 characters (configurable)
- **Overlap**: 50 characters between chunks
- **Paragraph-aware**: Respects paragraph boundaries
- **Sentence-aware**: Further splits long paragraphs by sentences

## Usage Example

### 1. Initialize Collection

```bash
python init_qdrant.py
```

### 2. Create a Lesson

```bash
curl -X POST http://localhost:8000/api/v1/lessons \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "title": "Machine Learning Basics",
    "content": "Machine learning is a subset of artificial intelligence...",
    "description": "Introduction to ML concepts"
  }'
```

### 3. Search for Content

```bash
curl -X POST http://localhost:8000/api/v1/lessons/search \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "query": "What is neural network?",
    "limit": 3
  }'
```

## Qdrant Cloud Dashboard

Access your Qdrant Cloud dashboard at: [https://cloud.qdrant.io](https://cloud.qdrant.io)

Here you can:
- View collections
- Inspect vectors and payloads
- Run test searches
- Monitor performance
- Manage cluster settings

## Troubleshooting

### Connection Error

If you get a connection error:
1. Check the URL in `.env` includes port `:6333`
   ```env
   QDRANT_URL=https://your-cluster-id.sa-east-1-0.aws.cloud.qdrant.io:6333
   ```
2. Verify your API key is correct
3. Ensure your cluster is active in Qdrant Cloud console

### Gemini API Error

If embeddings fail:
1. Check `GOOGLE_GEMINI_API_KEY` is set in `.env`
2. Verify your API key has the necessary permissions
3. Check your quota usage in Google AI Studio

### Dimension Mismatch

If you get dimension errors:
- Ensure `EMBEDDING_DIMENSION=768` in `.env`
- Recreate collection if changing dimensions: `POST /api/v1/lessons/collection/init?force_recreate=true`

## Next Steps

### Phase 20: RAG Quiz Generation
- Retrieve relevant lesson chunks
- Inject into quiz generation prompt
- Generate context-aware quizzes

### Phase 21: Token Tracking
- Track tokens used for embeddings
- Monitor search query costs
- Build usage analytics

### Phase 22: Analytics
- Track search patterns
- Monitor lesson usage
- Build cost dashboards