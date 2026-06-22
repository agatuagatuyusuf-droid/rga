"""Admin API for knowledge base management."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas.knowledge import (
    KnowledgeBaseCreate, KnowledgeBaseUpdate, KnowledgeBaseResponse,
    DocumentCreate, DocumentResponse, SyncRAGFlowRequest, TestRetrievalRequest,
)
from app.services.knowledge_service import (
    create_knowledge_base, get_knowledge_base, get_knowledge_bases_by_tenant,
    create_document, get_documents_by_kb, sync_ragflow_dataset,
)
from app.services.ragflow_client import ragflow_client
from app.schemas.ragflow import RAGFlowSearchRequest
from app.utils.logger import logger

router = APIRouter(prefix="/api/v1/admin/knowledge", tags=["Admin - Knowledge"])


@router.post("/bases", response_model=KnowledgeBaseResponse)
def create_kb(data: KnowledgeBaseCreate, db: Session = Depends(get_db)):
    """Create a knowledge base mapping."""
    existing = get_knowledge_base(db, data.kb_id)
    if existing:
        raise HTTPException(status_code=409, detail=f"知识库 {data.kb_id} 已存在")
    kb = create_knowledge_base(
        db, data.kb_id, data.tenant_id, data.name,
        data.description, data.ragflow_dataset_id,
        data.visibility, data.department_id,
    )
    logger.info("Knowledge base created", extra={
        "kb_id": kb.kb_id,
        "tenant_id": kb.tenant_id,
    })
    return kb


@router.get("/bases", response_model=List[KnowledgeBaseResponse])
def list_kbs(tenant_id: str, skip: int = 0, limit: int = 100,
             db: Session = Depends(get_db)):
    """List knowledge bases for a tenant."""
    return get_knowledge_bases_by_tenant(db, tenant_id, skip, limit)


@router.get("/bases/{kb_id}", response_model=KnowledgeBaseResponse)
def get_kb(kb_id: str, db: Session = Depends(get_db)):
    """Get a knowledge base by ID."""
    kb = get_knowledge_base(db, kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail=f"知识库 {kb_id} 不存在")
    return kb


@router.post("/documents", response_model=DocumentResponse)
def create_doc(data: DocumentCreate, db: Session = Depends(get_db)):
    """Create a document record."""
    doc = create_document(db, data.doc_id, data.kb_id, data.tenant_id,
                          data.title, data.file_type, data.ragflow_doc_id)
    return doc


@router.get("/documents", response_model=List[DocumentResponse])
def list_docs(kb_id: str, skip: int = 0, limit: int = 100,
              db: Session = Depends(get_db)):
    """List documents in a knowledge base."""
    return get_documents_by_kb(db, kb_id, skip, limit)


@router.post("/sync-ragflow")
def sync_ragflow(data: SyncRAGFlowRequest, db: Session = Depends(get_db)):
    """Sync documents from RAGFlow dataset."""
    result = sync_ragflow_dataset(db, data.tenant_id, data.kb_id)
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["error"])
    return result


@router.post("/test-retrieval")
def test_retrieval(data: TestRetrievalRequest, db: Session = Depends(get_db)):
    """Test retrieval from RAGFlow."""
    from app.models.knowledge_base import KnowledgeBase
    from app.services.permission_service import get_accessible_kb_ids
    from app.services.user_service import get_user

    user = get_user(db, data.user_id, data.tenant_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    kb_ids = data.kb_ids or []
    if not kb_ids:
        # Get all accessible KBs
        kb_ids = get_accessible_kb_ids(db, data.tenant_id, user.role_id, user.department_id)

    kbs = db.query(KnowledgeBase).filter(
        KnowledgeBase.kb_id.in_(kb_ids),
        KnowledgeBase.is_active == 1,
    ).all()

    dataset_ids = [kb.ragflow_dataset_id for kb in kbs if kb.ragflow_dataset_id]
    if not dataset_ids:
        return {"results": [], "message": "没有可检索的知识库"}

    search_req = RAGFlowSearchRequest(
        dataset_ids=dataset_ids,
        query=data.query,
        top_k=5,
    )
    response = ragflow_client.search(search_req)

    return {
        "is_successful": response.is_successful,
        "results_count": len(response.results),
        "results": [
            {
                "chunk_id": r.chunk_id,
                "content": r.content[:200],
                "document_name": r.document_name,
                "page_num": r.page_num,
                "score": r.score,
            }
            for r in response.results
        ],
        "error_message": response.error_message if not response.is_successful else "",
    }
