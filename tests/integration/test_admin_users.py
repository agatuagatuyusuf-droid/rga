"""Integration tests for user admin API."""


class TestUserAPI:
    def setup_tenant(self, client):
        client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_001", "name": "测试企业"},
        )
        client.post(
            "/api/v1/admin/tenants/company_001/departments?department_id=dept_001&name=财务部"
        )
        client.post(
            "/api/v1/admin/tenants/company_001/roles?role_id=role_001&name=员工"
        )

    def test_create_user(self, client):
        self.setup_tenant(client)
        response = client.post(
            "/api/v1/admin/users",
            json={
                "user_id": "user_001",
                "tenant_id": "company_001",
                "name": "张三",
                "department_id": "dept_001",
                "role_id": "role_001",
                "email": "zhang@test.com",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["user_id"] == "user_001"
        assert data["name"] == "张三"
        assert data["tenant_id"] == "company_001"

    def test_create_duplicate_user(self, client):
        self.setup_tenant(client)
        client.post(
            "/api/v1/admin/users",
            json={"user_id": "user_001", "tenant_id": "company_001", "name": "张三"},
        )
        response = client.post(
            "/api/v1/admin/users",
            json={"user_id": "user_001", "tenant_id": "company_001", "name": "李四"},
        )
        assert response.status_code == 409

    def test_list_users_by_tenant(self, client):
        self.setup_tenant(client)
        client.post(
            "/api/v1/admin/users",
            json={"user_id": "user_001", "tenant_id": "company_001", "name": "张三"},
        )
        client.post(
            "/api/v1/admin/users",
            json={"user_id": "user_002", "tenant_id": "company_001", "name": "李四"},
        )
        response = client.get(
            "/api/v1/admin/users?tenant_id=company_001"
        )
        assert response.status_code == 200
        assert len(response.json()) == 2

    def test_tenant_isolation_users(self, client):
        """Test that different tenants don't see each other's users (stop condition 14)."""
        client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_001", "name": "企业A"},
        )
        client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_002", "name": "企业B"},
        )
        client.post(
            "/api/v1/admin/users",
            json={"user_id": "u001", "tenant_id": "company_001", "name": "张三"},
        )
        client.post(
            "/api/v1/admin/users",
            json={"user_id": "u002", "tenant_id": "company_002", "name": "李四"},
        )

        # Tenant A should only see their user
        resp_a = client.get("/api/v1/admin/users?tenant_id=company_001")
        assert len(resp_a.json()) == 1
        assert resp_a.json()[0]["user_id"] == "u001"

        # Tenant B should only see their user
        resp_b = client.get("/api/v1/admin/users?tenant_id=company_002")
        assert len(resp_b.json()) == 1
        assert resp_b.json()[0]["user_id"] == "u002"


class TestPermissionAPI:
    def test_create_permission(self, client):
        client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_001", "name": "测试企业"},
        )
        response = client.post(
            "/api/v1/admin/permissions?permission_id=perm_001"
            "&tenant_id=company_001&role_id=role_001"
            "&knowledge_base_id=kb_001&action=read&scope=all"
        )
        assert response.status_code == 200
        data = response.json()
        assert data["permission_id"] == "perm_001"
        assert data["scope"] == "all"
