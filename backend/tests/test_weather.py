import httpx

from app.core.config import get_settings
from app.services import weather


class FakeResponse:
    def raise_for_status(self):
        return None

    def json(self):
        return {
            "current": {"time": "2026-12-04T12:00", "temperature_2m": 41.2, "relative_humidity_2m": 9,
                        "wind_speed_10m": 18.0, "soil_temperature_0cm": 63.5},
            "daily": {"time": ["2026-12-04"], "temperature_2m_max": [44.0], "temperature_2m_min": [21.0], "wind_speed_10m_max": [30.0]},
        }


def test_open_meteo_parsing(monkeypatch):
    monkeypatch.setattr(get_settings(), "weather_offline", False)
    weather._cache.update(at=0.0, data=None)
    monkeypatch.setattr(weather.httpx, "get", lambda *a, **k: FakeResponse())
    data = weather.fetch_open_meteo(-24.7, 15.3)
    assert data["source"] == "open-meteo" and data["simulated"] is False
    assert data["temperature"] == 41.2 and data["forecast"][0]["max"] == 44.0
    weather._cache.update(at=0.0, data=None)


def test_open_meteo_failure_returns_none(monkeypatch):
    monkeypatch.setattr(get_settings(), "weather_offline", False)
    weather._cache.update(at=0.0, data=None)

    def boom(*a, **k):
        raise httpx.ConnectError("hors ligne")

    monkeypatch.setattr(weather.httpx, "get", boom)
    assert weather.fetch_open_meteo(-24.7, 15.3) is None
