"""Integration tests for tenant admin API."""


class TestTenantAPI:
    def test_create_tenant(self, client):
        response = client.post(
            "/api/v1/admin/tenants",
            json={
                "tenant_id": "company_001",
                "name": "测试企业",
                "description": "测试用",
                "contact_email": "admin@test.com",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["tenant_id"] == "company_001"
        assert data["name"] == "测试企业"
        assert data["status"] == "active"

    def test_create_duplicate_tenant(self, client):
        client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_001", "name": "测试企业"},
        )
        response = client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_001", "name": "重复企业"},
        )
        assert response.status_code == 409

    def test_list_tenants(self, client):
        client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_001", "name": "企业A"},
        )
        client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_002", "name": "企业B"},
        )
        response = client.get("/api/v1/admin/tenants")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_get_tenant(self, client):
        client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_001", "name": "测试企业"},
        )
        response = client.get("/api/v1/admin/tenants/company_001")
        assert response.status_code == 200
        assert response.json()["tenant_id"] == "company_001"

    def test_get_nonexistent_tenant(self, client):
        response = client.get("/api/v1/admin/tenants/nonexistent")
        assert response.status_code == 404


class TestDepartmentAPI:
    def test_create_department(self, client):
        client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_001", "name": "测试企业"},
        )
        response = client.post(
            "/api/v1/admin/tenants/company_001/departments?department_id=dept_001&name=财务部"
        )
        assert response.status_code == 200
        assert response.json()["department_id"] == "dept_001"

    def test_list_departments(self, client):
        client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_001", "name": "测试企业"},
        )
        client.post(
            "/api/v1/admin/tenants/company_001/departments?department_id=dept_001&name=财务部"
        )
        response = client.get(
            "/api/v1/admin/tenants/company_001/departments"
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["name"] == "财务部"


class TestRoleAPI:
    def test_create_role(self, client):
        client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_001", "name": "测试企业"},
        )
        response = client.post(
            "/api/v1/admin/tenants/company_001/roles?role_id=role_001&name=员工"
        )
        assert response.status_code == 200
        assert response.json()["role_id"] == "role_001"

    def test_list_roles(self, client):
        client.post(
            "/api/v1/admin/tenants",
            json={"tenant_id": "company_001", "name": "测试企业"},
        )
        client.post(
            "/api/v1/admin/tenants/company_001/roles?role_id=role_001&name=员工"
        )
        response = client.get(
            "/api/v1/admin/tenants/company_001/roles"
        )
        assert response.status_code == 200
        assert len(response.json()) == 1
