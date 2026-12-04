"""Météo réelle via Open-Meteo (sans clé), avec cache et repli explicite."""

import time
from datetime import datetime, timezone

import httpx

from app.core.config import get_settings

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
_CACHE_SECONDS = 600
_cache: dict = {"at": 0.0, "data": None}


def fetch_open_meteo(latitude: float, longitude: float) -> dict | None:
    """Retourne la météo réelle, ou None si le service est inaccessible (jamais de valeur inventée)."""
    settings = get_settings()
    if settings.weather_offline:
        return None
    if _cache["data"] and time.time() - _cache["at"] < _CACHE_SECONDS:
        return _cache["data"]
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,soil_temperature_0cm",
        "daily": "temperature_2m_max,temperature_2m_min,wind_speed_10m_max",
        "forecast_days": 3,
        "timezone": "Africa/Windhoek",
    }
    try:
        resp = httpx.get(OPEN_METEO_URL, params=params, timeout=settings.weather_timeout_seconds)
        resp.raise_for_status()
        raw = resp.json()
    except (httpx.HTTPError, ValueError):
        return None
    current = raw.get("current", {})
    daily = raw.get("daily", {})
    data = {
        "source": "open-meteo",
        "simulated": False,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "observed_at": current.get("time"),
        "temperature": current.get("temperature_2m"),
        "ground_temperature": current.get("soil_temperature_0cm"),
        "humidity": current.get("relative_humidity_2m"),
        "wind_speed": current.get("wind_speed_10m"),
        "forecast": [
            {"date": d, "max": mx, "min": mn, "wind_max": w}
            for d, mx, mn, w in zip(
                daily.get("time", []),
                daily.get("temperature_2m_max", []),
                daily.get("temperature_2m_min", []),
                daily.get("wind_speed_10m_max", []),
            )
        ],
    }
    _cache.update(at=time.time(), data=data)
    return data
