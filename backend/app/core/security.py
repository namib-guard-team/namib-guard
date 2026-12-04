"""Contrôle d'accès par rôle (RBAC) Explorer / Supervisor via jeton Bearer."""

import secrets
from dataclasses import dataclass
from enum import Enum

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import DEMO_EXPLORER_TOKEN, DEMO_SUPERVISOR_TOKEN, get_settings


class Role(str, Enum):
    EXPLORER = "explorer"
    SUPERVISOR = "supervisor"


@dataclass(frozen=True)
class CurrentUser:
    user_id: int
    role: Role


_bearer = HTTPBearer(auto_error=False)


def _tokens() -> dict[str, CurrentUser]:
    s = get_settings()
    explorer = s.explorer_token or (DEMO_EXPLORER_TOKEN if s.demo_mode else "")
    supervisor = s.supervisor_token or (DEMO_SUPERVISOR_TOKEN if s.demo_mode else "")
    table: dict[str, CurrentUser] = {}
    if explorer:
        table[explorer] = CurrentUser(user_id=1, role=Role.EXPLORER)
    if supervisor:
        table[supervisor] = CurrentUser(user_id=2, role=Role.SUPERVISOR)
    return table


def resolve_token(token: str | None) -> CurrentUser | None:
    if not token:
        return None
    for known, user in _tokens().items():
        if secrets.compare_digest(known, token):
            return user
    return None


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> CurrentUser:
    user = resolve_token(credentials.credentials if credentials else None)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"detail": "Authentification nécessaire", "code": "UNAUTHORIZED"},
        )
    return user


def require_role(*roles: Role):
    def checker(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={"detail": "Permission insuffisante", "code": "FORBIDDEN"},
            )
        return user

    return checker


any_user = require_role(Role.EXPLORER, Role.SUPERVISOR)
explorer_only = require_role(Role.EXPLORER)
supervisor_only = require_role(Role.SUPERVISOR)
