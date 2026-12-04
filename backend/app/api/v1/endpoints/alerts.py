"""Alertes (consultation, acquittement, résolution justifiée) et SOS."""

import time

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import CurrentUser, any_user, explorer_only, supervisor_only
from app.models import Alert
from app.models.entities import utcnow
from app.repositories import AlertRepository, EventRepository, MissionRepository
from app.schemas import AlertUpdate, SOSRequest
from app.services.monitoring import alert_to_dict
from app.services.realtime import manager
from app.services.runtime import get_monitoring

router = APIRouter()

# Limitation des actions sensibles : 3 SOS maximum par minute et par utilisateur.
SOS_LIMIT = 3
SOS_WINDOW_SECONDS = 60
_sos_calls: dict[int, list[float]] = {}


def _check_sos_rate(user_id: int) -> None:
    now = time.monotonic()
    recent = [t for t in _sos_calls.get(user_id, []) if now - t < SOS_WINDOW_SECONDS]
    if len(recent) >= SOS_LIMIT:
        raise HTTPException(429, detail={"detail": "Trop de demandes SOS, une demande est déjà en cours de traitement", "code": "TOO_MANY_REQUESTS"})
    recent.append(now)
    _sos_calls[user_id] = recent


@router.get("/alerts")
def list_alerts(mission_id: int | None = None, status: str | None = None, severity: str | None = None,
                db: Session = Depends(get_db), user: CurrentUser = Depends(any_user)):
    return {"alerts": [alert_to_dict(a) for a in AlertRepository(db).list(mission_id, status, severity)]}


@router.patch("/alerts/{alert_id}")
async def update_alert(alert_id: int, body: AlertUpdate, db: Session = Depends(get_db),
                       user: CurrentUser = Depends(supervisor_only)):
    alert = AlertRepository(db).get(alert_id)
    if alert is None:
        raise HTTPException(404, detail={"detail": "Alerte introuvable", "code": "RESOURCE_NOT_FOUND"})
    if alert.status == "resolved":
        raise HTTPException(409, detail={"detail": "Alerte déjà résolue", "code": "CONFLICT"})
    if body.status == "resolved" and not (body.note and len(body.note.strip()) >= 5):
        raise HTTPException(422, detail={"detail": "Une justification d'au moins 5 caractères est obligatoire", "code": "JUSTIFICATION_REQUIRED"})
    alert.status = body.status
    alert.updated_at = utcnow()
    if body.status == "resolved":
        alert.resolution_note = body.note.strip()
    verb = "acquittée" if body.status == "acknowledged" else f"résolue ({alert.resolution_note})"
    EventRepository(db).log(alert.mission_id, "alert", f"Alerte « {alert.title} » {verb}", "supervisor")
    db.commit()
    await manager.broadcast("alerts", {"type": "alert_updated", "data": alert_to_dict(alert)})
    return {"id": alert.id, "status": alert.status, "updated": True, "alert": alert_to_dict(alert)}


@router.post("/sos", status_code=status.HTTP_201_CREATED)
async def sos(body: SOSRequest, db: Session = Depends(get_db), user: CurrentUser = Depends(explorer_only)):
    _check_sos_rate(user.user_id)
    mission = MissionRepository(db).active()
    if mission is None:
        raise HTTPException(404, detail={"detail": "Aucune mission active", "code": "RESOURCE_NOT_FOUND"})
    pos = get_monitoring().snapshot["positions"]["explorer"]
    lat = body.latitude if body.latitude is not None else pos["latitude"]
    lon = body.longitude if body.longitude is not None else pos["longitude"]
    alert = AlertRepository(db).add(Alert(
        mission_id=mission.id, code="sos", title="Demande d'aide (SOS)",
        description=f"{body.message} — position {lat:.4f}, {lon:.4f}",
        advice="Contacter l'explorateur immédiatement.", severity="critical", status="active",
        source="EXPLORATEUR", simulated=False,
    ))
    EventRepository(db).log(mission.id, "sos", f"SOS envoyé : {body.message}", "explorer")
    db.commit()  # enregistré durablement AVANT la confirmation
    await manager.broadcast("alerts", {"type": "new_alert", "data": alert_to_dict(alert)})
    return {
        "alert_id": alert.id, "status": alert.status, "severity": alert.severity,
        "message": "Demande transmise au centre de supervision (QG de démonstration)",
        "demo_notice": "Démonstration : aucun service de secours réel n'est contacté.",
    }
