"""Document model tracking documents in RAGFlow datasets."""

from sqlalchemy import Column, String, Text, DateTime, ForeignKey, func
from app.database import Base


class Document(Base):
    __tablename__ = "documents"

    doc_id = Column(String(64), primary_key=True, index=True)
    kb_id = Column(String(64), ForeignKey("knowledge_bases.kb_id"), nullable=False, index=True)
    tenant_id = Column(String(64), ForeignKey("tenants.tenant_id"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    file_type = Column(String(32), default="")
    ragflow_doc_id = Column(String(255), default="")
    status = Column(String(32), default="pending")  # "pending", "parsed", "failed"
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f"<Document {self.doc_id}: {self.title}>"
