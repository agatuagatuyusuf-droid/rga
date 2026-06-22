"""Integration tests for knowledge base admin API."""


class TestKnowledgeBaseAPI:
    def test_create_kb(self, client):
        client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_001", "name": "测试企业"},
        )
        response = client.post(
            "/api/v1/admin/knowledge/bases",
            json={
                "kb_id": "kb_001",
                "tenant_id": "company_001",
                "name": "公司制度",
                "ragflow_dataset_id": "dataset_001",
                "visibility": "tenant",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["kb_id"] == "kb_001"
        assert data["ragflow_dataset_id"] == "dataset_001"

    def test_create_duplicate_kb(self, client):
        client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_001", "name": "测试企业"},
        )
        client.post(
            "/api/v1/admin/knowledge/bases",
            json={"kb_id": "kb_001", "tenant_id": "company_001", "name": "公司制度"},
        )
        response = client.post(
            "/api/v1/admin/knowledge/bases",
            json={"kb_id": "kb_001", "tenant_id": "company_001", "name": "重复"},
        )
        assert response.status_code == 409

    def test_list_kbs(self, client):
        client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_001", "name": "测试企业"},
        )
        client.post(
            "/api/v1/admin/knowledge/bases",
            json={"kb_id": "kb_001", "tenant_id": "company_001", "name": "制度库"},
        )
        client.post(
            "/api/v1/admin/knowledge/bases",
            json={"kb_id": "kb_002", "tenant_id": "company_001", "name": "产品库"},
        )
        response = client.get(
            "/api/v1/admin/knowledge/bases?tenant_id=company_001"
        )
        assert response.status_code == 200
        assert len(response.json()) == 2

    def test_tenant_isolation_kb(self, client):
        """Test that different tenants don't see each other's KBs (stop condition 14)."""
        client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_001", "name": "企业A"},
        )
        client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_002", "name": "企业B"},
        )
        client.post(
            "/api/v1/admin/knowledge/bases",
            json={"kb_id": "kb_001", "tenant_id": "company_001", "name": "A的制度库"},
        )
        client.post(
            "/api/v1/admin/knowledge/bases",
            json={"kb_id": "kb_002", "tenant_id": "company_002", "name": "B的制度库"},
        )

        resp_a = client.get("/api/v1/admin/knowledge/bases?tenant_id=company_001")
        assert len(resp_a.json()) == 1
        assert resp_a.json()[0]["kb_id"] == "kb_001"

        resp_b = client.get("/api/v1/admin/knowledge/bases?tenant_id=company_002")
        assert len(resp_b.json()) == 1
        assert resp_b.json()[0]["kb_id"] == "kb_002"

    def test_create_document(self, client):
        client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_001", "name": "测试企业"},
        )
        client.post(
            "/api/v1/admin/knowledge/bases",
            json={"kb_id": "kb_001", "tenant_id": "company_001", "name": "制度库"},
        )
        response = client.post(
            "/api/v1/admin/knowledge/documents",
            json={
                "doc_id": "doc_001",
                "kb_id": "kb_001",
                "tenant_id": "company_001",
                "title": "报销制度.pdf",
                "file_type": "pdf",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["doc_id"] == "doc_001"
        assert data["status"] == "pending"

    def test_list_documents(self, client):
        client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_001", "name": "测试企业"},
        )
        client.post(
            "/api/v1/admin/knowledge/bases",
            json={"kb_id": "kb_001", "tenant_id": "company_001", "name": "制度库"},
        )
        client.post(
            "/api/v1/admin/knowledge/documents",
            json={
                "doc_id": "doc_001",
                "kb_id": "kb_001",
                "tenant_id": "company_001",
                "title": "制度1.pdf",
            },
        )
        response = client.get(
            "/api/v1/admin/knowledge/documents?kb_id=kb_001"
        )
        assert response.status_code == 200
        assert len(response.json()) == 1
