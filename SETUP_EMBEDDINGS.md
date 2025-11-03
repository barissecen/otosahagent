# Setting Up Embedding Models

This guide explains how to configure your embedding models for hybrid search in Qdrant.

## Overview

The application uses hybrid search with both **dense** and **sparse** vectors. You need to configure your embedding models to match your Qdrant collection setup.

## Current Implementation

The `EmbeddingService` (`backend/services/embedding_service.py`) currently returns placeholder vectors. You need to implement your actual embedding models.

## Step 1: Choose Your Embedding Models

### Dense Models (Recommended)
- **OpenAI embeddings**: `text-embedding-3-small` or `text-embedding-3-large`
- **Sentence Transformers**: `all-MiniLM-L6-v2`, `multi-qa-mpnet-base-dot-v1`
- **Cohere**: `embed-english-v3.0`

### Sparse Models
- **BM25** (bag-of-words)
- **SPLADE** (Learned sparse representations)
- **OpenAI's sparse embeddings**

## Step 2: Implement Embeddings

### Option A: Using OpenAI Embeddings

```python
# backend/services/embedding_service.py
import logging
from typing import List, Tuple, Dict
from openai import AsyncOpenAI
from backend.config import settings

logger = logging.getLogger(__name__)

class EmbeddingService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        # For sparse embeddings, you might use BM25 or another method
        logger.info("Embedding service initialized with OpenAI")
    
    async def generate_embeddings(self, text: str) -> Tuple[List[float], Dict[int, float]]:
        """Generate dense and sparse embeddings."""
        # Generate dense embedding
        response = await self.client.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )
        dense_vector = response.data[0].embedding
        
        # Generate sparse embedding (example using simple TF-IDF-like approach)
        sparse_vector = self._generate_sparse_vector(text)
        
        return dense_vector, sparse_vector
    
    def _generate_sparse_vector(self, text: str) -> Dict[int, float]:
        """
        Generate sparse vector representation.
        
        This is a simplified example. In production, use proper BM25
        or learned sparse embeddings.
        """
        # TODO: Implement your sparse embedding logic
        # Example: word_to_id mapping, TF-IDF scores, etc.
        return {}
```

### Option B: Using Sentence Transformers + Sparse

```python
from sentence_transformers import SentenceTransformer
import spacy

class EmbeddingService:
    def __init__(self):
        self.dense_model = SentenceTransformer('all-MiniLM-L6-v2')
        # Initialize sparse model (BM25, SPLADE, etc.)
        self.sparse_model = None  # Your sparse model here
        logger.info("Embedding service initialized")
    
    async def generate_embeddings(self, text: str) -> Tuple[List[float], Dict[int, float]]:
        # Generate dense embedding
        dense_vector = self.dense_model.encode(text).tolist()
        
        # Generate sparse embedding
        sparse_vector = self._generate_sparse_vector(text)
        
        return dense_vector, sparse_vector
```

## Step 3: Match Qdrant Collection Configuration

Your Qdrant collection must be configured to accept both dense and sparse vectors:

```python
from qdrant_client import QdrantClient, models

client = QdrantClient(url="http://localhost:6333")

client.create_collection(
    collection_name="documents",
    vectors_config={
        "text-dense": models.VectorParams(
            size=1536,  # Match your dense model's output size
            distance=models.Distance.COSINE,
        )
    },
    sparse_vectors_config={
        "text-sparse": models.SparseVectorParams(
            index=models.SparseIndexParams(on_disk=False)
        )
    },
)
```

**Important**: The vector names (`text-dense` and `text-sparse`) must match what you use in your embedding service and in `QdrantService.hybrid_search()`.

## Step 4: Index Your Data

When indexing documents, include both dense and sparse vectors:

```python
from backend.services.embedding_service import EmbeddingService

embedding_service = EmbeddingService()

async def index_document(doc_id: str, content: str):
    dense_vec, sparse_vec = await embedding_service.generate_embeddings(content)
    
    client.upsert(
        collection_name="documents",
        points=[
            models.PointStruct(
                id=doc_id,
                vector={"text-dense": dense_vec},
                sparse_vector={"text-sparse": sparse_vec},
                payload={"content": content}
            )
        ]
    )
```

## Testing

Test your embedding service:

```python
from backend.services.embedding_service import EmbeddingService

async def test_embeddings():
    service = EmbeddingService()
    dense, sparse = await service.generate_embeddings("Test query")
    
    print(f"Dense vector size: {len(dense)}")
    print(f"Sparse vector entries: {len(sparse)}")
```

## Common Issues

### "Vector dimension mismatch"
- Ensure your dense model output size matches `VectorParams.size` in Qdrant
- Check that sparse vectors use the correct format: `Dict[int, float]`

### "Collection not found"
- Create your collection with both dense and sparse vector configs
- Verify the collection name matches `QDRANT_COLLECTION_NAME` in `.env`

### "No results returned"
- Check that embeddings are being generated correctly
- Verify your collection has indexed documents
- Enable debug logging to see embedding generation

## Resources

- [Qdrant Hybrid Search Docs](https://qdrant.tech/articles/sparse-vectors/)
- [OpenAI Embeddings](https://platform.openai.com/docs/guides/embeddings)
- [Sentence Transformers](https://www.sbert.net/)
- [SPLADE Models](https://github.com/naver/splade)

