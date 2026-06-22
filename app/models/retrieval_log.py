"""Retrieval audit log model."""

from sqlalchemy import Column, String, Text, Integer, DateTime, ForeignKey, func
from app.database import Base


class RetrievalLog(Base):
    __tablename__ = "retrieval_logs"

    log_id = Column(String(64), primary_key=True, index=True)
    trace_id = Column(String(64), index=True)
    tenant_id = Column(String(64), ForeignKey("tenants.tenant_id"), nullable=False, index=True)
    user_id = Column(String(64), ForeignKey("users.user_id"), nullable=False, index=True)
    session_id = Column(String(64), ForeignKey("chat_sessions.session_id"), nullable=True, index=True)
    query_text = Column(Text, nullable=False)
    kb_ids = Column(Text, default="[]")
    results_count = Column(Integer, default=0)
    sources_json = Column(Text, default="[]")
    is_successful = Column(Integer, default=1)
    error_message = Column(Text, default="")
    duration_ms = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    def __repr__(self):
        return f"<RetrievalLog {self.log_id}: query='{self.query_text[:50]}'>"
