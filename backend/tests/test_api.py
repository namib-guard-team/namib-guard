from tests.conftest import EXPLORER, SUPERVISOR


def scenario(client, name, steps=8):
    assert client.post("/api/v1/simulation/scenario", json={"scenario": name}, headers=EXPLORER).status_code == 200
    return client.post(f"/api/v1/simulation/tick?steps={steps}", headers=EXPLORER).json()


def test_authentication_required(client):
    assert client.get("/api/v1/dashboard").status_code == 401
    assert client.get("/api/v1/dashboard", headers={"Authorization": "Bearer faux"}).status_code == 401


def test_dashboard_contract(client):
    r = client.get("/api/v1/dashboard", headers=EXPLORER)
    assert r.status_code == 200
    body = r.json()
    for key in ("explorer_id", "mission_day", "health", "environment", "resources", "position", "risk", "alerts"):
        assert key in body
    assert body["simulated"] is True and body["health"]["simulated"] is True


def test_heatstroke_scenario_raises_risk_and_alert(client):
    result = scenario(client, "heatstroke", steps=12)
    assert result["risk"]["level"] in ("high", "critical")
    alerts = client.get("/api/v1/alerts?status=active", headers=SUPERVISOR).json()["alerts"]
    assert any(a["code"] == "heatstroke" for a in alerts)


def test_snake_scenario_triggers_ch2019_alert(client):
    scenario(client, "snake", steps=2)
    ch = client.get("/api/v1/devices/ch2019", headers=EXPLORER).json()
    assert ch["snake_detected"] is True and ch["message"] == "Serpent détecté près du camp"
    alerts = client.get("/api/v1/alerts", headers=EXPLORER).json()["alerts"]
    assert any(a["source"] == "CH2019" and a["severity"] == "critical" for a in alerts)


def test_immobility_scenario(client):
    result = scenario(client, "immobility", steps=14)
    assert any(f["code"] == "immobility" for f in result["risk"]["factors"])


def test_sensor_anomaly_is_flagged_not_reassuring(client):
    scenario(client, "sensor_anomaly", steps=2)
    hs = client.get("/api/v1/health-status", headers=EXPLORER).json()
    assert hs["validation_status"] in ("invalid", "unavailable")
    risk = client.get("/api/v1/risk-assessment", headers=EXPLORER).json()
    assert risk["headline"] != "Tout va bien" and risk["data_complete"] is False


def test_reset_returns_to_normal(client):
    scenario(client, "heatstroke", steps=6)
    client.post("/api/v1/simulation/reset", headers=EXPLORER)
    assert client.get("/api/v1/dashboard", headers=EXPLORER).json()["scenario"] == "normal"
    active = client.get("/api/v1/alerts?status=active", headers=SUPERVISOR).json()["alerts"]
    assert all(not a["simulated"] for a in active)


def test_alert_ack_and_resolve_rules(client):
    scenario(client, "snake", steps=2)
    alert = client.get("/api/v1/alerts", headers=SUPERVISOR).json()["alerts"][0]
    url = f"/api/v1/alerts/{alert['id']}"
    assert client.patch(url, json={"status": "acknowledged"}, headers=EXPLORER).status_code == 403
    assert client.patch(url, json={"status": "acknowledged"}, headers=SUPERVISOR).json()["status"] == "acknowledged"
    assert client.patch(url, json={"status": "resolved"}, headers=SUPERVISOR).status_code == 422
    r = client.patch(url, json={"status": "resolved", "note": "Serpent éloigné du camp"}, headers=SUPERVISOR)
    assert r.json()["alert"]["resolution_note"] == "Serpent éloigné du camp"
    assert client.patch(url, json={"status": "acknowledged"}, headers=SUPERVISOR).status_code == 409


def test_sos_only_explorer_and_persisted(client):
    assert client.post("/api/v1/sos", json={}, headers=SUPERVISOR).status_code == 403
    r = client.post("/api/v1/sos", json={"message": "J'ai besoin d'aide"}, headers=EXPLORER)
    assert r.status_code == 201
    alert_id = r.json()["alert_id"]
    alerts = client.get("/api/v1/alerts", headers=SUPERVISOR).json()["alerts"]
    assert any(a["id"] == alert_id and a["code"] == "sos" for a in alerts)
    assert "Démonstration" in r.json()["demo_notice"]


def test_exit_not_ready_until_mandatory_tasks_done(client):
    ready = client.get("/api/v1/missions/1/exit-readiness", headers=EXPLORER).json()
    assert ready["ready"] is False and ready["missing_tasks"]
    tasks = client.get("/api/v1/missions/1/tasks?checklist=exit", headers=EXPLORER).json()["tasks"]
    for t in tasks:
        if t["mandatory"]:
            assert client.patch(f"/api/v1/tasks/{t['id']}", json={"completed": True}, headers=EXPLORER).status_code == 200
    ready = client.get("/api/v1/missions/1/exit-readiness", headers=EXPLORER).json()
    assert ready["missing_tasks"] == []


def test_create_task_validation(client):
    assert client.post("/api/v1/tasks", json={"mission_id": 1, "title": "x"}, headers=EXPLORER).status_code == 422
    assert client.post("/api/v1/tasks", json={"mission_id": 99, "title": "Valide"}, headers=EXPLORER).status_code == 404
    r = client.post("/api/v1/tasks", json={"mission_id": 1, "title": "Mesurer le vent", "checklist": "scientific"}, headers=EXPLORER)
    assert r.status_code == 201 and r.json()["created_by"] == "explorer"


def test_resources_autonomy(client):
    r = client.get("/api/v1/resources", headers=EXPLORER).json()
    assert r["simulated"] is True and r["water_autonomy_hours"] > 0
    assert {i["kind"] for i in r["items"]} == {"water", "food", "energy"}


def test_weather_offline_is_explicit(client):
    r = client.get("/api/v1/weather", headers=EXPLORER).json()
    assert r["real"] is None and r["real_status"] == "unavailable"
    assert r["simulated"]["simulated"] is True


def test_data_detective_flow(client):
    run = client.post("/api/v1/data-detective/run", headers=EXPLORER).json()
    assert len(run["anomalies"]) >= 4
    anomaly = run["anomalies"][0]
    body = {"anomaly_id": anomaly["id"], "decision": "accept", "reason": "Correction cohérente"}
    assert client.post("/api/v1/validation-decisions", json=body, headers=EXPLORER).status_code == 403
    for invalid_reason in ("     ", "  non  "):
        invalid = client.post(
            "/api/v1/validation-decisions", json={**body, "reason": invalid_reason}, headers=SUPERVISOR
        )
        assert invalid.status_code == 422

    r = client.post(
        "/api/v1/validation-decisions", json={**body, "reason": f"  {body['reason']}  "}, headers=SUPERVISOR
    )
    assert r.status_code == 201
    decisions = client.get(
        f"/api/v1/validation-decisions?anomaly_id={anomaly['id']}", headers=SUPERVISOR
    ).json()["decisions"]
    assert [decision["reason"] for decision in decisions] == [body["reason"]]
    after = client.get(f"/api/v1/anomalies?run_id={run['run_id']}", headers=SUPERVISOR).json()["anomalies"]
    updated = next(a for a in after if a["id"] == anomaly["id"])
    assert updated["status"] == "accepted" and updated["original_value"] == anomaly["original_value"]


def test_robot_command_and_history(client):
    r = client.post("/api/v1/devices/qrx16/command", json={"command": "return_to_camp"}, headers=EXPLORER)
    assert r.json()["status"] == "returning"
    assert client.post("/api/v1/devices/qrx16/command", json={"command": "fly"}, headers=EXPLORER).status_code == 422
    events = client.get("/api/v1/missions/1/events", headers=SUPERVISOR).json()["events"]
    assert any(e["category"] == "robot" for e in events)


def test_lifeband_history_and_map(client):
    client.post("/api/v1/simulation/tick?steps=5", headers=EXPLORER)
    lb = client.get("/api/v1/devices/lifeband", headers=EXPLORER).json()
    assert len(lb["history"]) == 5 and lb["simulated"] is True
    m = client.get("/api/v1/map", headers=EXPLORER).json()
    assert m["route"] and m["danger_zones"] and m["simulated"] is True


def test_simulation_is_reproducible(client):
    a = client.post("/api/v1/simulation/tick?steps=3", headers=EXPLORER).json()["risk"]
    client.post("/api/v1/simulation/reset", headers=EXPLORER)
    b = client.post("/api/v1/simulation/tick?steps=3", headers=EXPLORER).json()["risk"]
    assert a["states"] == b["states"] and a["confidence"] == b["confidence"]


def test_websocket_requires_token_and_sends_snapshot(client):
    with client.websocket_connect("/ws/monitoring?token=explorer-demo-token") as ws:
        msg = ws.receive_json()
        assert msg["type"] == "monitoring_update" and msg["simulated"] is True


def test_manual_simulation_tick_updates_monitoring_websocket(client):
    with client.websocket_connect("/ws/monitoring?token=explorer-demo-token") as ws:
        previous = ws.receive_json()
        response = client.post("/api/v1/simulation/tick?steps=2", headers=EXPLORER)
        assert response.status_code == 200
        update = ws.receive_json()
        assert update["type"] == "monitoring_update"
        assert update["simulated"] is True
        assert update["data"]["tick"] == response.json()["tick"] == previous["data"]["tick"] + 2
        assert update["timestamp"] > previous["timestamp"]
