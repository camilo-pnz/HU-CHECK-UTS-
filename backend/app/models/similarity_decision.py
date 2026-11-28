"""Modelo ORM: SimilarityDecision (decisión humana sobre un par de historias parecidas)."""

from __future__ import annotations

import enum
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.user import User


class DecisionSimilitud(str, enum.Enum):
    DUPLICADA = "DUPLICADA"  # las dos historias piden lo mismo: hay que fusionarlas o borrar una
    NO_DUPLICADA = "NO_DUPLICADA"  # se parecen, pero piden cosas distintas: la alerta se descarta


class SimilarityDecision(Base):
    """
    El motor solo sugiere que dos historias se parecen; la decisión es del estudiante o del
    docente. Cada par se guarda una vez, con el id menor en story_a_id.
    """

    __tablename__ = "similarity_decisions"
    __table_args__ = (UniqueConstraint("story_a_id", "story_b_id", name="uq_similarity_pair"),)

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    story_a_id: Mapped[int] = mapped_column(
        ForeignKey("user_stories.id", ondelete="CASCADE"), nullable=False
    )
    story_b_id: Mapped[int] = mapped_column(
        ForeignKey("user_stories.id", ondelete="CASCADE"), nullable=False
    )
    # Texto y no Enum nativo, para no requerir un tipo nuevo en PostgreSQL
    decision: Mapped[str] = mapped_column(String(20), nullable=False)
    score: Mapped[float | None] = mapped_column(Float, nullable=True)
    decided_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    decided_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )

    decided_by: Mapped[User | None] = relationship(  # type: ignore[name-defined]
        "User", foreign_keys=[decided_by_id]
    )
