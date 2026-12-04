"""Serveur MCP local de Namib Guard."""

import os
from typing import Annotated, Literal

import httpx
from fastmcp import Context, FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.server.lifespan import lifespan
from mcp.shared.exceptions import McpError
from pydantic import Field, StrictBool, StringConstraints


@lifespan
async def api_lifespan(_server: FastMCP):
    api_url = httpx.URL(os.getenv("NG_API_BASE_URL", "http://127.0.0.1:8000/api/v1/"))
    if api_url.scheme not in {"http", "https"} or not api_url.host:
        raise ValueError("NG_API_BASE_URL doit être une URL HTTP(S) absolue")
    if api_url.userinfo or api_url.query or api_url.fragment:
        raise ValueError("NG_API_BASE_URL doit contenir uniquement l'origine et le chemin de l'API")

    token = os.getenv("NG_API_TOKEN")
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    async with httpx.AsyncClient(base_url=api_url, headers=headers, timeout=5.0) as api:
        yield {"api": api}


mcp = FastMCP("Namib Guard", lifespan=api_lifespan)

async def request_api(
    ctx: Context, method: str, path: str, *, params: dict | None = None, payload: dict | None = None
) -> dict:
    api = ctx.lifespan_context["api"]
    try:
        response = await api.request(method, path, params=params, json=payload)
        response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        raise ToolError(f"L'API Namib Guard a répondu HTTP {exc.response.status_code}.") from None
    except httpx.RequestError:
        if method == "POST":
            raise ToolError("Création non confirmée. Vérifiez la mission avant de réessayer.") from None
        raise ToolError("L'API Namib Guard est inaccessible.") from None

    try:
        data = response.json()
    except ValueError:
        raise ToolError("L'API Namib Guard a renvoyé un JSON invalide.") from None
    if not isinstance(data, dict):
        raise ToolError("L'API Namib Guard a renvoyé un format inattendu.")
    return data


@mcp.tool(annotations={"readOnlyHint": True})
async def get_health_status(ctx: Context, explorer_id: int = 1) -> dict:
    """Consulte les mesures et l'état de validation d'un explorateur."""
    return await request_api(ctx, "GET", "health-status", params={"explorer_id": explorer_id})


@mcp.tool(annotations={"readOnlyHint": True})
async def get_resources(ctx: Context) -> dict:
    """Consulte les niveaux et l'autonomie des ressources."""
    return await request_api(ctx, "GET", "resources")


@mcp.tool(annotations={"readOnlyHint": True})
async def get_weather(ctx: Context) -> dict:
    """Consulte la météo réelle et simulée, avec leur disponibilité."""
    return await request_api(ctx, "GET", "weather")


@mcp.tool(annotations={"readOnlyHint": True})
async def get_alerts(
    ctx: Context, mission_id: int | None = None, status: str | None = None, severity: str | None = None
) -> dict:
    """Consulte les alertes, avec des filtres facultatifs."""
    filters = {"mission_id": mission_id, "status": status, "severity": severity}
    return await request_api(ctx, "GET", "alerts", params={key: value for key, value in filters.items() if value is not None})


@mcp.tool(annotations={"readOnlyHint": True})
async def get_mission_status(ctx: Context, mission_id: int) -> dict:
    """Consulte l'état et les données de la mission demandée."""
    return await request_api(ctx, "GET", f"missions/{mission_id}")


@mcp.tool(annotations={"readOnlyHint": True})
async def get_risk_assessment(ctx: Context) -> dict:
    """Consulte le niveau de risque calculé par l'API."""
    return await request_api(ctx, "GET", "risk-assessment")


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False})
async def create_task(
    ctx: Context,
    mission_id: Annotated[int, Field(gt=0, strict=True)],
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=200)],
    checklist: Literal["scientific", "technical", "exit"] = "technical",
    mandatory: StrictBool = False,
) -> dict:
    """Crée une tâche après confirmation explicite dans le client MCP."""
    if "Authorization" not in ctx.lifespan_context["api"].headers:
        raise ToolError("Configurez NG_API_TOKEN pour créer une tâche.")

    requirement = "obligatoire" if mandatory else "facultative"
    try:
        confirmation = await ctx.elicit(
            f'Créer la tâche {requirement} « {title} » dans la mission {mission_id} '
            f'(check-list {checklist}) ?',
            response_type=bool,
        )
    except McpError:
        raise ToolError("Le client MCP n'a pas pu obtenir la confirmation.") from None
    if confirmation.action != "accept" or confirmation.data is not True:
        raise ToolError("Création de la tâche annulée.")

    return await request_api(ctx, "POST", "tasks", payload={
        "mission_id": mission_id, "title": title, "checklist": checklist, "mandatory": mandatory,
    })


if __name__ == "__main__":
    mcp.run(transport="stdio")
