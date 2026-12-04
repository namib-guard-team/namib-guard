"""Configuration centrale, lue depuis les variables d'environnement (fichier .env possible)."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="NG_", env_file=".env", extra="ignore")

    app_name: str = "NAMIB GUARD API"
    database_url: str = "sqlite:///./namib_guard.db"

    # Mode démonstration : active les jetons de démo et le simulateur.
    demo_mode: bool = True
    explorer_token: str = ""
    supervisor_token: str = ""

    # Simulateur
    simulation_seed: int = 2026
    simulation_tick_seconds: float = 2.0
    simulation_autostart: bool = True

    # Météo Open-Meteo
    weather_offline: bool = False
    weather_timeout_seconds: float = 4.0
    camp_latitude: float = -24.7275
    camp_longitude: float = 15.3427

    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173"


# Jetons utilisés uniquement si demo_mode est actif et qu'aucun jeton n'est configuré.
DEMO_EXPLORER_TOKEN = "explorer-demo-token"
DEMO_SUPERVISOR_TOKEN = "supervisor-demo-token"


@lru_cache
def get_settings() -> Settings:
    return Settings()
