"""Chat API router for Hermes integration.

This is the primary interface that Hermes calls to get answers.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.chat import ChatRequest, ChatResponse, ChatHistoryResponse, ChatHistoryItem
from app.services.chat_service import handle_chat, ChatServiceError
from app.services.summary_service import get_session_messages, get_current_summary
from app.utils.logger import logger

router = APIRouter(prefix="/api/v1", tags=["Chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """Main chat endpoint called by Hermes.

    Accepts a user question with tenant/user/session context.
    Returns an answer with sources.
    """
    try:
        response = handle_chat(request, db)
        return response
    except ChatServiceError as e:
        logger.warning("Chat request failed", extra={
            "tenant_id": request.tenant_id,
            "user_id": request.user_id,
            "error": str(e),
        })
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("Unexpected chat error", extra={
            "tenant_id": request.tenant_id,
            "user_id": request.user_id,
            "error": str(e),
        })
        raise HTTPException(status_code=500, detail="内部服务错误")


@router.get("/chat/history", response_model=ChatHistoryResponse)
def chat_history(session_id: str, tenant_id: str, user_id: str, db: Session = Depends(get_db)):
    """Get chat history for a session."""
    messages = get_session_messages(db, session_id, tenant_id)
    summary_obj = get_current_summary(db, session_id)

    history_items = [
        ChatHistoryItem(
            role=msg.role,
            content=msg.content,
        )
        for msg in messages
    ]

    return ChatHistoryResponse(
        session_id=session_id,
        messages=history_items,
        summary=summary_obj.summary_text if summary_obj else None,
    )
