"""Embedding service for generating dense and sparse vectors."""
import logging
from typing import List, Tuple, Dict
from openai import AsyncOpenAI
from sklearn.feature_extraction.text import HashingVectorizer

from backend.config import settings


logger = logging.getLogger(__name__)


class EmbeddingService:
    """
    Service for generating embeddings from text.
    
    Uses OpenAI text-embedding-3-small for dense vectors and
    sklearn HashingVectorizer for sparse vectors.
    """
    
    def __init__(self):
        """Initialize embedding service."""
        # Initialize OpenAI client for dense embeddings
        self.dense_client = AsyncOpenAI(api_key=settings.openai_api_key)
        
        # Initialize HashingVectorizer for sparse embeddings
        # Using 2^20 features (1,048,576 dimensions) for good coverage
        # Using binary=True gives us term frequency presence
        self.sparse_vectorizer = HashingVectorizer(
            n_features=2**20,  # 1,048,576 features
            alternate_sign=True,  # Better for cosine similarity
            norm='l2',  # L2 normalization
            lowercase=True,  # Case-insensitive
            analyzer='word',  # Word-level tokenization
        )
        
        logger.info("Embedding service initialized with OpenAI and HashingVectorizer")
    
    async def generate_embeddings(self, text: str) -> Tuple[List[float], Dict[int, float]]:
        """
        Generate both dense and sparse embeddings from text.
        
        Args:
            text: Input text to embed
            
        Returns:
            Tuple of (dense_vector, sparse_vector)
            - dense_vector: List of floats from OpenAI
            - sparse_vector: Dict mapping indices to values
        """
        try:
            # Generate dense embedding using OpenAI
            dense_response = await self.dense_client.embeddings.create(
                model="text-embedding-3-small",
                input=text
            )
            dense_vector = dense_response.data[0].embedding
            
            # Generate sparse embedding using HashingVectorizer
            # HashingVectorizer is stateless, so we can use transform directly
            sparse_matrix = self.sparse_vectorizer.transform([text])
            sparse_array = sparse_matrix[0].toarray().flatten()
            
            # Convert to dict format (indices with non-zero values)
            # Sparse representation: only store non-zero values
            sparse_dict = {
                int(idx): float(val)
                for idx, val in enumerate(sparse_array)
                if val != 0.0
            }
            
            logger.debug(
                f"Generated embeddings: dense={len(dense_vector)}, "
                f"sparse={len(sparse_dict)} non-zero features"
            )
            
            return dense_vector, sparse_dict
            
        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
            raise

