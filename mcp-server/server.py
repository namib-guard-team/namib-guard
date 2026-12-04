"""Serveur MCP local de Namib Guard."""

import os

import httpx
from fastmcp import Context, FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.server.lifespan import lifespan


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

async def read_api(ctx: Context, path: str, params: dict | None = None) -> dict:
    api = ctx.lifespan_context["api"]
    try:
        response = await api.get(path, params=params)
        response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        raise ToolError(f"L'API Namib Guard a répondu HTTP {exc.response.status_code}.") from None
    except httpx.RequestError:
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
    return await read_api(ctx, "health-status", {"explorer_id": explorer_id})


@mcp.tool(annotations={"readOnlyHint": True})
async def get_resources(ctx: Context) -> dict:
    """Consulte les niveaux et l'autonomie des ressources."""
    return await read_api(ctx, "resources")


@mcp.tool(annotations={"readOnlyHint": True})
async def get_weather(ctx: Context) -> dict:
    """Consulte la météo réelle et simulée, avec leur disponibilité."""
    return await read_api(ctx, "weather")


@mcp.tool(annotations={"readOnlyHint": True})
async def get_alerts(
    ctx: Context, mission_id: int | None = None, status: str | None = None, severity: str | None = None
) -> dict:
    """Consulte les alertes, avec des filtres facultatifs."""
    filters = {"mission_id": mission_id, "status": status, "severity": severity}
    return await read_api(ctx, "alerts", {key: value for key, value in filters.items() if value is not None})


@mcp.tool(annotations={"readOnlyHint": True})
async def get_mission_status(ctx: Context, mission_id: int) -> dict:
    """Consulte l'état et les données de la mission demandée."""
    return await read_api(ctx, f"missions/{mission_id}")


@mcp.tool(annotations={"readOnlyHint": True})
async def get_risk_assessment(ctx: Context) -> dict:
    """Consulte le niveau de risque calculé par l'API."""
    return await read_api(ctx, "risk-assessment")


if __name__ == "__main__":
    mcp.run(transport="stdio")
