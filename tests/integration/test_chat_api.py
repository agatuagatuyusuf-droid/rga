"""Integration tests for the chat API.

Tests the full chat flow with mocked external services.
"""

from unittest.mock import patch, MagicMock
from app.schemas.ragflow import RAGFlowSearchResponse, RAGFlowChunk


class TestChatAPI:
    def setup_seed_data(self, client):
        """Create tenant, department, role, user, knowledge base for testing."""
        # Create tenant
        client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_001", "name": "测试企业"},
        )
        # Create department
        client.post(
            "/api/v1/admin/tenants/company_001/departments?department_id=dept_001&name=财务部"
        )
        # Create role
        client.post(
            "/api/v1/admin/tenants/company_001/roles?role_id=role_001&name=员工"
        )
        # Create user
        client.post(
            "/api/v1/admin/users",
            json={
                "user_id": "user_001",
                "tenant_id": "company_001",
                "name": "张三",
                "department_id": "dept_001",
                "role_id": "role_001",
            },
        )
        # Create knowledge base
        client.post(
            "/api/v1/admin/knowledge/bases",
            json={
                "kb_id": "kb_001",
                "tenant_id": "company_001",
                "name": "公司制度",
                "ragflow_dataset_id": "dataset_001",
                "visibility": "tenant",
            },
        )
        # Grant permission
        client.post(
            "/api/v1/admin/permissions?permission_id=perm_001"
            "&tenant_id=company_001&role_id=role_001"
            "&knowledge_base_id=kb_001&action=read&scope=all"
        )

    @patch("app.services.ragflow_client.ragflow_client.search")
    @patch("app.services.model_client.model_client.chat_completion")
    def test_chat_success(self, mock_model, mock_ragflow, client):
        """Test successful chat flow."""
        self.setup_seed_data(client)

        # Mock RAGFlow response
        mock_ragflow.return_value = RAGFlowSearchResponse(
            is_successful=True,
            results=[
                RAGFlowChunk(
                    chunk_id="chunk_001",
                    content="报销需要提交报销单和发票。",
                    document_name="报销制度.pdf",
                    page_num=3,
                    score=0.95,
                )
            ],
        )

        # Mock model response
        mock_model.return_value = {
            "content": "根据知识库，报销需要提交报销单和发票。",
            "prompt_tokens": 500,
            "completion_tokens": 50,
            "duration_ms": 2000,
        }

        response = client.post(
            "/api/v1/chat",
            json={
                "tenant_id": "company_001",
                "user_id": "user_001",
                "session_id": "session_001",
                "message": "报销流程是什么？",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert "answer" in data
        assert len(data["sources"]) > 0
        assert data["session_id"] == "session_001"
        assert data["trace_id"] is not None

    @patch("app.services.model_client.model_client.chat_completion")
    def test_chat_no_knowledge(self, mock_model, client):
        """Test chat when no knowledge is found - model should say no basis found."""
        self.setup_seed_data(client)

        mock_model.return_value = {
            "content": "知识库中没有找到明确依据。",
            "prompt_tokens": 300,
            "completion_tokens": 20,
            "duration_ms": 1000,
        }

        response = client.post(
            "/api/v1/chat",
            json={
                "tenant_id": "company_001",
                "user_id": "user_001",
                "session_id": "session_002",
                "message": "公司年假政策是什么？",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert "answer" in data

    def test_chat_invalid_tenant(self, client):
        """Test chat with non-existent tenant."""
        response = client.post(
            "/api/v1/chat",
            json={
                "tenant_id": "nonexistent",
                "user_id": "user_001",
                "session_id": "session_001",
                "message": "你好",
            },
        )
        assert response.status_code == 400

    def test_chat_invalid_user(self, client):
        """Test chat with non-existent user."""
        client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_001", "name": "测试企业"},
        )
        response = client.post(
            "/api/v1/chat",
            json={
                "tenant_id": "company_001",
                "user_id": "nonexistent",
                "session_id": "session_001",
                "message": "你好",
            },
        )
        assert response.status_code == 400

    def test_chat_without_auth(self, client):
        """Test chat without required fields."""
        response = client.post(
            "/api/v1/chat",
            json={"message": "你好"},
        )
        assert response.status_code == 422  # Validation error
