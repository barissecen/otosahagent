"""Qdrant vector database service for hybrid search."""
import logging
from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Filter,
    FieldCondition,
    MatchValue,
)
from backend.config import settings


logger = logging.getLogger(__name__)


class QdrantService:
    """Service for interacting with Qdrant vector database."""
    
    def __init__(self):
        """Initialize Qdrant client."""
        try:
            if settings.qdrant_api_key:
                self.client = QdrantClient(
                    url=settings.qdrant_url,
                    api_key=settings.qdrant_api_key
                )
            else:
                self.client = QdrantClient(url=settings.qdrant_url)
            
            logger.info(f"Connected to Qdrant at {settings.qdrant_url}")
            
        except Exception as e:
            logger.error(f"Failed to connect to Qdrant: {e}")
            raise
    
    async def hybrid_search(
        self,
        query: str,
        limit: int = 5,
        score_threshold: Optional[float] = None,
        filters: Optional[Dict[str, Any]] = None,
        dense_vector: Optional[List[float]] = None,
        sparse_vector: Optional[Dict[int, float]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Perform hybrid search (sparse + dense) on the collection.
        
        Args:
            query: Search query text (used for fallback if vectors not provided)
            limit: Maximum number of results
            score_threshold: Minimum score threshold
            filters: Optional metadata filters
            dense_vector: Dense vector for the query (optional)
            sparse_vector: Sparse vector for the query (optional)
            
        Returns:
            List of relevant documents with metadata and scores
            
        Note:
            This method expects your collection to have both dense and sparse vectors configured.
            Pass dense_vector and sparse_vector arguments if you have pre-computed embeddings.
            Otherwise, you'll need to compute these from the query text using your embedding models.
        """
        try:
            # Build filter if provided
            query_filter = None
            if filters:
                conditions = []
                for key, value in filters.items():
                    conditions.append(
                        FieldCondition(key=key, match=MatchValue(value=value))
                    )
                if conditions:
                    query_filter = Filter(must=conditions)
            
            # Perform hybrid search
            # For now, use dense search only (hybrid may need special collection setup)
            if dense_vector is not None:
                # Use dense vector for search with named vector
                search_results = self.client.search(
                    collection_name=settings.qdrant_collection_name,
                    query_vector=("dense", dense_vector),  # Named vector tuple
                    query_filter=query_filter,
                    limit=limit,
                    score_threshold=score_threshold,
                    with_payload=True,
                    with_vectors=False,
                )
            else:
                # Note: You should compute embeddings from the query text
                # This is a placeholder - actual implementation depends on your embedding pipeline
                logger.warning(
                    "No vectors provided for search. "
                    "Please compute dense_vector and sparse_vector from the query text "
                    "using your embedding models."
                )
                # Return empty results if no vectors are provided
                # In production, you would compute embeddings here
                search_results = []
            
            # Parse results
            results = []
            for hit in search_results:
                results.append({
                    "id": hit.id,
                    "score": hit.score,
                    "content": hit.payload.get("content", ""),
                    "metadata": {k: v for k, v in hit.payload.items() if k != "content"},
                })
            
            logger.info(f"Found {len(results)} results for query: {query[:50]}")
            return results
            
        except Exception as e:
            logger.error(f"Error performing hybrid search: {e}")
            raise

