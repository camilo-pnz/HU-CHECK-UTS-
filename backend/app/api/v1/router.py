from __future__ import annotations

from fastapi import APIRouter

# A medida que se agreguen módulos (auth, proyectos, historias, etc.)
# se importan y montan aquí con su prefix y tags.
# Ejemplo:
#   from app.api.v1.endpoints import auth, projects, stories
#   router.include_router(auth.router, prefix="/auth", tags=["auth"])

api_router = APIRouter()


@api_router.get("/ping", tags=["utils"])
async def ping() -> dict:
    """Endpoint de prueba de conectividad de la API v1."""
    return {"message": "pong"}
