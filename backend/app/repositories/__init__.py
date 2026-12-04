"""Accès aux données. Aucune règle métier ici, uniquement des lectures et écritures."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    Alert,
    DataAnomaly,
    Equipment,
    HealthStatus,
    Mission,
    MissionEvent,
    Position,
    Resource,
    RiskAssessment,
    SensorReading,
    Task,
    ValidationDecision,
    WeatherReading,
)
from app.models.entities import utcnow


class MissionRepository:
    def __init__(self, db: Session):
        self.db = db

    def list(self) -> list[Mission]:
        return list(self.db.scalars(select(Mission).order_by(Mission.id)))

    def get(self, mission_id: int) -> Mission | None:
        return self.db.get(Mission, mission_id)

    def active(self) -> Mission | None:
        return self.db.scalars(select(Mission).where(Mission.status == "active").order_by(Mission.id)).first()


class TaskRepository:
    def __init__(self, db: Session):
        self.db = db

    def for_mission(self, mission_id: int, checklist: str | None = None) -> list[Task]:
        q = select(Task).where(Task.mission_id == mission_id)
        if checklist:
            q = q.where(Task.checklist == checklist)
        return list(self.db.scalars(q.order_by(Task.id)))

    def get(self, task_id: int) -> Task | None:
        return self.db.get(Task, task_id)

    def add(self, task: Task) -> Task:
        self.db.add(task)
        self.db.flush()
        return task


class ResourceRepository:
    def __init__(self, db: Session):
        self.db = db

    def for_mission(self, mission_id: int) -> list[Resource]:
        return list(self.db.scalars(select(Resource).where(Resource.mission_id == mission_id).order_by(Resource.id)))

    def by_kind(self, mission_id: int, kind: str) -> Resource | None:
        return self.db.scalars(select(Resource).where(Resource.mission_id == mission_id, Resource.kind == kind)).first()


class EquipmentRepository:
    def __init__(self, db: Session):
        self.db = db

    def for_mission(self, mission_id: int) -> list[Equipment]:
        return list(self.db.scalars(select(Equipment).where(Equipment.mission_id == mission_id).order_by(Equipment.id)))


class AlertRepository:
    def __init__(self, db: Session):
        self.db = db

    def list(self, mission_id: int | None = None, status: str | None = None, severity: str | None = None) -> list[Alert]:
        q = select(Alert)
        if mission_id is not None:
            q = q.where(Alert.mission_id == mission_id)
        if status:
            q = q.where(Alert.status == status)
        if severity:
            q = q.where(Alert.severity == severity)
        return list(self.db.scalars(q.order_by(Alert.created_at.desc(), Alert.id.desc())))

    def get(self, alert_id: int) -> Alert | None:
        return self.db.get(Alert, alert_id)

    def open_with_code(self, mission_id: int, code: str) -> Alert | None:
        q = select(Alert).where(Alert.mission_id == mission_id, Alert.code == code, Alert.status != "resolved")
        return self.db.scalars(q).first()

    def add(self, alert: Alert) -> Alert:
        self.db.add(alert)
        self.db.flush()
        return alert


class EventRepository:
    def __init__(self, db: Session):
        self.db = db

    def log(self, mission_id: int, category: str, message: str, actor: str = "system") -> MissionEvent:
        event = MissionEvent(mission_id=mission_id, category=category, message=message, actor=actor)
        self.db.add(event)
        return event

    def list(self, mission_id: int, limit: int = 100, category: str | None = None) -> list[MissionEvent]:
        q = select(MissionEvent).where(MissionEvent.mission_id == mission_id)
        if category:
            q = q.where(MissionEvent.category == category)
        return list(self.db.scalars(q.order_by(MissionEvent.created_at.desc(), MissionEvent.id.desc()).limit(limit)))


class TelemetryRepository:
    def __init__(self, db: Session):
        self.db = db

    def add_all(self, items: list) -> None:
        self.db.add_all(items)

    def latest_health(self, explorer_id: int) -> HealthStatus | None:
        q = select(HealthStatus).where(HealthStatus.explorer_id == explorer_id).order_by(HealthStatus.id.desc())
        return self.db.scalars(q).first()

    def latest_weather(self) -> WeatherReading | None:
        return self.db.scalars(select(WeatherReading).order_by(WeatherReading.id.desc())).first()

    def latest_position(self, subject: str) -> Position | None:
        return self.db.scalars(select(Position).where(Position.subject == subject).order_by(Position.id.desc())).first()

    def latest_risk(self) -> RiskAssessment | None:
        return self.db.scalars(select(RiskAssessment).order_by(RiskAssessment.id.desc())).first()

    def readings(self, metric: str, since_minutes: int = 60, limit: int = 200) -> list[SensorReading]:
        since = utcnow() - timedelta(minutes=since_minutes)
        q = (
            select(SensorReading)
            .where(SensorReading.metric == metric, SensorReading.recorded_at >= since)
            .order_by(SensorReading.id.desc())
            .limit(limit)
        )
        return list(reversed(list(self.db.scalars(q))))

    def prune(self, keep_hours: int = 6) -> None:
        cutoff = datetime.now(timezone.utc) - timedelta(hours=keep_hours)
        self.db.query(SensorReading).filter(SensorReading.recorded_at < cutoff).delete()


class AnomalyRepository:
    def __init__(self, db: Session):
        self.db = db

    def list(self, run_id: str | None = None, status: str | None = None) -> list[DataAnomaly]:
        q = select(DataAnomaly)
        if run_id:
            q = q.where(DataAnomaly.run_id == run_id)
        if status:
            q = q.where(DataAnomaly.status == status)
        return list(self.db.scalars(q.order_by(DataAnomaly.id.desc())))

    def get(self, anomaly_id: int) -> DataAnomaly | None:
        return self.db.get(DataAnomaly, anomaly_id)

    def add_all(self, items: list[DataAnomaly]) -> None:
        self.db.add_all(items)
        self.db.flush()

    def add_decision(self, decision: ValidationDecision) -> ValidationDecision:
        self.db.add(decision)
        self.db.flush()
        return decision

    def decisions(self, anomaly_id: int | None = None) -> list[ValidationDecision]:
        q = select(ValidationDecision)
        if anomaly_id:
            q = q.where(ValidationDecision.anomaly_id == anomaly_id)
        return list(self.db.scalars(q.order_by(ValidationDecision.id.desc())))
