"""
Centralized application configuration.
Reads from environment variables / .env file.
Swap the *_API_KEY values and USE_MOCK_* flags to go from
mock data -> real Qdrant/Voyage/Firecrawl/LLM integrations.
"""
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    APP_NAME: str = "Requirements-to-Solution AI"
    ENV: str = "development"
    API_V1_PREFIX: str = "/api/v1"

    # CORS — set CORS_ORIGINS env var as comma-separated URLs for production
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        *([origin.strip() for origin in os.environ.get("CORS_ORIGINS", "").split(",") if origin.strip()]),
    ]

    # Auth
    JWT_SECRET: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 8

    # Feature flags: flip these once real services are wired in
    USE_MOCK_VECTOR_DB: bool = False
    USE_MOCK_EMBEDDINGS: bool = False
    USE_MOCK_LLM: bool = False

    # External services (no-ops until keys are supplied)
    QDRANT_URL: str = ""
    QDRANT_API_KEY: str = ""
    VOYAGE_API_KEY: str = ""
    FIRECRAWL_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""
    OPENAI_API_KEY: str = ""

    # Snapshot
    CURRENT_SNAPSHOT_DATE: str = "2026-06-21"

    # Retrieval tuning
    RETRIEVAL_TOP_K: int = 20
    RERANK_TOP_K: int = 5

    class Config:
        env_file = ".env"


settings = Settings()
