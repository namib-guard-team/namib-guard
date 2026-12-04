"""Missions, tâches, check-lists, préparation de sortie, ressources, équipements, journal."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import CurrentUser, Role, any_user
from app.models import Task
from app.repositories import EventRepository, MissionRepository, TaskRepository
from app.schemas import TaskCreate, TaskUpdate
from app.services import mission_service
from app.services.runtime import get_monitoring

router = APIRouter()


def _mission_or_404(db: Session, mission_id: int):
    mission = MissionRepository(db).get(mission_id)
    if mission is None:
        raise HTTPException(404, detail={"detail": "Mission introuvable", "code": "RESOURCE_NOT_FOUND"})
    return mission


@router.get("/missions")
def list_missions(db: Session = Depends(get_db), user: CurrentUser = Depends(any_user)):
    repo = TaskRepository(db)
    return {"missions": [mission_service.mission_to_dict(m, repo.for_mission(m.id)) for m in MissionRepository(db).list()]}


@router.get("/missions/{mission_id}")
def get_mission(mission_id: int, db: Session = Depends(get_db), user: CurrentUser = Depends(any_user)):
    mission = _mission_or_404(db, mission_id)
    data = mission_service.mission_to_dict(mission, TaskRepository(db).for_mission(mission_id))
    data["risk"] = get_monitoring().decision_dict()
    data["exit_readiness"] = mission_service.exit_readiness(db, mission_id, get_monitoring())
    return data


@router.get("/missions/{mission_id}/tasks")
def mission_tasks(mission_id: int, checklist: str | None = None, db: Session = Depends(get_db), user: CurrentUser = Depends(any_user)):
    _mission_or_404(db, mission_id)
    return {"tasks": [mission_service.task_to_dict(t) for t in TaskRepository(db).for_mission(mission_id, checklist)]}


@router.get("/missions/{mission_id}/checklists")
def mission_checklists(mission_id: int, db: Session = Depends(get_db), user: CurrentUser = Depends(any_user)):
    _mission_or_404(db, mission_id)
    return {"checklists": mission_service.checklists(db, mission_id)}


@router.get("/missions/{mission_id}/exit-readiness")
def exit_readiness(mission_id: int, db: Session = Depends(get_db), user: CurrentUser = Depends(any_user)):
    _mission_or_404(db, mission_id)
    return mission_service.exit_readiness(db, mission_id, get_monitoring())


@router.get("/missions/{mission_id}/events")
def mission_events(mission_id: int, category: str | None = None, limit: int = 100,
                   db: Session = Depends(get_db), user: CurrentUser = Depends(any_user)):
    _mission_or_404(db, mission_id)
    events = EventRepository(db).list(mission_id, min(limit, 500), category)
    return {"events": [
        {"id": e.id, "category": e.category, "message": e.message, "actor": e.actor, "created_at": e.created_at.isoformat()}
        for e in events
    ]}


@router.post("/tasks", status_code=status.HTTP_201_CREATED)
def create_task(body: TaskCreate, db: Session = Depends(get_db), user: CurrentUser = Depends(any_user)):
    _mission_or_404(db, body.mission_id)
    task = TaskRepository(db).add(Task(
        mission_id=body.mission_id, title=body.title.strip(), checklist=body.checklist,
        mandatory=body.mandatory, created_by=user.role.value,
    ))
    EventRepository(db).log(body.mission_id, "task", f"Nouvelle tâche : {task.title}", user.role.value)
    db.commit()
    return mission_service.task_to_dict(task)


@router.patch("/tasks/{task_id}")
def update_task(task_id: int, body: TaskUpdate, db: Session = Depends(get_db), user: CurrentUser = Depends(any_user)):
    task = TaskRepository(db).get(task_id)
    if task is None:
        raise HTTPException(404, detail={"detail": "Tâche introuvable", "code": "RESOURCE_NOT_FOUND"})
    task = mission_service.set_task_completed(db, task, body.completed, user.role.value)
    return mission_service.task_to_dict(task)


@router.get("/resources")
def resources(db: Session = Depends(get_db), user: CurrentUser = Depends(any_user)):
    mission = MissionRepository(db).active()
    if mission is None:
        raise HTTPException(404, detail={"detail": "Aucune mission active", "code": "RESOURCE_NOT_FOUND"})
    return mission_service.resources(db, mission.id, get_monitoring())


@router.get("/equipment")
def equipment(db: Session = Depends(get_db), user: CurrentUser = Depends(any_user)):
    mission = MissionRepository(db).active()
    if mission is None:
        raise HTTPException(404, detail={"detail": "Aucune mission active", "code": "RESOURCE_NOT_FOUND"})
    return {"equipment": mission_service.equipment(db, mission.id)}


__all__ = ["router", "Role"]
