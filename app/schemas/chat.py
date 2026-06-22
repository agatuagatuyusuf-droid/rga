"""Chat request/response schemas."""

from pydantic import BaseModel, Field
from typing import Optional, List


class ChatRequest(BaseModel):
    tenant_id: str = Field(..., description="Enterprise tenant ID")
    user_id: str = Field(..., description="Employee user ID")
    session_id: str = Field(..., description="Conversation session ID")
    message: str = Field(..., min_length=1, description="User's question")


class SourceItem(BaseModel):
    title: str = ""
    page: Optional[int] = None
    chunk_id: str = ""
    score: Optional[float] = None


class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceItem] = []
    session_id: str
    trace_id: str


class ChatHistoryItem(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    sources: List[SourceItem] = []


class ChatHistoryResponse(BaseModel):
    session_id: str
    messages: List[ChatHistoryItem] = []
    summary: Optional[str] = None
