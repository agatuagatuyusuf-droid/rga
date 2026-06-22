"""Integration tests for debug endpoints."""


class TestDebugAPI:
    def test_debug_config(self, client):
        response = client.get("/api/v1/debug/config")
        assert response.status_code == 200
        data = response.json()
        assert "ragflow_base_url" in data
        assert "model_name" in data
        assert "max_context_tokens" in data

    def test_ragflow_check(self, client):
        response = client.get("/api/v1/debug/ragflow-check")
        assert response.status_code == 200
        data = response.json()
        assert "config_url" in data
        assert "available" in data
