"""Agent orchestration logic combining Qdrant, Tavily, and OpenAI."""
import logging
from typing import Dict, Any
from backend.services.qdrant_service import QdrantService
from backend.services.tavily_service import TavilyService
from backend.services.llm_service import LLMService
from backend.services.embedding_service import EmbeddingService


logger = logging.getLogger(__name__)


class Agent:
    """Main agent orchestrating retrieval and generation."""
    
    def __init__(self):
        """Initialize the agent with all services."""
        self.qdrant_service = QdrantService()
        self.tavily_service = TavilyService()
        self.llm_service = LLMService()
        self.embedding_service = EmbeddingService()
        logger.info("Agent initialized with all services")
    
    async def process_query(
        self,
        query: str,
        qdrant_limit: int = 5,
        tavily_limit: int = 5,
    ) -> Dict[str, Any]:
        """
        Process a user query by searching Qdrant and Tavily, then generating a response.
        
        Args:
            query: User's question
            qdrant_limit: Max results from Qdrant
            tavily_limit: Max results from Tavily
            
        Returns:
            Dictionary containing the response and source information
        """
        try:
            logger.info(f"Processing query: {query}")
            
            # Perform parallel searches
            qdrant_results, tavily_results = await self._retrieve_context(
                query, qdrant_limit, tavily_limit
            )
            
            # Generate comprehensive response
            response = await self.llm_service.generate_response(
                user_query=query,
                qdrant_results=qdrant_results,
                tavily_results=tavily_results,
            )
            
            return {
                "response": response,
                "sources": {
                    "qdrant": qdrant_results,
                    "tavily": tavily_results,
                },
                "query": query,
            }
            
        except Exception as e:
            logger.error(f"Error processing query: {e}")
            raise
    
    async def _retrieve_context(
        self, query: str, qdrant_limit: int, tavily_limit: int
    ) -> tuple:
        """
        Retrieve context from both Qdrant and Tavily in parallel.
        
        Args:
            query: Search query
            qdrant_limit: Max Qdrant results
            tavily_limit: Max Tavily results
            
        Returns:
            Tuple of (qdrant_results, tavily_results)
        """
        try:
            # Generate embeddings for hybrid search
            dense_vector, sparse_vector = await self.embedding_service.generate_embeddings(query)
            
            # Perform Qdrant hybrid search with embeddings
            qdrant_results = await self.qdrant_service.hybrid_search(
                query=query,
                limit=qdrant_limit,
                dense_vector=dense_vector,
                sparse_vector=sparse_vector,
            )
            
            # Perform Tavily web search
            tavily_results = await self.tavily_service.search(
                query=query, max_results=tavily_limit
            )
            
            return qdrant_results, tavily_results
            
        except Exception as e:
            logger.error(f"Error retrieving context: {e}")
            # Return empty results on error to allow graceful degradation
            return [], []

