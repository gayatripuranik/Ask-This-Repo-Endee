"""Configuration management for the codebase Q&A system."""
import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Load .env file from the same directory as this config file
env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)


class Config:
    """Application configuration."""
    
    # Endee settings
    ENDEE_BASE_URL: str = os.getenv("ENDEE_BASE_URL", "http://localhost:8080")
    ENDEE_AUTH_TOKEN: Optional[str] = os.getenv("ENDEE_AUTH_TOKEN", None)
    
    # Embedding settings
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers")
    _openai_key_raw = os.getenv("OPENAI_API_KEY", None)
    OPENAI_API_KEY: Optional[str] = _openai_key_raw.strip() if _openai_key_raw else None
    
    # Default embedding model for sentence-transformers
    DEFAULT_EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"  # 384 dimensions
    
    # Index settings
    INDEX_NAME: str = os.getenv("INDEX_NAME", "codebase_index")
    EMBEDDING_DIMENSION: int = int(os.getenv("EMBEDDING_DIMENSION", "384"))
    
    # Chunking settings
    MAX_CHUNK_SIZE: int = 1000  # characters
    CHUNK_OVERLAP: int = 200  # characters
    
    # Retrieval settings
    TOP_K: int = 5  # Number of chunks to retrieve
    
    @classmethod
    def get_headers(cls) -> dict:
        """Get HTTP headers for Endee API requests."""
        headers = {"Content-Type": "application/json"}
        if cls.ENDEE_AUTH_TOKEN:
            headers["Authorization"] = cls.ENDEE_AUTH_TOKEN
        return headers
