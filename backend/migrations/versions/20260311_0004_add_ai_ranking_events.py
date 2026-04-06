"""add ai ranking events table

Revision ID: 20260311_0004
Revises: 20260311_0003
Create Date: 2026-03-11 23:40:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "20260311_0004"
down_revision: str | None = "20260311_0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "ai_ranking_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("entity_type", sa.String(length=32), nullable=False),
        sa.Column("entity_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("event_type", sa.String(length=32), nullable=False),
        sa.Column("source", sa.String(length=64), nullable=True),
        sa.Column("metadata", sa.String(length=512), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_ai_ranking_events_created_at"), "ai_ranking_events", ["created_at"], unique=False)
    op.create_index(op.f("ix_ai_ranking_events_entity_id"), "ai_ranking_events", ["entity_id"], unique=False)
    op.create_index(op.f("ix_ai_ranking_events_entity_type"), "ai_ranking_events", ["entity_type"], unique=False)
    op.create_index(op.f("ix_ai_ranking_events_event_type"), "ai_ranking_events", ["event_type"], unique=False)
    op.create_index(op.f("ix_ai_ranking_events_source"), "ai_ranking_events", ["source"], unique=False)
    op.create_index(op.f("ix_ai_ranking_events_user_id"), "ai_ranking_events", ["user_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_ai_ranking_events_user_id"), table_name="ai_ranking_events")
    op.drop_index(op.f("ix_ai_ranking_events_source"), table_name="ai_ranking_events")
    op.drop_index(op.f("ix_ai_ranking_events_event_type"), table_name="ai_ranking_events")
    op.drop_index(op.f("ix_ai_ranking_events_entity_type"), table_name="ai_ranking_events")
    op.drop_index(op.f("ix_ai_ranking_events_entity_id"), table_name="ai_ranking_events")
    op.drop_index(op.f("ix_ai_ranking_events_created_at"), table_name="ai_ranking_events")
    op.drop_table("ai_ranking_events")
