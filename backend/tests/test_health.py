def test_health_endpoint_returns_success(client):
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    # Contrat NG-008 : la santé du service indique aussi l'état de la base.
    assert response.json() == {
        "status": "ok",
        "service": "namib-guard-api",
        "database": "connected",
    }


def test_root_endpoint_returns_api_information(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["service"] == "NAMIB GUARD API"
    assert response.json()["documentation"] == "/docs"
