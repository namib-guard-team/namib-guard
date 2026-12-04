import os

# Configuration de test : base en mémoire, pas de réseau, pas de boucle automatique.
os.environ["NG_DATABASE_URL"] = "sqlite://"
os.environ["NG_WEATHER_OFFLINE"] = "true"
os.environ["NG_SIMULATION_AUTOSTART"] = "false"
os.environ["NG_DEMO_MODE"] = "true"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.api.v1.endpoints import alerts as alerts_endpoint  # noqa: E402
from app.core import database  # noqa: E402
from app.main import app  # noqa: E402
from app.services.runtime import reset_monitoring  # noqa: E402

EXPLORER = {"Authorization": "Bearer explorer-demo-token"}
SUPERVISOR = {"Authorization": "Bearer supervisor-demo-token"}


@pytest.fixture()
def client():
    database.Base.metadata.drop_all(bind=database.engine)
    reset_monitoring(seed=2026)
    alerts_endpoint._sos_calls.clear()
    with TestClient(app) as c:
        yield c
