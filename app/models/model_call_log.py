"""Model call audit log model."""

from sqlalchemy import Column, String, Text, Integer, DateTime, ForeignKey, func
from app.database import Base


class ModelCallLog(Base):
    __tablename__ = "model_call_logs"

    call_id = Column(String(64), primary_key=True, index=True)
    trace_id = Column(String(64), index=True)
    tenant_id = Column(String(64), ForeignKey("tenants.tenant_id"), nullable=False, index=True)
    user_id = Column(String(64), ForeignKey("users.user_id"), nullable=False, index=True)
    session_id = Column(String(64), ForeignKey("chat_sessions.session_id"), nullable=True, index=True)
    model_name = Column(String(255), nullable=False)
    prompt_tokens = Column(Integer, default=0)
    completion_tokens = Column(Integer, default=0)
    duration_ms = Column(Integer, default=0)
    is_successful = Column(Integer, default=1)
    error_message = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    def __repr__(self):
        return f"<ModelCallLog {self.call_id}: model={self.model_name}>"
