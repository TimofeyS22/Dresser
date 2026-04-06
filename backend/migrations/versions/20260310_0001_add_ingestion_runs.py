"""add ingestion runs table

Revision ID: 20260310_0001
Revises:
Create Date: 2026-03-10 12:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "20260310_0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "ingestion_runs",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("source", sa.String(length=64), nullable=False),
        sa.Column("profile", sa.String(length=32), nullable=True),
        sa.Column("state", sa.String(length=32), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("duration_seconds", sa.Float(), nullable=False),
        sa.Column("new_objects", sa.Integer(), nullable=False),
        sa.Column("errors", sa.Integer(), nullable=False),
        sa.Column("coverage_ratio", sa.Float(), nullable=True),
        sa.Column("quality_ratio", sa.Float(), nullable=True),
        sa.Column("fetched_total", sa.Integer(), nullable=True),
        sa.Column("processed_total", sa.Integer(), nullable=True),
        sa.Column("saved_total", sa.Integer(), nullable=True),
        sa.Column("filtered_out_total", sa.Integer(), nullable=True),
        sa.Column("controls", sa.JSON(), nullable=True),
        sa.Column("sources", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_ingestion_runs_finished_at"), "ingestion_runs", ["finished_at"], unique=False)
    op.create_index(op.f("ix_ingestion_runs_profile"), "ingestion_runs", ["profile"], unique=False)
    op.create_index(op.f("ix_ingestion_runs_source"), "ingestion_runs", ["source"], unique=False)
    op.create_index(op.f("ix_ingestion_runs_started_at"), "ingestion_runs", ["started_at"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_ingestion_runs_started_at"), table_name="ingestion_runs")
    op.drop_index(op.f("ix_ingestion_runs_source"), table_name="ingestion_runs")
    op.drop_index(op.f("ix_ingestion_runs_profile"), table_name="ingestion_runs")
    op.drop_index(op.f("ix_ingestion_runs_finished_at"), table_name="ingestion_runs")
    op.drop_table("ingestion_runs")
