"""Pilotage des scénarios de démonstration (toujours signalés comme simulation)."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.ws import monitoring_message
from app.core.database import get_db
from app.core.security import CurrentUser, any_user
from app.schemas import ScenarioRequest
from app.services.realtime import manager
from app.services.runtime import get_monitoring
from app.services.simulator import SCENARIOS

router = APIRouter()


@router.get("/simulation/scenarios")
def scenarios(user: CurrentUser = Depends(any_user)):
    current = get_monitoring().snapshot["scenario"]
    return {"current": current, "scenarios": [
        {"key": k, "label": v["label"], "description": v["description"]} for k, v in SCENARIOS.items()
    ]}


@router.post("/simulation/scenario")
async def set_scenario(body: ScenarioRequest, db: Session = Depends(get_db), user: CurrentUser = Depends(any_user)):
    mon = get_monitoring()
    mon.set_scenario(db, body.scenario, user.role.value)
    return {"scenario": body.scenario, "label": SCENARIOS[body.scenario]["label"], "simulated": True}


@router.post("/simulation/tick")
async def tick(steps: int = 1, db: Session = Depends(get_db), user: CurrentUser = Depends(any_user)):
    """Avance manuellement la simulation (utile pour les tests et la démonstration accélérée)."""
    mon = get_monitoring()
    created = []
    for _ in range(max(1, min(steps, 30))):
        created += mon.tick(db)
    await manager.broadcast("monitoring", monitoring_message(mon))
    for alert in created:
        await manager.broadcast("alerts", {"type": "new_alert", "data": alert})
    return {"tick": mon.snapshot["tick"], "new_alerts": created, "risk": mon.decision_dict()}


@router.post("/simulation/reset")
async def reset(db: Session = Depends(get_db), user: CurrentUser = Depends(any_user)):
    get_monitoring().reset(db, user.role.value)
    return {"scenario": "normal", "message": "Retour à l'état normal", "simulated": True}
