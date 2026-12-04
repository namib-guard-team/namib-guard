from fastapi import APIRouter

from app.api.v1.endpoints import alerts, dashboard, data_quality, devices, missions, simulation
from app.api.v1.endpoints.health import router as health_router

api_router = APIRouter()
api_router.include_router(health_router, prefix="/health", tags=["Health"])
api_router.include_router(dashboard.router, tags=["Cockpit"])
api_router.include_router(alerts.router, tags=["Alertes et SOS"])
api_router.include_router(missions.router, tags=["Missions et check-lists"])
api_router.include_router(devices.router, tags=["Objets connectés"])
api_router.include_router(data_quality.router, tags=["Data Detective"])
api_router.include_router(simulation.router, tags=["Simulation"])
