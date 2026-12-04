"""Cockpit : tableau de bord, santé, météo, position, risque, carte."""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import CurrentUser, any_user
from app.repositories import AlertRepository, MissionRepository
from app.services.monitoring import alert_to_dict
from app.services.runtime import get_monitoring
from app.services.simulator import DANGER_ZONES, POINTS_OF_INTEREST, ROUTE
from app.services.weather import fetch_open_meteo

router = APIRouter()


def _active_mission(db: Session):
    mission = MissionRepository(db).active()
    if mission is None:
        raise HTTPException(404, detail={"detail": "Aucune mission active", "code": "RESOURCE_NOT_FOUND"})
    return mission


@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db), user: CurrentUser = Depends(any_user)):
    mon = get_monitoring()
    snap, decision = mon.snapshot, mon.decision
    mission = _active_mission(db)
    open_alerts = [alert_to_dict(a) for a in AlertRepository(db).list(mission_id=mission.id) if a.status != "resolved"]
    return {
        "explorer_id": mission.explorer_id,
        "mission": {"id": mission.id, "name": mission.name, "region": mission.region, "day": mission.day, "total_days": mission.total_days},
        "mission_day": mission.day,
        "simulated": True,
        "scenario": snap["scenario"],
        "scenario_label": snap["scenario_label"],
        "updated_at": snap["timestamp"],
        "health": {**snap["health"], "states": {k: decision.states.get(k) for k in ("heart_rate", "body_temperature", "activity")}, "simulated": True},
        "environment": {**snap["environment"], "simulated": True},
        "resources": snap["resources"],
        "position": snap["positions"]["explorer"],
        "positions": snap["positions"],
        "devices": snap["devices"],
        "risk": mon.decision_dict(),
        "alerts": open_alerts,
    }


@router.get("/health-status")
def health_status(explorer_id: int = 1, user: CurrentUser = Depends(any_user)):
    mon = get_monitoring()
    h = mon.snapshot["health"]
    states = mon.decision.states
    status = "normal"
    if any(states.get(m) == "invalid" for m in ("heart_rate", "body_temperature")):
        status = "invalid"
    elif any(states.get(m) == "unavailable" for m in ("heart_rate", "body_temperature")):
        status = "unavailable"
    return {
        "explorer_id": explorer_id,
        **h,
        "states": {m: states.get(m) for m in ("heart_rate", "body_temperature", "activity", "immobile_minutes")},
        "recorded_at": mon.snapshot["timestamp"],
        "simulated": True,
        "validation_status": status,
        "disclaimer": "Simulation de démonstration : ce n'est pas un diagnostic médical.",
    }


@router.get("/weather")
async def weather(user: CurrentUser = Depends(any_user)):
    s = get_settings()
    real = await run_in_threadpool(fetch_open_meteo, s.camp_latitude, s.camp_longitude)
    env = get_monitoring().snapshot["environment"]
    return {
        "real": real,
        "real_status": "available" if real else "unavailable",
        "real_message": None if real else "Météo réelle indisponible (pas de connexion à Open-Meteo). Le danger n'est pas écarté.",
        "simulated": {**env, "source": "simulation", "simulated": True, "updated_at": get_monitoring().snapshot["timestamp"]},
    }


@router.get("/position")
def position(user: CurrentUser = Depends(any_user)):
    snap = get_monitoring().snapshot
    return {**snap["positions"]["explorer"], "recorded_at": snap["timestamp"], "source": "simulation", "simulated": True}


@router.get("/risk-assessment")
def risk_assessment(user: CurrentUser = Depends(any_user)):
    return get_monitoring().decision_dict()


@router.get("/map")
def map_data(user: CurrentUser = Depends(any_user)):
    snap = get_monitoring().snapshot
    return {
        "simulated": True,
        "camp": snap["positions"]["camp"],
        "explorer": snap["positions"]["explorer"],
        "qrx16": snap["positions"]["qrx16"],
        "route": [{"latitude": lat, "longitude": lon} for lat, lon in ROUTE],
        "danger_zones": DANGER_ZONES,
        "points_of_interest": POINTS_OF_INTEREST,
    }
