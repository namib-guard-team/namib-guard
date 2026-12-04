from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.main import mount_cockpit


def test_site_routes_and_static_files(tmp_path):
    site = FastAPI()
    (tmp_path / "index.html").write_text("<main>Cockpit</main>", encoding="utf-8")
    (tmp_path / "asset.js").write_text("const ready = true", encoding="utf-8")
    mount_cockpit(site, str(tmp_path))
    with TestClient(site) as client:
        for route in ("/", "/missions", "/missions/1", "/detective", "/qg", "/resilience"):
            response = client.get(route)
            assert response.status_code == 200
            assert response.text == "<main>Cockpit</main>"
        assert client.get("/asset.js").text == "const ready = true"
        assert client.get("/api/v1/unknown").status_code == 404
