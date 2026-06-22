"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://hermes:hermes@localhost:5432/hermes_gateway"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # RAGFlow
    RAGFLOW_BASE_URL: str = "http://localhost:9380"
    RAGFLOW_API_KEY: str = ""

    # Local Model (OpenAI-compatible)
    MODEL_BASE_URL: str = "http://localhost:8001/v1"
    MODEL_API_KEY: Optional[str] = None
    MODEL_NAME: str = "qwen-27b-chat"
    MODEL_TIMEOUT: int = 120
    MAX_CONTEXT_TOKENS: int = 8192

    # Context Budget (%)
    CONTEXT_BUDGET_SYSTEM: int = 10
    CONTEXT_BUDGET_USER_IDENTITY: int = 5
    CONTEXT_BUDGET_SUMMARY: int = 15
    CONTEXT_BUDGET_RECENT_MESSAGES: int = 20
    CONTEXT_BUDGET_KNOWLEDGE: int = 45
    CONTEXT_BUDGET_SAFETY_MARGIN: int = 5

    # Session
    RECENT_MESSAGE_LIMIT: int = 8
    SUMMARY_TRIGGER_MESSAGE_COUNT: int = 12

    # Logging
    LOG_LEVEL: str = "INFO"

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
