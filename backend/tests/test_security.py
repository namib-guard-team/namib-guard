"""NG-048 : vérification de la sécurité et des rôles (matrice des permissions du contrat NG-008)."""

import pytest

from tests.conftest import EXPLORER, SUPERVISOR

READ_ROUTES = [
    "/api/v1/dashboard", "/api/v1/health-status", "/api/v1/resources", "/api/v1/equipment",
    "/api/v1/weather", "/api/v1/position", "/api/v1/risk-assessment", "/api/v1/alerts",
    "/api/v1/missions", "/api/v1/missions/1", "/api/v1/missions/1/checklists", "/api/v1/anomalies",
    "/api/v1/devices", "/api/v1/map",
]


@pytest.mark.parametrize("route", READ_ROUTES)
def test_read_routes_require_token(client, route):
    assert client.get(route).status_code == 401


@pytest.mark.parametrize("route", READ_ROUTES)
@pytest.mark.parametrize("headers", [EXPLORER, SUPERVISOR])
def test_read_routes_open_to_both_roles(client, route, headers):
    assert client.get(route, headers=headers).status_code == 200


def test_public_health_route(client):
    assert client.get("/api/v1/health").status_code == 200


def test_wrong_scheme_and_wrong_token_rejected(client):
    assert client.get("/api/v1/dashboard", headers={"Authorization": "Basic explorer-demo-token"}).status_code == 401
    assert client.get("/api/v1/dashboard", headers={"Authorization": "Bearer explorer-demo-tokenX"}).status_code == 401


def test_explorer_cannot_ack_resolve_or_validate(client):
    client.post("/api/v1/sos", json={}, headers=EXPLORER)
    run = client.post("/api/v1/data-detective/run", headers=EXPLORER).json()
    assert client.patch("/api/v1/alerts/1", json={"status": "acknowledged"}, headers=EXPLORER).status_code == 403
    assert client.patch("/api/v1/alerts/1", json={"status": "resolved", "note": "test test"}, headers=EXPLORER).status_code == 403
    body = {"anomaly_id": run["anomalies"][0]["id"], "decision": "accept", "reason": "Essai interdit"}
    assert client.post("/api/v1/validation-decisions", json=body, headers=EXPLORER).status_code == 403


def test_supervisor_cannot_send_sos(client):
    assert client.post("/api/v1/sos", json={}, headers=SUPERVISOR).status_code == 403


def test_sos_rate_limited(client):
    codes = [client.post("/api/v1/sos", json={}, headers=EXPLORER).status_code for _ in range(4)]
    assert codes == [201, 201, 201, 429]


@pytest.mark.parametrize("payload", [
    {"mission_id": 1, "title": "<b>x</b>" * 60},  # trop long
    {"mission_id": 0, "title": "Titre valide"},
    {"mission_id": 1, "title": "Titre valide", "checklist": "inconnue"},
    {"mission_id": "1; DROP TABLE tasks", "title": "Titre valide"},
])
def test_task_input_validation(client, payload):
    assert client.post("/api/v1/tasks", json=payload, headers=EXPLORER).status_code == 422


def test_sos_coordinates_validated(client):
    assert client.post("/api/v1/sos", json={"latitude": 200}, headers=EXPLORER).status_code == 422


def test_websocket_rejects_missing_token(client):
    from starlette.websockets import WebSocketDisconnect

    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/ws/alerts") as ws:
            ws.receive_text()


def test_demo_tokens_disabled_outside_demo_mode(client, monkeypatch):
    from app.core.config import get_settings

    monkeypatch.setattr(get_settings(), "demo_mode", False)
    assert client.get("/api/v1/dashboard", headers=EXPLORER).status_code == 401
