"""Service Data Detective : lance le DataValidator, enregistre les anomalies et trace les décisions."""

import uuid
from dataclasses import asdict

from sqlalchemy.orm import Session

from app.models import DataAnomaly, ValidationDecision
from app.repositories import AnomalyRepository, EventRepository, MissionRepository
from app.services.data_validator import DataValidator, Record, demo_dataset

DECISION_TO_STATUS = {"accept": "accepted", "reject": "rejected", "review": "review"}


def anomaly_to_dict(a: DataAnomaly) -> dict:
    return {
        "id": a.id, "run_id": a.run_id, "record_ref": a.record_ref, "metric": a.metric, "kind": a.kind,
        "original_value": a.original_value, "proposed_value": a.proposed_value, "proposed_action": a.proposed_action,
        "explanation": a.explanation, "status": a.status,
        "detected_at": a.detected_at.isoformat() if a.detected_at else None,
    }


def _record_dict(r: Record) -> dict:
    d = asdict(r)
    d["recorded_at"] = r.recorded_at.isoformat()
    return d


def run(db: Session, seed: int = 42) -> dict:
    records = demo_dataset(seed)
    report = DataValidator().validate(records)
    run_id = uuid.uuid4().hex[:12]
    items = [
        DataAnomaly(run_id=run_id, record_ref=f.record_ref, metric=f.metric, kind=f.kind,
                    original_value=f.original_value, proposed_value=f.proposed_value,
                    proposed_action=f.proposed_action, explanation=f.explanation)
        for f in report.findings
    ]
    repo = AnomalyRepository(db)
    repo.add_all(items)
    mission = MissionRepository(db).active()
    if mission:
        EventRepository(db).log(mission.id, "anomaly", f"Data Detective : {len(items)} anomalie(s) détectée(s)")
    db.commit()
    return {
        "run_id": run_id,
        "dataset": "LifeBand, relevés de démonstration (graine %d)" % seed,
        "before": report.before,
        "after": report.after,
        "original": [_record_dict(r) for r in records],
        "corrected": [_record_dict(r) for r in report.corrected],
        "anomalies": [anomaly_to_dict(a) for a in items],
    }


def decide(db: Session, anomaly: DataAnomaly, decision: str, reason: str, user_id: int) -> ValidationDecision:
    """La décision est tracée ; la valeur originale de l'anomalie n'est jamais effacée."""
    record = AnomalyRepository(db).add_decision(
        ValidationDecision(anomaly_id=anomaly.id, decision=decision, reason=reason, decided_by=user_id)
    )
    anomaly.status = DECISION_TO_STATUS[decision]
    mission = MissionRepository(db).active()
    if mission:
        EventRepository(db).log(mission.id, "decision", f"Anomalie {anomaly.record_ref} : {decision} ({reason})", f"user:{user_id}")
    db.commit()
    return record


def decision_to_dict(d: ValidationDecision) -> dict:
    return {
        "id": d.id, "anomaly_id": d.anomaly_id, "decision": d.decision, "reason": d.reason,
        "decided_by": d.decided_by, "decided_at": d.decided_at.isoformat() if d.decided_at else None,
    }
