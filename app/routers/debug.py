"""Debug endpoints for development and testing."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.config import settings
from app.services.ragflow_client import ragflow_client
from app.utils.logger import logger

router = APIRouter(prefix="/api/v1/debug", tags=["Debug"])


@router.get("/config")
def debug_config():
    """Show non-sensitive configuration (for debugging)."""
    return {
        "ragflow_base_url": settings.RAGFLOW_BASE_URL,
        "model_base_url": settings.MODEL_BASE_URL,
        "model_name": settings.MODEL_NAME,
        "max_context_tokens": settings.MAX_CONTEXT_TOKENS,
        "recent_message_limit": settings.RECENT_MESSAGE_LIMIT,
        "summary_trigger_count": settings.SUMMARY_TRIGGER_MESSAGE_COUNT,
    }


@router.get("/ragflow-check")
def debug_ragflow():
    """Check RAGFlow connectivity."""
    available = ragflow_client.is_available()
    return {
        "config_url": settings.RAGFLOW_BASE_URL,
        "available": available,
        "message": "RAGFlow 可达" if available else "RAGFlow 不可达",
    }
