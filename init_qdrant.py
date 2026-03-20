#!/usr/bin/env python3
"""
Initialize Qdrant Vector Database

This script initializes the Qdrant collection for lesson storage.
Run this after starting Qdrant to set up the vector database.

Usage:
    python init_qdrant.py
"""

import sys
from pathlib import Path

# Add the project root to the path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.vector_store_service import get_vector_store


def main():
    """Initialize Qdrant collection."""
    print("🚀 Initializing Qdrant Vector Database...")
    print()

    try:
        # Get the vector store service
        vector_store = get_vector_store()

        # Check connection
        print("📡 Checking Qdrant connection...")
        try:
            info = vector_store.client.get_collections()
            print(f"✅ Connected to Qdrant successfully")
            print(f"   Collections: {[col.name for col in info.collections]}")
        except Exception as e:
            print(f"❌ Failed to connect to Qdrant: {e}")
            print()
            print("Make sure Qdrant is running:")
            print("  docker run -p 6333:6333 qdrant/qdrant")
            sys.exit(1)

        # Create collection
        print()
        print(f"📚 Creating collection: {vector_store.collection_name}")
        success = vector_store.create_collection(force_recreate=False)

        if success:
            print(f"✅ Collection created successfully")
        else:
            print(f"ℹ️  Collection already exists")

        # Get collection info
        print()
        print("📊 Collection Information:")
        info = vector_store.get_collection_info()

        if info:
            print(f"   Name: {info['name']}")
            print(f"   Vectors: {info['vectors_count']}")
            print(f"   Points: {info['points_count']}")
            print(f"   Status: {info['status']}")
        else:
            print("   Collection does not exist yet")

        print()
        print("✨ Qdrant initialization complete!")
        print()
        print("Next steps:")
        print("  1. Start the FastAPI server: uvicorn app.main:app --reload")
        print("  2. Create lessons via POST /api/v1/lessons")
        print("  3. Search lessons via POST /api/v1/lessons/search")

    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
