"""FastAPI application main entry point."""
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from contextlib import asynccontextmanager
from typing import Optional

from backend.config import settings
from backend.agent import Agent


# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize agent instance
agent: Optional[Agent] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle."""
    global agent
    
    # Startup: Initialize agent
    logger.info("Starting application...")
    try:
        agent = Agent()
        logger.info("Agent initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize agent: {e}")
        raise
    
    yield
    
    # Shutdown: Cleanup
    logger.info("Shutting down application...")
    agent = None


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    description="Agentic application with RAG and web search capabilities",
    version="1.0.0",
    lifespan=lifespan,
    debug=settings.debug,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],  # Next.js default ports
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response models
class QueryRequest(BaseModel):
    """Request model for query endpoint."""
    query: str = Field(..., description="User's question", min_length=1)
    qdrant_limit: int = Field(default=5, description="Max results from Qdrant", ge=1, le=20)
    tavily_limit: int = Field(default=5, description="Max results from Tavily", ge=1, le=10)


class QueryResponse(BaseModel):
    """Response model for query endpoint."""
    response: str = Field(..., description="Generated answer")
    query: str = Field(..., description="Original query")
    sources: dict = Field(..., description="Source information")


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    message: str


# API endpoints
@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint."""
    return HealthResponse(
        status="ok",
        message=f"{settings.app_name} is running"
    )


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        message="All services operational"
    )


@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """
    Process a user query using Qdrant, Tavily, and OpenAI.
    
    Args:
        request: Query request with user question
        
    Returns:
        Comprehensive response with sources
    """
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    try:
        logger.info(f"Received query: {request.query}")
        
        result = await agent.process_query(
            query=request.query,
            qdrant_limit=request.qdrant_limit,
            tavily_limit=request.tavily_limit,
        )
        
        return QueryResponse(**result)
        
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
    )

