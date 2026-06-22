"""Health check endpoint."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.utils.logger import logger

router = APIRouter(tags=["Health"])


@router.get("/health")
def health_check():
    """Basic health check."""
    return {"status": "ok", "service": "hermes-knowledge-gateway"}


@router.get("/health/db")
def health_db(db: Session = Depends(get_db)):
    """Database connectivity check."""
    try:
        db.execute(db.bind.dialect.statement_compile("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception as e:
        logger.error("Health check DB failed", extra={"error": str(e)})
        return {"status": "error", "database": str(e)}
