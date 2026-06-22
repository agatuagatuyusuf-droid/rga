"""Session summary model for long conversation compression."""

from sqlalchemy import Column, String, Text, DateTime, ForeignKey, func
from app.database import Base


class ChatSummary(Base):
    __tablename__ = "chat_summaries"

    summary_id = Column(String(64), primary_key=True, index=True)
    session_id = Column(String(64), ForeignKey("chat_sessions.session_id"), nullable=False, index=True)
    tenant_id = Column(String(64), ForeignKey("tenants.tenant_id"), nullable=False, index=True)
    summary_text = Column(Text, nullable=False, default="")
    version = Column(String(32), default="1")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f"<ChatSummary session={self.session_id} version={self.version}>"
