"""Schémas Pydantic des entrées de l'API (toutes les entrées sont validées)."""

from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints


class AlertUpdate(BaseModel):
    status: Literal["acknowledged", "resolved"]
    note: str | None = Field(default=None, max_length=500)


class SOSRequest(BaseModel):
    message: str = Field(default="Assistance urgente nécessaire", min_length=1, max_length=300)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)


class TaskCreate(BaseModel):
    mission_id: int = Field(gt=0)
    title: str = Field(min_length=3, max_length=200)
    checklist: Literal["scientific", "technical", "exit"] = "technical"
    mandatory: bool = False


class TaskUpdate(BaseModel):
    completed: bool


class ValidationDecisionCreate(BaseModel):
    anomaly_id: int = Field(gt=0)
    decision: Literal["accept", "reject", "review"]
    reason: Annotated[str, StringConstraints(strip_whitespace=True, min_length=5, max_length=500)]


class ScenarioRequest(BaseModel):
    scenario: Literal["normal", "heatstroke", "snake", "immobility", "sensor_anomaly"]


class RobotCommand(BaseModel):
    command: Literal["follow", "stop", "return_to_camp"]
