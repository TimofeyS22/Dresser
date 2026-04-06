"""add ai eval ratings table

Revision ID: 20260311_0003
Revises: 20260311_0002
Create Date: 2026-03-11 23:20:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "20260311_0003"
down_revision: str | None = "20260311_0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "ai_eval_ratings",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("task", sa.String(length=64), nullable=False),
        sa.Column("prompt_version", sa.String(length=32), nullable=False),
        sa.Column("model_name", sa.String(length=128), nullable=False),
        sa.Column("rating_overall", sa.Integer(), nullable=False),
        sa.Column("rating_style_match", sa.Integer(), nullable=True),
        sa.Column("rating_weather_fit", sa.Integer(), nullable=True),
        sa.Column("rating_practicality", sa.Integer(), nullable=True),
        sa.Column("rater_id", sa.String(length=128), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("input_payload", sa.JSON(), nullable=True),
        sa.Column("output_payload", sa.JSON(), nullable=True),
        sa.Column("latency_ms", sa.Float(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_ai_eval_ratings_created_at"), "ai_eval_ratings", ["created_at"], unique=False)
    op.create_index(op.f("ix_ai_eval_ratings_model_name"), "ai_eval_ratings", ["model_name"], unique=False)
    op.create_index(op.f("ix_ai_eval_ratings_prompt_version"), "ai_eval_ratings", ["prompt_version"], unique=False)
    op.create_index(op.f("ix_ai_eval_ratings_rater_id"), "ai_eval_ratings", ["rater_id"], unique=False)
    op.create_index(op.f("ix_ai_eval_ratings_task"), "ai_eval_ratings", ["task"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_ai_eval_ratings_task"), table_name="ai_eval_ratings")
    op.drop_index(op.f("ix_ai_eval_ratings_rater_id"), table_name="ai_eval_ratings")
    op.drop_index(op.f("ix_ai_eval_ratings_prompt_version"), table_name="ai_eval_ratings")
    op.drop_index(op.f("ix_ai_eval_ratings_model_name"), table_name="ai_eval_ratings")
    op.drop_index(op.f("ix_ai_eval_ratings_created_at"), table_name="ai_eval_ratings")
    op.drop_table("ai_eval_ratings")
