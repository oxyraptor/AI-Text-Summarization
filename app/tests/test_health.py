"""
app/tests/test_health.py
Tests for GET /health endpoint.
"""


def test_health_returns_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "model_loaded" in data
    assert "version" in data


def test_health_model_name_present(client):
    response = client.get("/health")
    data = response.json()
    assert "model_name" in data
    assert isinstance(data["model_name"], str)
