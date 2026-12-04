from fastapi import FastAPI
from app.api.v1.router import api_router

app = FastAPI(
    title="NAMIB GUARD API",
    description="API d'assistance numérique pour explorateur en conditions extrêmes.",
    version="1.0.0",
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["Root"])
def root():
    return {
        "service": "NAMIB GUARD API",
        "status": "ok",
        "documentation": "/docs",
    }
