from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import app.models.evaluation  # noqa: F401
import app.models.expert_review  # noqa: F401
import app.models.project  # noqa: F401
import app.models.security_block  # noqa: F401
import app.models.story  # noqa: F401

# Importar modelos ORM para registrar metadatos en Base
import app.models.user  # noqa: F401
from app.api.v1.router import api_router
from app.core.body_limit import LimiteCuerpoMiddleware
from app.core.config import settings
from app.core.rate_limit import RateLimitMiddleware
from app.core.security_headers import SecurityHeadersMiddleware
from app.nlp.similarity import modelo_de_similitud_activo, precargar_modelo_en_segundo_plano


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    # El modelo de similitud tarda unos segundos en cargar: se precarga en un hilo para que
    # la API responda desde el inicio y la primera comparación no espere.
    precargar_modelo_en_segundo_plano()
    yield


app = FastAPI(
    title="HU-CHECK UTS API",
    description=(
        "API para la evaluación inteligente de calidad de historias de usuario "
        "en proyectos académicos de software."
    ),
    version="0.7.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ─── Seguridad & Endurecimiento OWASP ────────────────────────────────────────
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RateLimitMiddleware)
# Se registra al final para ejecutarse primero: corta cuerpos enormes antes que nada
app.add_middleware(LimiteCuerpoMiddleware)

# ─── CORS ────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Routers ─────────────────────────────────────────────────────────────────
app.include_router(api_router, prefix="/api/v1")


# ─── Health check ────────────────────────────────────────────────────────────
@app.get("/health", tags=["health"])
@app.get("/api/health", tags=["health"])
async def health_check() -> dict:
    """Endpoint de salud para monitoreo y CI."""
    return {
        "status": "ok",
        "version": "0.7.0",
        "sprint": 7,
        "sprint_title": "IA Generativa Opcional, Seguridad & Accesibilidad",
        # El frontend muestra los accesos demo de 1 clic solo si está activo
        "demo_mode": settings.demo_activo,
        # spacy_es_core_news_md = respaldo menos preciso (falta el modelo de Sentence Transformers)
        "modelo_similitud": modelo_de_similitud_activo(),
    }
