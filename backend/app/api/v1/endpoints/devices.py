"""Jumeaux numériques : LifeBand, robot QrX16, capteur CH2019."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import CurrentUser, any_user
from app.repositories import EventRepository, MissionRepository
from app.schemas import RobotCommand
from app.services.decision_engine import PLAUSIBLE_RANGES
from app.services.runtime import get_monitoring

router = APIRouter()

LIFEBAND_THRESHOLDS = {
    "heart_rate": {"warning": 115, "high": 130, "critical": 160, "unit": "bpm", "label": "Fréquence cardiaque"},
    "body_temperature": {"warning": 37.8, "high": 38.5, "critical": 39.5, "unit": "°C", "label": "Température corporelle"},
    "activity": {"warning": None, "high": None, "critical": None, "unit": "%", "label": "Activité"},
}


@router.get("/devices")
def devices(user: CurrentUser = Depends(any_user)):
    d = get_monitoring().snapshot["devices"]
    return {"devices": [
        {"code": "LIFEBAND", "name": "LifeBand", "kind": "Bracelet connecté", **d["lifeband"]},
        {"code": "QRX16", "name": "Robot QrX16", "kind": "Robot 4x4", **d["qrx16"]},
        {"code": "CH2019", "name": "Capteur CH2019", "kind": "Capteur périmétrique", **d["ch2019"]},
    ]}


@router.get("/devices/lifeband")
def lifeband(user: CurrentUser = Depends(any_user)):
    mon = get_monitoring()
    return {
        "name": "LifeBand",
        "description": "Bracelet porté au poignet : il mesure le cœur, la température du corps et les mouvements.",
        "purpose": "Repérer tôt un coup de chaleur, un effort excessif ou une immobilité anormale, et prévenir le QG.",
        "simulated": True,
        "status": mon.snapshot["devices"]["lifeband"]["status"],
        "thresholds": LIFEBAND_THRESHOLDS,
        "plausible_ranges": {k: PLAUSIBLE_RANGES[k] for k in ("heart_rate", "body_temperature", "activity")},
        "current": {**mon.snapshot["health"], "states": mon.decision.states},
        "history": list(mon.simulator.history),
        "updated_at": mon.snapshot["timestamp"],
    }


@router.get("/devices/qrx16")
def qrx16(user: CurrentUser = Depends(any_user)):
    snap = get_monitoring().snapshot
    robot = snap["devices"]["qrx16"]
    labels = {"following": "Suit l'explorateur", "stopped": "À l'arrêt", "returning": "Retour au camp", "at_camp": "Au camp, en charge"}
    return {
        "name": "Robot QrX16", "simulated": True, **robot, "status_label": labels.get(robot["status"], robot["status"]),
        "available": robot["battery_percent"] > 15, "position": snap["positions"]["qrx16"],
        "missions": ["Transporter l'eau et le matériel", "Ramener l'explorateur au camp", "Relais radio"],
    }


@router.post("/devices/qrx16/command")
def qrx16_command(body: RobotCommand, db: Session = Depends(get_db), user: CurrentUser = Depends(any_user)):
    mon = get_monitoring()
    try:
        new_status = mon.simulator.qrx16_command(body.command)
    except ValueError as exc:
        raise HTTPException(409, detail={"detail": str(exc), "code": "CONFLICT"}) from exc
    mon.snapshot = mon.simulator.snapshot()
    mission = MissionRepository(db).active()
    if mission:
        EventRepository(db).log(mission.id, "robot", f"Commande QrX16 : {body.command} (simulation)", user.role.value)
        db.commit()
    return {"status": new_status, "simulated": True, "message": "Commande envoyée au robot (simulation)"}


@router.get("/devices/ch2019")
def ch2019(user: CurrentUser = Depends(any_user)):
    c = get_monitoring().snapshot["devices"]["ch2019"]
    return {
        "name": "Capteur CH2019",
        "description": "Petit robot qui surveille le camp et signale les présences suspectes, notamment les serpents.",
        **c,
        "message": "Serpent détecté près du camp" if c["snake_detected"] else "Aucun serpent détecté",
    }
