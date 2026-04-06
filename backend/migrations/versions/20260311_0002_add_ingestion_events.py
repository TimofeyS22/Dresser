"""add ingestion events table

Revision ID: 20260311_0002
Revises: 20260310_0001
Create Date: 2026-03-11 20:45:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "20260311_0002"
down_revision: str | None = "20260310_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "ingestion_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("source", sa.String(length=64), nullable=False),
        sa.Column("profile", sa.String(length=32), nullable=True),
        sa.Column("run_state", sa.String(length=32), nullable=True),
        sa.Column("event_type", sa.String(length=64), nullable=False),
        sa.Column("level", sa.String(length=16), nullable=False),
        sa.Column("message", sa.String(length=512), nullable=True),
        sa.Column("payload", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_ingestion_events_created_at"), "ingestion_events", ["created_at"], unique=False)
    op.create_index(op.f("ix_ingestion_events_event_type"), "ingestion_events", ["event_type"], unique=False)
    op.create_index(op.f("ix_ingestion_events_level"), "ingestion_events", ["level"], unique=False)
    op.create_index(op.f("ix_ingestion_events_profile"), "ingestion_events", ["profile"], unique=False)
    op.create_index(op.f("ix_ingestion_events_run_state"), "ingestion_events", ["run_state"], unique=False)
    op.create_index(op.f("ix_ingestion_events_source"), "ingestion_events", ["source"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_ingestion_events_source"), table_name="ingestion_events")
    op.drop_index(op.f("ix_ingestion_events_run_state"), table_name="ingestion_events")
    op.drop_index(op.f("ix_ingestion_events_profile"), table_name="ingestion_events")
    op.drop_index(op.f("ix_ingestion_events_level"), table_name="ingestion_events")
    op.drop_index(op.f("ix_ingestion_events_event_type"), table_name="ingestion_events")
    op.drop_index(op.f("ix_ingestion_events_created_at"), table_name="ingestion_events")
    op.drop_table("ingestion_events")
