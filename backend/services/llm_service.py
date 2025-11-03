"""OpenAI LLM service for generating responses."""
import logging
from typing import List, Dict, Any, Optional
from openai import AsyncOpenAI
from backend.config import settings


logger = logging.getLogger(__name__)


class LLMService:
    """Service for interacting with OpenAI models."""
    
    def __init__(self):
        """Initialize OpenAI client."""
        try:
            self.client = AsyncOpenAI(api_key=settings.openai_api_key)
            logger.info("OpenAI client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI client: {e}")
            raise
    
    async def generate_response(
        self,
        user_query: str,
        qdrant_results: List[Dict[str, Any]],
        tavily_results: List[Dict[str, Any]],
        model: str = "gpt-4o-mini",
        temperature: float = 0.7,
    ) -> str:
        """
        Generate a comprehensive response using retrieved context.
        
        Args:
            user_query: The original user query
            qdrant_results: Results from Qdrant vector search
            tavily_results: Results from Tavily web search
            model: OpenAI model to use
            temperature: Sampling temperature
            
        Returns:
            Generated response text
        """
        try:
            # Build context from retrieved results
            context_parts = []
            
            # Add Qdrant results
            if qdrant_results:
                context_parts.append("## Internal Knowledge Base Results:\n")
                for i, result in enumerate(qdrant_results, 1):
                    context_parts.append(f"\n[Source {i}] (Score: {result.get('score', 0):.3f})\n")
                    context_parts.append(f"Content: {result.get('content', '')}\n")
                    if result.get('metadata'):
                        context_parts.append(f"Metadata: {result['metadata']}\n")
            
            # Add Tavily results
            if tavily_results:
                context_parts.append("\n## Web Search Results:\n")
                for i, result in enumerate(tavily_results, 1):
                    if result.get("type") == "answer":
                        context_parts.append(f"\n[AI-Generated Answer]\n{result.get('content', '')}\n")
                    else:
                        context_parts.append(f"\n[Web Source {i}]")
                        if result.get("title"):
                            context_parts.append(f"Title: {result.get('title')}\n")
                        if result.get("url"):
                            context_parts.append(f"URL: {result.get('url')}\n")
                        context_parts.append(f"Content: {result.get('content', '')}\n")
            
            context = "\n".join(context_parts)
            
            # Create system and user messages
            system_message = """You are a helpful AI assistant that provides comprehensive and accurate answers 
            based on both internal knowledge bases and current web information. 

            Your responses should:
            1. Directly answer the user's question
            2. Synthesize information from all provided sources
            3. Be descriptive, accurate, and well-structured
            4. Cite sources when relevant
            5. Be honest about limitations or uncertainties
            
            Provide a thorough, well-organized response."""

            user_message = f"""User Question: {user_query}

            Context from Knowledge Base and Web Search:
            {context}

            Please provide a comprehensive answer to the user's question based on the above context."""
            
            # Generate response
            response = await self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": user_message},
                ],
                temperature=temperature,
            )
            
            generated_text = response.choices[0].message.content
            logger.info(f"Generated response for query: {user_query[:50]}")
            
            return generated_text
            
        except Exception as e:
            logger.error(f"Error generating LLM response: {e}")
            raise

