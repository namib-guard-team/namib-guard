from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint_returns_success():
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "namib-guard-api",
    }


def test_root_endpoint_returns_api_information():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["service"] == "NAMIB GUARD API"
    assert response.json()["documentation"] == "/docs"
