"""Hermes Knowledge Gateway - FastAPI application."""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from app.database import init_db
from app.config import settings
from app.utils.logger import logger

# Import routers
from app.routers import health, chat, admin_tenants, admin_users, admin_knowledge, debug


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: initialize database on startup."""
    logger.info("Starting Hermes Knowledge Gateway...", extra={
        "model": settings.MODEL_NAME,
        "ragflow_url": settings.RAGFLOW_BASE_URL,
        "max_context_tokens": settings.MAX_CONTEXT_TOKENS,
    })
    try:
        init_db()
        logger.info("Database tables initialized")
    except Exception as e:
        logger.warning("Database initialization deferred (may be first run or DB not ready)", extra={"error": str(e)})
    yield
    logger.info("Hermes Knowledge Gateway shutting down")


app = FastAPI(
    title="Hermes Knowledge Gateway",
    description="Enterprise knowledge gateway connecting Hermes to local knowledge bases and LLMs.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS - allow Hermes and other internal services
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(health.router)
app.include_router(chat.router)
app.include_router(admin_tenants.router)
app.include_router(admin_users.router)
app.include_router(admin_knowledge.router)
app.include_router(debug.router)


@app.get("/")
def root():
    """Root endpoint with API info."""
    return {
        "service": "Hermes Knowledge Gateway",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
    }
