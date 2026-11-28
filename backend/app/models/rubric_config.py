"""Modelos ORM: configuración de la rúbrica activa y su bitácora de cambios."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING

from sqlalchemy import JSON, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.user import User

_JSON = JSON().with_variant(JSONB, "postgresql")


class RubricSetting(Base):
    """
    Una sola fila (id = 1): qué archivo de rúbrica está activo y qué reglas están apagadas.
    Sin fila, se usa la rúbrica por defecto (HU_RUBRICA_FILE) con todas sus reglas.
    """

    __tablename__ = "rubric_settings"

    id: Mapped[int] = mapped_column(primary_key=True)
    archivo: Mapped[str] = mapped_column(String(64), nullable=False)
    reglas_desactivadas: Mapped[list] = mapped_column(_JSON, default=list, nullable=False)
    updated_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )


class RubricChange(Base):
    """Bitácora: cada cambio de versión o de regla, con su autor y su fecha."""

    __tablename__ = "rubric_changes"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    accion: Mapped[str] = mapped_column(String(32), nullable=False)
    detalle: Mapped[str] = mapped_column(Text, nullable=False)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False, index=True
    )

    user: Mapped[User | None] = relationship("User", foreign_keys=[user_id])  # type: ignore[name-defined]
