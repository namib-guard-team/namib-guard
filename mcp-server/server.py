"""Serveur MCP local de Namib Guard."""

import os

import httpx
from fastmcp import FastMCP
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

if __name__ == "__main__":
    mcp.run(transport="stdio")
