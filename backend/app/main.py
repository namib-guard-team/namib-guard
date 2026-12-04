import asyncio
import contextlib
import logging
import os
from contextlib import asynccontextmanager

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.api.ws import monitoring_message
from app.api.ws import router as ws_router
from app.core import database
from app.core.config import get_settings
from app.models import entities  # noqa: F401  (enregistre les tables)
from app.services.realtime import manager
from app.services.runtime import get_monitoring
from app.services.seed import seed

logger = logging.getLogger("namib_guard")


def init_db() -> None:
    """Crée les tables manquantes (non destructif) et charge les données de démonstration."""
    database.Base.metadata.create_all(bind=database.engine)
    with database.SessionLocal() as db:
        seed(db)


async def simulation_loop(interval: float) -> None:
    while True:
        await asyncio.sleep(interval)
        try:
            mon = get_monitoring()
            with database.SessionLocal() as db:
                new_alerts = mon.tick(db)
            await manager.broadcast("monitoring", monitoring_message(mon))
            for alert in new_alerts:
                await manager.broadcast("alerts", {"type": "new_alert", "data": alert})
        except Exception:  # on journalise sans arrêter la boucle
            logger.exception("Erreur dans la boucle de simulation")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    settings = get_settings()
    task = None
    if settings.simulation_autostart:
        task = asyncio.create_task(simulation_loop(settings.simulation_tick_seconds))
    try:
        yield
    finally:
        if task is not None:
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await task


app = FastAPI(
    title="NAMIB GUARD API",
    description="API d'assistance numérique pour explorateur en conditions extrêmes.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in get_settings().cors_origins.split(",") if o.strip()],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")
app.include_router(ws_router)


def mount_cockpit(application: FastAPI, site_dir: str) -> None:
    @application.get("/detective", include_in_schema=False)
    @application.get("/qg", include_in_schema=False)
    @application.get("/missions", include_in_schema=False)
    @application.get("/missions/{mission_id:int}", include_in_schema=False)
    @application.get("/resilience", include_in_schema=False)
    def workspace_page():
        return FileResponse(os.path.join(site_dir, "index.html"))

    application.mount("/", StaticFiles(directory=site_dir, html=True), name="cockpit")


if site_dir := os.getenv("NG_SITE_DIR"):
    mount_cockpit(app, site_dir)


@app.get("/", tags=["Root"])
def root():
    return {
        "service": "NAMIB GUARD API",
        "status": "ok",
        "documentation": "/docs",
    }
