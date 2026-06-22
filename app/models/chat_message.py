"""Individual chat message within a session."""

from sqlalchemy import Column, String, Text, Integer, DateTime, ForeignKey, func
from app.database import Base


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    message_id = Column(String(64), primary_key=True, index=True)
    session_id = Column(String(64), ForeignKey("chat_sessions.session_id"), nullable=False, index=True)
    tenant_id = Column(String(64), ForeignKey("tenants.tenant_id"), nullable=False, index=True)
    user_id = Column(String(64), ForeignKey("users.user_id"), nullable=False, index=True)
    role = Column(String(32), nullable=False)  # "user" or "assistant"
    content = Column(Text, nullable=False)
    sources = Column(Text, default="[]")  # JSON-encoded list of sources
    trace_id = Column(String(64), default="")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    def __repr__(self):
        return f"<ChatMessage {self.message_id}: {self.role} session={self.session_id}>"
