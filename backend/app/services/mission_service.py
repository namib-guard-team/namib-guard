"""Missions, check-lists, ressources, équipements et préparation de sortie."""

from sqlalchemy.orm import Session

from app.models import Mission, Task
from app.models.entities import utcnow
from app.repositories import EquipmentRepository, EventRepository, ResourceRepository, TaskRepository
from app.services.monitoring import MonitoringService

CHECKLIST_LABELS = {"exit": "Préparation de sortie", "technical": "Technique", "scientific": "Scientifique"}

MIN_WATER_PERCENT_FOR_EXIT = 30
MIN_ENERGY_PERCENT_FOR_EXIT = 25
MIN_ROBOT_BATTERY_FOR_EXIT = 30


def task_to_dict(t: Task) -> dict:
    return {
        "id": t.id, "mission_id": t.mission_id, "title": t.title, "checklist": t.checklist,
        "mandatory": t.mandatory, "completed": t.completed,
        "completed_at": t.completed_at.isoformat() if t.completed_at else None, "created_by": t.created_by,
    }


def mission_to_dict(m: Mission, tasks: list[Task]) -> dict:
    done = sum(1 for t in tasks if t.completed)
    return {
        "id": m.id, "name": m.name, "region": m.region, "day": m.day, "total_days": m.total_days, "status": m.status,
        "started_at": m.started_at.isoformat() if m.started_at else None,
        "progress": {"completed": done, "total": len(tasks), "percent": round(done / len(tasks) * 100) if tasks else 0},
    }


def checklists(db: Session, mission_id: int) -> list[dict]:
    tasks = TaskRepository(db).for_mission(mission_id)
    out = []
    for key, label in CHECKLIST_LABELS.items():
        items = [t for t in tasks if t.checklist == key]
        done = sum(1 for t in items if t.completed)
        mandatory_left = [t.title for t in items if t.mandatory and not t.completed]
        out.append({
            "key": key, "label": label, "completed": done, "total": len(items),
            "mandatory_remaining": mandatory_left, "tasks": [task_to_dict(t) for t in items],
        })
    return out


def set_task_completed(db: Session, task: Task, completed: bool, actor: str) -> Task:
    task.completed = completed
    task.completed_at = utcnow() if completed else None
    EventRepository(db).log(task.mission_id, "task", f"{'Validée' if completed else 'Rouverte'} : {task.title}", actor)
    db.commit()
    return task


def resources(db: Session, mission_id: int, monitoring: MonitoringService) -> dict:
    """Niveaux de ressources (simulés) et autonomie estimée seulement si calculable."""
    r = monitoring.snapshot["resources"]
    rate = r["water_consumption_l_per_hour"]
    autonomy = None
    autonomy_reason = None
    if r["water_l"] is None or not rate:
        autonomy_reason = "Données insuffisantes pour estimer l'autonomie"
    else:
        autonomy = round(r["water_l"] / rate, 1)
    stored = {res.kind: res for res in ResourceRepository(db).for_mission(mission_id)}

    def level(percent: float | None, warn: float, crit: float) -> str:
        if percent is None:
            return "unavailable"
        return "critical" if percent <= crit else "warning" if percent <= warn else "ok"

    return {
        "simulated": True,
        "updated_at": monitoring.snapshot["timestamp"],
        "items": [
            {"kind": "water", "label": "Eau", "percent": r["water_percent"], "quantity": r["water_l"], "unit": "L",
             "capacity": r["water_capacity_l"], "status": level(r["water_percent"], 30, 15)},
            {"kind": "food", "label": "Vivres", "percent": r["food_percent"], "status": level(r["food_percent"], 30, 15)},
            {"kind": "energy", "label": "Énergie", "percent": r["energy_percent"], "status": level(r["energy_percent"], 30, 15)},
        ],
        "water_consumption_l_per_hour": rate,
        "water_autonomy_hours": autonomy,
        "autonomy_reason": autonomy_reason,
        "tracked_resources": sorted(stored.keys()),
    }


def equipment(db: Session, mission_id: int) -> list[dict]:
    return [
        {"id": e.id, "name": e.name, "category": e.category, "ready": e.ready, "battery_percent": e.battery_percent}
        for e in EquipmentRepository(db).for_mission(mission_id)
    ]


def exit_readiness(db: Session, mission_id: int, monitoring: MonitoringService) -> dict:
    """Une sortie n'est prête que si toutes les tâches obligatoires sont faites et les ressources suffisantes."""
    tasks = TaskRepository(db).for_mission(mission_id, checklist="exit")
    missing = [t.title for t in tasks if t.mandatory and not t.completed]
    risks: list[str] = []
    r = monitoring.snapshot["resources"]
    robot = monitoring.snapshot["devices"]["qrx16"]
    decision = monitoring.decision
    checks = [
        ("Eau", r["water_percent"], MIN_WATER_PERCENT_FOR_EXIT, "%"),
        ("Énergie", r["energy_percent"], MIN_ENERGY_PERCENT_FOR_EXIT, "%"),
        ("Batterie du robot", robot["battery_percent"], MIN_ROBOT_BATTERY_FOR_EXIT, "%"),
    ]
    for label, value, minimum, unit in checks:
        if value is None:
            risks.append(f"{label} : donnée indisponible, vérification nécessaire")
        elif value < minimum:
            risks.append(f"{label} insuffisante ({value:.0f}{unit}, minimum {minimum}{unit})")
    for item in equipment(db, mission_id):
        if item["category"] in ("communication", "safety") and not item["ready"]:
            risks.append(f"{item['name']} n'est pas prêt")
    if decision.level in ("high", "critical"):
        risks.append(f"Risque {decision.level} : {decision.headline}")
    if not decision.data_complete:
        risks.append("Mesures de santé incomplètes : impossible de confirmer que tout va bien")
    ready = not missing and not risks
    return {
        "ready": ready,
        "message": "Votre équipement est prêt" if ready else "La sortie n'est pas encore prête",
        "missing_tasks": missing,
        "risks": risks,
        "completed": sum(1 for t in tasks if t.completed),
        "total": len(tasks),
    }
