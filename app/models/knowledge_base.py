"""Knowledge base mapping model, linking Gateway knowledge bases to RAGFlow datasets."""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, func
from app.database import Base


class KnowledgeBase(Base):
    __tablename__ = "knowledge_bases"

    kb_id = Column(String(64), primary_key=True, index=True)
    tenant_id = Column(String(64), ForeignKey("tenants.tenant_id"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, default="")
    ragflow_dataset_id = Column(String(255), default="")
    visibility = Column(String(32), default="tenant")  # "tenant", "department", "private"
    department_id = Column(String(64), ForeignKey("departments.department_id"), nullable=True, index=True)
    is_active = Column(Integer, default=1, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f"<KnowledgeBase {self.kb_id}: {self.name} (tenant={self.tenant_id})>"
