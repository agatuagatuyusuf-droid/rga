"""RAGFlow API client for knowledge base retrieval.

Integrates with RAGFlow's REST API for document indexing and search.
All RAGFlow calls go through this module; Hermes never calls RAGFlow directly.
"""

import json
import time
from typing import List, Optional
import httpx
from app.config import settings
from app.schemas.ragflow import RAGFlowSearchRequest, RAGFlowSearchResponse, RAGFlowChunk
from app.utils.logger import logger


class RAGFlowClient:
    """Client for communicating with RAGFlow API."""

    def __init__(self):
        self.base_url = settings.RAGFLOW_BASE_URL.rstrip("/")
        self.api_key = settings.RAGFLOW_API_KEY
        self.client = httpx.Client(timeout=30.0)
        self._headers = {
            "Content-Type": "application/json",
        }
        if self.api_key:
            self._headers["Authorization"] = f"Bearer {self.api_key}"

    def _request(self, method: str, path: str, **kwargs) -> dict:
        """Make an HTTP request to RAGFlow API."""
        url = f"{self.base_url}{path}"
        headers = {**self._headers, **kwargs.pop("headers", {})}

        try:
            response = self.client.request(method, url, headers=headers, **kwargs)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            logger.error("RAGFlow HTTP error", extra={
                "path": path,
                "status_code": e.response.status_code,
                "response_text": e.response.text[:500],
            })
            raise
        except httpx.TimeoutException as e:
            logger.error("RAGFlow timeout", extra={"path": path})
            raise
        except Exception as e:
            logger.error("RAGFlow request failed", extra={
                "path": path,
                "error": str(e),
            })
            raise

    def search(self, request: RAGFlowSearchRequest) -> RAGFlowSearchResponse:
        """Search RAGFlow datasets for relevant chunks.

        This uses RAGFlow's retrieval API. The exact endpoint may vary
        based on RAGFlow version. Adjust path as needed.
        """
        start_time = time.time()
        response = RAGFlowSearchResponse()

        try:
            payload = {
                "question": request.query,
                "dataset_ids": request.dataset_ids,
                "top_k": request.top_k,
                "similarity_threshold": request.similarity_threshold,
            }

            result = self._request("POST", "/api/v1/retrieval", json=payload)

            # Parse RAGFlow response format
            # RAGFlow returns chunks in various formats; handle common cases
            chunks = result.get("data", result.get("chunks", result.get("results", [])))
            if isinstance(chunks, list):
                for chunk in chunks:
                    if isinstance(chunk, dict):
                        rag_chunk = RAGFlowChunk(
                            chunk_id=chunk.get("chunk_id", chunk.get("id", "")),
                            content=chunk.get("content", chunk.get("text", "")),
                            dataset_id=chunk.get("dataset_id", chunk.get("kb_id", "")),
                            document_name=chunk.get("document_name", chunk.get("doc_name", "")),
                            page_num=chunk.get("page_num"),
                            score=chunk.get("score", chunk.get("similarity")),
                        )
                        response.results.append(rag_chunk)

            response.is_successful = True
            logger.info("RAGFlow search completed", extra={
                "query": request.query[:100],
                "results_count": len(response.results),
                "duration_ms": int((time.time() - start_time) * 1000),
            })

        except Exception as e:
            response.is_successful = False
            response.error_message = "知识库检索服务暂时不可用，请稍后再试。"
            logger.error("RAGFlow search failed", extra={
                "query": request.query[:100],
                "error": str(e),
                "duration_ms": int((time.time() - start_time) * 1000),
            })

        return response

    def list_datasets(self) -> List[dict]:
        """List available datasets in RAGFlow."""
        try:
            result = self._request("GET", "/api/v1/datasets")
            return result.get("data", result.get("datasets", []))
        except Exception as e:
            logger.error("Failed to list RAGFlow datasets", extra={"error": str(e)})
            return []

    def is_available(self) -> bool:
        """Check if RAGFlow is reachable."""
        try:
            self._request("GET", "/api/v1/health")
            return True
        except Exception:
            return False


# Singleton
ragflow_client = RAGFlowClient()
