import runpy
from pathlib import Path

from fastapi.testclient import TestClient


def test_cockpit_is_served_alongside_api(monkeypatch, tmp_path):
    html = '<!doctype html><div id="root"></div>'
    (tmp_path / "index.html").write_text(html, encoding="utf-8")
    monkeypatch.setenv("NG_SITE_DIR", str(tmp_path))

    # Exécute la configuration de montage sans recharger l’application des autres tests.
    entrypoint = Path(__file__).resolve().parents[1] / "app" / "main.py"
    cockpit_app = runpy.run_path(str(entrypoint))["app"]

    with TestClient(cockpit_app) as client:
        cockpit = client.get("/")
        assert cockpit.status_code == 200
        assert cockpit.headers["content-type"].startswith("text/html")
        assert cockpit.text == html

        health = client.get("/api/v1/health")
        assert health.status_code == 200
        assert health.json()["database"] == "connected"
