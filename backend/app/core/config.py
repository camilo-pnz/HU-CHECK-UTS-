from __future__ import annotations

from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Configuración central de la aplicación.
    Lee variables de entorno (y del archivo .env si existe).
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ─── General ─────────────────────────────────────────────────────────────
    ENVIRONMENT: str = "development"
    PROJECT_NAME: str = "HU-CHECK UTS"

    # ─── Base de datos ────────────────────────────────────────────────────────
    DATABASE_URL: str = (
        "postgresql://hucheck:hucheck_pass@localhost:5432/hucheck_db"
    )

    # ─── Autenticación JWT ────────────────────────────────────────────────────
    SECRET_KEY: str = "changeme_in_production_use_a_long_random_string"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # ─── CORS ─────────────────────────────────────────────────────────────────
    # En producción, reemplazar con los dominios reales separados por coma
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost",
        "http://localhost:5173",
        "http://localhost:3000",
    ]


settings = Settings()
