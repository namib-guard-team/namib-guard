"""Data Detective : contrôle qualité des données et décisions tracées."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import CurrentUser, any_user, supervisor_only
from app.repositories import AnomalyRepository
from app.schemas import ValidationDecisionCreate
from app.services import data_detective

router = APIRouter()


@router.post("/data-detective/run", status_code=status.HTTP_201_CREATED)
def run_detective(seed: int = 42, db: Session = Depends(get_db), user: CurrentUser = Depends(any_user)):
    return data_detective.run(db, seed)


@router.get("/anomalies")
def anomalies(run_id: str | None = None, status: str | None = None,
              db: Session = Depends(get_db), user: CurrentUser = Depends(any_user)):
    return {"anomalies": [data_detective.anomaly_to_dict(a) for a in AnomalyRepository(db).list(run_id, status)]}


@router.post("/validation-decisions", status_code=status.HTTP_201_CREATED)
def create_decision(body: ValidationDecisionCreate, db: Session = Depends(get_db), user: CurrentUser = Depends(supervisor_only)):
    anomaly = AnomalyRepository(db).get(body.anomaly_id)
    if anomaly is None:
        raise HTTPException(404, detail={"detail": "Anomalie introuvable", "code": "RESOURCE_NOT_FOUND"})
    decision = data_detective.decide(db, anomaly, body.decision, body.reason.strip(), user.user_id)
    return data_detective.decision_to_dict(decision)


@router.get("/validation-decisions")
def list_decisions(anomaly_id: int | None = None, db: Session = Depends(get_db), user: CurrentUser = Depends(any_user)):
    return {"decisions": [data_detective.decision_to_dict(d) for d in AnomalyRepository(db).decisions(anomaly_id)]}
