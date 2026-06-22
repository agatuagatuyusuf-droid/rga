"""Knowledge base and document schema definitions."""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class KnowledgeBaseCreate(BaseModel):
    kb_id: str = Field(..., description="Unique knowledge base identifier")
    tenant_id: str = Field(..., description="Tenant ID")
    name: str = Field(..., description="Knowledge base name")
    description: Optional[str] = ""
    ragflow_dataset_id: Optional[str] = ""
    visibility: Optional[str] = "tenant"
    department_id: Optional[str] = None


class KnowledgeBaseUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    ragflow_dataset_id: Optional[str] = None
    visibility: Optional[str] = None
    department_id: Optional[str] = None
    is_active: Optional[int] = None


class KnowledgeBaseResponse(BaseModel):
    kb_id: str
    tenant_id: str
    name: str
    description: str = ""
    ragflow_dataset_id: str = ""
    visibility: str = "tenant"
    department_id: Optional[str] = None
    is_active: int = 1
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DocumentCreate(BaseModel):
    doc_id: str = Field(..., description="Unique document identifier")
    kb_id: str = Field(..., description="Knowledge base ID")
    tenant_id: str = Field(..., description="Tenant ID")
    title: str = Field(..., description="Document title")
    file_type: Optional[str] = ""
    ragflow_doc_id: Optional[str] = ""


class DocumentResponse(BaseModel):
    doc_id: str
    kb_id: str
    tenant_id: str
    title: str
    file_type: str = ""
    ragflow_doc_id: str = ""
    status: str = "pending"
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class SyncRAGFlowRequest(BaseModel):
    tenant_id: str
    kb_id: str


class TestRetrievalRequest(BaseModel):
    tenant_id: str
    user_id: str
    query: str
    kb_ids: Optional[List[str]] = None
