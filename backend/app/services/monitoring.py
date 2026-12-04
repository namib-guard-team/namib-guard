"""Orchestration temps réel : simulateur -> DecisionEngine -> persistance -> alertes -> diffusion."""

from dataclasses import asdict

from sqlalchemy.orm import Session

from app.models import Alert, HealthStatus, Position, RiskAssessment, SensorReading, WeatherReading
from app.models.entities import utcnow
from app.repositories import AlertRepository, EventRepository, MissionRepository, TelemetryRepository
from app.services.decision_engine import Decision, DecisionEngine, classify
from app.services.simulator import SCENARIOS, Simulator

# Facteurs de risque qui déclenchent une alerte (si niveau élevé ou critique).
ALERT_SOURCES = {
    "heatstroke": "LIFEBAND",
    "heart_rate": "LIFEBAND",
    "immobility": "LIFEBAND",
    "water": "RESSOURCES",
    "air_heat": "METEO",
    "snake": "CH2019",
}
SEVERITY = {"high": "high", "critical": "critical"}


class MonitoringService:
    def __init__(self, simulator: Simulator):
        self.simulator = simulator
        self.engine = DecisionEngine()
        self.snapshot: dict = simulator.snapshot()
        self.decision: Decision = self.evaluate(self.snapshot)

    # ---- Évaluation -------------------------------------------------
    @staticmethod
    def engine_inputs(snap: dict) -> dict:
        h, e, r = snap["health"], snap["environment"], snap["resources"]
        return {
            "heart_rate": h["heart_rate"],
            "body_temperature": h["body_temperature"],
            "activity": h["activity"],
            "immobile_minutes": h["immobile_minutes"],
            "air_temperature": e["air_temperature"],
            "humidity": e["humidity"],
            "wind_speed": e["wind_speed"],
            "water_percent": r["water_percent"],
            "food_percent": r["food_percent"],
            "energy_percent": r["energy_percent"],
        }

    def evaluate(self, snap: dict) -> Decision:
        return self.engine.evaluate(self.engine_inputs(snap), snake_detected=snap["devices"]["ch2019"]["snake_detected"])

    def decision_dict(self) -> dict:
        d = asdict(self.decision)
        d["simulated"] = True
        d["assessed_at"] = self.snapshot["timestamp"]
        return d

    # ---- Cycle ------------------------------------------------------
    def tick(self, db: Session) -> list[dict]:
        """Avance la simulation d'un pas. Retourne les nouvelles alertes créées."""
        self.snapshot = self.simulator.step()
        self.decision = self.evaluate(self.snapshot)
        mission = MissionRepository(db).active()
        if mission is None:
            return []
        self._persist(db)
        new_alerts = self._sync_alerts(db, mission.id)
        db.commit()
        return [alert_to_dict(a) for a in new_alerts]

    def _persist(self, db: Session) -> None:
        s, now = self.snapshot, utcnow()
        h, e = s["health"], s["environment"]
        states = self.decision.states
        items: list = [
            HealthStatus(
                explorer_id=1, heart_rate=h["heart_rate"] if states.get("heart_rate") == "normal" else None,
                body_temperature=h["body_temperature"] if states.get("body_temperature") == "normal" else None,
                activity=h["activity"],
                validation_status="normal" if self.decision.data_complete else "incomplete",
                simulated=True, recorded_at=now,
            ),
            WeatherReading(temperature=e["air_temperature"], ground_temperature=e["ground_temperature"], humidity=e["humidity"],
                           wind_speed=e["wind_speed"], source="simulation", recorded_at=now),
            Position(subject="explorer", latitude=s["positions"]["explorer"]["latitude"], longitude=s["positions"]["explorer"]["longitude"], recorded_at=now),
            Position(subject="qrx16", latitude=s["positions"]["qrx16"]["latitude"], longitude=s["positions"]["qrx16"]["longitude"], recorded_at=now),
            RiskAssessment(level=self.decision.level, headline=self.decision.headline, recommendation=self.decision.recommendation,
                           confidence=self.decision.confidence, missing=self.decision.missing,
                           factors=[f.code for f in self.decision.factors], simulated=True, assessed_at=now),
        ]
        for metric in ("heart_rate", "body_temperature", "activity"):
            m = classify(metric, h[metric])
            items.append(SensorReading(device_code="LIFEBAND", metric=metric, value=h[metric], validation_status=m.state.value,
                                       simulated=True, recorded_at=now))
        TelemetryRepository(db).add_all(items)

    def _sync_alerts(self, db: Session, mission_id: int) -> list[Alert]:
        repo, events = AlertRepository(db), EventRepository(db)
        created = []
        for f in self.decision.factors:
            if f.code not in ALERT_SOURCES or f.level not in SEVERITY:
                continue
            if repo.open_with_code(mission_id, f.code):
                continue
            alert = repo.add(Alert(
                mission_id=mission_id, code=f.code, title=f.message, description=f"Détecté par {ALERT_SOURCES[f.code]} (simulation).",
                advice=f.advice, severity=SEVERITY[f.level], status="active", source=ALERT_SOURCES[f.code], simulated=True,
            ))
            events.log(mission_id, "alert", f"Alerte « {f.message} » ({alert.severity})")
            created.append(alert)
        # Anomalie capteur : alerte technique dédiée.
        if self.decision.invalid or ("body_temperature" in self.decision.missing):
            if not repo.open_with_code(mission_id, "sensor_anomaly"):
                alert = repo.add(Alert(
                    mission_id=mission_id, code="sensor_anomaly", title="Une vérification est nécessaire",
                    description="Le LifeBand envoie des mesures invalides ou incomplètes. Le danger ne peut pas être écarté.",
                    advice="Vérifiez le bracelet et confirmez votre état au QG.", severity="high", status="active",
                    source="LIFEBAND", simulated=True,
                ))
                events.log(mission_id, "anomaly", "Mesures LifeBand invalides ou manquantes")
                created.append(alert)
        return created

    def set_scenario(self, db: Session, name: str, actor: str) -> None:
        self.simulator.set_scenario(name)
        mission = MissionRepository(db).active()
        if mission:
            EventRepository(db).log(mission.id, "scenario", f"Scénario de démonstration : {SCENARIOS[name]['label']}", actor)
            db.commit()

    def reset(self, db: Session, actor: str) -> None:
        self.simulator.reset()
        self.snapshot = self.simulator.snapshot()
        self.decision = self.evaluate(self.snapshot)
        mission = MissionRepository(db).active()
        if mission:
            for alert in AlertRepository(db).list(mission_id=mission.id):
                if alert.simulated and alert.status != "resolved":
                    alert.status = "resolved"
                    alert.resolution_note = "Réinitialisation de la démonstration"
                    alert.updated_at = utcnow()
            EventRepository(db).log(mission.id, "scenario", "Retour à l'état normal (réinitialisation)", actor)
            db.commit()


def alert_to_dict(a: Alert) -> dict:
    return {
        "id": a.id, "code": a.code, "title": a.title, "description": a.description, "advice": a.advice,
        "severity": a.severity, "status": a.status, "source": a.source, "simulated": a.simulated,
        "resolution_note": a.resolution_note,
        "created_at": a.created_at.isoformat() if a.created_at else None,
        "updated_at": a.updated_at.isoformat() if a.updated_at else None,
    }
