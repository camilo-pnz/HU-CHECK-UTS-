"""add_sprint10: decisiones de similitud y configuración de la rúbrica (Sprint 10)

Revision ID: a5b6c7d8e9f0
Revises: f4a5b6c7d8e9
Create Date: 2026-11-28 10:00:00.000000

Los equipos (teams, team_members) ya existen desde el esquema inicial.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "a5b6c7d8e9f0"
down_revision: str | None = "f4a5b6c7d8e9"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_JSON = sa.JSON().with_variant(postgresql.JSONB(), "postgresql")


def upgrade() -> None:
    tablas = sa.inspect(op.get_bind()).get_table_names()
    if "similarity_decisions" not in tablas:
        op.create_table(
            "similarity_decisions",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "project_id",
                sa.Integer(),
                sa.ForeignKey("projects.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "story_a_id",
                sa.Integer(),
                sa.ForeignKey("user_stories.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "story_b_id",
                sa.Integer(),
                sa.ForeignKey("user_stories.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("decision", sa.String(20), nullable=False),
            sa.Column("score", sa.Float(), nullable=True),
            sa.Column("decided_by_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
            sa.Column("decided_at", sa.DateTime(timezone=True), nullable=False),
            sa.UniqueConstraint("story_a_id", "story_b_id", name="uq_similarity_pair"),
        )
        op.create_index("ix_similarity_decisions_id", "similarity_decisions", ["id"])
        op.create_index(
            "ix_similarity_decisions_project_id", "similarity_decisions", ["project_id"]
        )
    if "rubric_settings" not in tablas:
        op.create_table(
            "rubric_settings",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("archivo", sa.String(64), nullable=False),
            sa.Column("reglas_desactivadas", _JSON, nullable=False),
            sa.Column("updated_by_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        )
    if "rubric_changes" not in tablas:
        op.create_table(
            "rubric_changes",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("accion", sa.String(32), nullable=False),
            sa.Column("detalle", sa.Text(), nullable=False),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )
        op.create_index("ix_rubric_changes_id", "rubric_changes", ["id"])
        op.create_index("ix_rubric_changes_created_at", "rubric_changes", ["created_at"])


def downgrade() -> None:
    op.drop_table("rubric_changes")
    op.drop_table("rubric_settings")
    op.drop_table("similarity_decisions")
