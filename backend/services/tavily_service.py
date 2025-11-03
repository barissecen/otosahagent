"""Tavily web search service."""
import logging
from typing import List, Dict, Any
from tavily import TavilyClient
from backend.config import settings


logger = logging.getLogger(__name__)


class TavilyService:
    """Service for web search using Tavily API."""
    
    def __init__(self):
        """Initialize Tavily client."""
        try:
            self.client = TavilyClient(api_key=settings.tavily_api_key)
            logger.info("Tavily client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Tavily client: {e}")
            raise
    
    async def search(
        self,
        query: str,
        max_results: int = 5,
        search_depth: str = "advanced",
        include_answer: bool = True,
        include_raw_content: bool = True,
    ) -> List[Dict[str, Any]]:
        """
        Search the web using Tavily.
        
        Args:
            query: Search query
            max_results: Maximum number of results
            search_depth: Search depth ("basic" or "advanced")
            include_answer: Whether to include AI-generated answer
            include_raw_content: Whether to include raw content
            
        Returns:
            List of search results with content and metadata
        """
        try:
            response = self.client.search(
                query=query,
                max_results=max_results,
                search_depth=search_depth,
                include_answer=include_answer,
                include_raw_content=include_raw_content,
            )
            
            results = []
            
            # Include AI-generated answer if available
            if include_answer and "answer" in response:
                results.append({
                    "type": "answer",
                    "content": response["answer"],
                    "query": query,
                })
            
            # Include individual search results
            if "results" in response:
                for result in response["results"]:
                    results.append({
                        "type": "web_result",
                        "title": result.get("title", ""),
                        "url": result.get("url", ""),
                        "content": result.get("content", ""),
                        "score": result.get("score", 0.0),
                        "raw_content": result.get("raw_content", "") if include_raw_content else "",
                    })
            
            logger.info(f"Found {len(results)} web results for query: {query[:50]}")
            return results
            
        except Exception as e:
            logger.error(f"Error performing Tavily search: {e}")
            return []

