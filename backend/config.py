"""Configuration management for the application."""
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # OpenAI Configuration
    openai_api_key: str
    
    # Qdrant Configuration
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: Optional[str] = None
    qdrant_collection_name: str = Field(default="docs_index", validation_alias="QDRANT_COLLECTION")
    
    # Tavily Configuration
    tavily_api_key: str
    
    # Application Configuration
    app_name: str = "Otosaha Agent"
    debug: bool = False
    log_level: str = "INFO"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"  # Ignore extra fields like NEXT_PUBLIC_API_URL
    )


# Global settings instance
settings = Settings()

