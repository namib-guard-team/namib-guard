"""Instance unique du service de surveillance (simulateur partagé par toute l'API)."""

from app.core.config import get_settings
from app.services.monitoring import MonitoringService
from app.services.simulator import Simulator

_monitoring: MonitoringService | None = None


def get_monitoring() -> MonitoringService:
    global _monitoring
    if _monitoring is None:
        _monitoring = MonitoringService(Simulator(seed=get_settings().simulation_seed))
    return _monitoring


def reset_monitoring(seed: int | None = None) -> MonitoringService:
    global _monitoring
    _monitoring = MonitoringService(Simulator(seed=seed if seed is not None else get_settings().simulation_seed))
    return _monitoring
