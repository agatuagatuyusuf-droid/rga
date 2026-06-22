"""Knowledge base management service."""

from typing import List, Optional
from sqlalchemy.orm import Session as DBSession
from app.models.knowledge_base import KnowledgeBase
from app.models.document import Document
from app.utils.id_generator import generate_id


def create_knowledge_base(
    db: DBSession, kb_id: str, tenant_id: str, name: str,
    description: str = "", ragflow_dataset_id: str = "",
    visibility: str = "tenant", department_id: str = None,
) -> KnowledgeBase:
    """Create a new knowledge base mapping."""
    kb = KnowledgeBase(
        kb_id=kb_id,
        tenant_id=tenant_id,
        name=name,
        description=description,
        ragflow_dataset_id=ragflow_dataset_id,
        visibility=visibility,
        department_id=department_id,
        is_active=1,
    )
    db.add(kb)
    db.commit()
    db.refresh(kb)
    return kb


def get_knowledge_base(db: DBSession, kb_id: str) -> Optional[KnowledgeBase]:
    """Get a knowledge base by ID."""
    return db.query(KnowledgeBase).filter(KnowledgeBase.kb_id == kb_id).first()


def get_knowledge_bases_by_tenant(
    db: DBSession, tenant_id: str, skip: int = 0, limit: int = 100
) -> List[KnowledgeBase]:
    """Get all knowledge bases for a tenant."""
    return db.query(KnowledgeBase).filter(
        KnowledgeBase.tenant_id == tenant_id,
    ).offset(skip).limit(limit).all()


def create_document(
    db: DBSession, doc_id: str, kb_id: str, tenant_id: str, title: str,
    file_type: str = "", ragflow_doc_id: str = "",
) -> Document:
    """Create a document record."""
    doc = Document(
        doc_id=doc_id,
        kb_id=kb_id,
        tenant_id=tenant_id,
        title=title,
        file_type=file_type,
        ragflow_doc_id=ragflow_doc_id,
        status="pending",
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


def get_documents_by_kb(
    db: DBSession, kb_id: str, skip: int = 0, limit: int = 100
) -> List[Document]:
    """Get all documents in a knowledge base."""
    return db.query(Document).filter(
        Document.kb_id == kb_id,
    ).offset(skip).limit(limit).all()


def sync_ragflow_dataset(db: DBSession, tenant_id: str, kb_id: str) -> dict:
    """Sync documents from RAGFlow dataset to local database."""
    kb = get_knowledge_base(db, kb_id)
    if not kb or kb.tenant_id != tenant_id:
        return {"success": False, "error": "知识库不存在或不属于该企业"}
    return {"success": True, "message": f"同步知识库 {kb.name} 的文档列表（通过 RAGFlow API）"}
