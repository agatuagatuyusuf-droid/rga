"""RAGFlow integration schema definitions."""

from pydantic import BaseModel, Field
from typing import Optional, List, Any


class RAGFlowSearchRequest(BaseModel):
    dataset_ids: List[str] = Field(..., description="List of RAGFlow dataset IDs to search")
    query: str = Field(..., description="Search query")
    top_k: int = Field(5, description="Number of results to return")
    similarity_threshold: float = Field(0.5, description="Minimum similarity threshold")


class RAGFlowChunk(BaseModel):
    chunk_id: str = ""
    content: str = ""
    dataset_id: str = ""
    document_name: str = ""
    page_num: Optional[int] = None
    score: Optional[float] = None


class RAGFlowSearchResponse(BaseModel):
    results: List[RAGFlowChunk] = []
    is_successful: bool = True
    error_message: str = ""


class RAGFlowDataset(BaseModel):
    id: str = ""
    name: str = ""
    description: str = ""
