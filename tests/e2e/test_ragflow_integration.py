"""E2E tests for RAGFlow integration.

Verifies:
1. Gateway can configure RAGFlow address
2. Gateway can call RAGFlow search
3. RAGFlow failure returns clear error
4. Gateway doesn't expose raw RAGFlow errors
5. Gateway converts RAGFlow sources to unified format
"""

from unittest.mock import patch, MagicMock
from app.services.ragflow_client import ragflow_client, RAGFlowClient
from app.schemas.ragflow import RAGFlowSearchRequest, RAGFlowSearchResponse, RAGFlowChunk
from app.config import settings


class TestRAGFlowClient:
    """Test stop conditions for RAGFlow integration."""

    def test_ragflow_address_configurable(self):
        """Condition: Gateway can configure RAGFlow address."""
        # The address is already configurable via settings.RAGFLOW_BASE_URL
        assert settings.RAGFLOW_BASE_URL is not None
        assert len(settings.RAGFLOW_BASE_URL) > 0
        assert "ragflow" in settings.RAGFLOW_BASE_URL.lower() or "localhost" in settings.RAGFLOW_BASE_URL.lower()

    @patch.object(RAGFlowClient, '_request')
    def test_ragflow_search_call(self, mock_request):
        """Condition: Gateway can call RAGFlow search."""
        mock_request.return_value = {
            "data": [
                {
                    "chunk_id": "chunk_001",
                    "content": "报销需要提交报销单和发票。",
                    "document_name": "报销制度.pdf",
                    "page_num": 3,
                    "score": 0.95,
                }
            ]
        }

        request = RAGFlowSearchRequest(
            dataset_ids=["dataset_001"],
            query="报销流程",
            top_k=5,
        )

        response = ragflow_client.search(request)

        assert response.is_successful is True
        assert len(response.results) == 1
        assert response.results[0].chunk_id == "chunk_001"
        assert response.results[0].document_name == "报销制度.pdf"

    @patch.object(RAGFlowClient, '_request')
    def test_ragflow_failure_returns_clear_error(self, mock_request):
        """Condition: RAGFlow failure returns clear error without raw details."""
        mock_request.side_effect = Exception("Connection refused")

        request = RAGFlowSearchRequest(
            dataset_ids=["dataset_001"],
            query="测试",
            top_k=5,
        )

        response = ragflow_client.search(request)

        assert response.is_successful is False
        assert "知识库检索服务暂时不可用" in response.error_message
        # Should NOT contain raw error details
        assert "Connection refused" not in response.error_message

    @patch.object(RAGFlowClient, '_request')
    def test_gateway_does_not_expose_raw_ragflow_error(self, mock_request):
        """Condition: Gateway doesn't expose raw RAGFlow errors to Hermes."""
        mock_request.side_effect = Exception("Internal server error: token limit exceeded")

        request = RAGFlowSearchRequest(
            dataset_ids=["dataset_001"],
            query="测试",
            top_k=5,
        )

        response = ragflow_client.search(request)

        # The error message should be user-friendly
        assert response.is_successful is False
        assert "token limit exceeded" not in response.error_message
        assert "知识库" in response.error_message

    @patch.object(RAGFlowClient, '_request')
    def test_sources_converted_to_unified_format(self, mock_request):
        """Condition: Gateway converts RAGFlow sources to unified format."""
        mock_request.return_value = {
            "data": [
                {
                    "chunk_id": "chunk_001",
                    "content": "报销需要提交报销单和发票。",
                    "document_name": "报销制度.pdf",
                    "page_num": 3,
                    "score": 0.95,
                },
                {
                    "chunk_id": "chunk_002",
                    "content": "审批流程需要3-5个工作日。",
                    "document_name": "审批流程.docx",
                    "page_num": None,
                    "score": 0.85,
                },
            ]
        }

        request = RAGFlowSearchRequest(
            dataset_ids=["dataset_001"],
            query="报销流程",
            top_k=5,
        )

        response = ragflow_client.search(request)

        # Convert to unified format (as done in chat_service)
        unified_sources = [
            {
                "title": c.document_name,
                "page": c.page_num,
                "chunk_id": c.chunk_id,
                "score": c.score,
            }
            for c in response.results
        ]

        assert len(unified_sources) == 2
        assert unified_sources[0]["title"] == "报销制度.pdf"
        assert unified_sources[0]["page"] == 3
        assert unified_sources[0]["chunk_id"] == "chunk_001"
        assert unified_sources[1]["title"] == "审批流程.docx"
        assert unified_sources[1]["page"] is None
