"""add embedding drift snapshots table

Revision ID: 20260311_0005
Revises: 20260311_0004
Create Date: 2026-03-11 23:58:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "20260311_0005"
down_revision: str | None = "20260311_0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "embedding_drift_snapshots",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("collection_key", sa.String(length=32), nullable=False),
        sa.Column("collection_name", sa.String(length=128), nullable=False),
        sa.Column("sample_size", sa.Integer(), nullable=False),
        sa.Column("vector_dim", sa.Integer(), nullable=False),
        sa.Column("mean_norm", sa.Float(), nullable=False),
        sa.Column("std_norm", sa.Float(), nullable=False),
        sa.Column("mean_abs_value", sa.Float(), nullable=False),
        sa.Column("p50_norm", sa.Float(), nullable=False),
        sa.Column("p90_norm", sa.Float(), nullable=False),
        sa.Column("tag", sa.String(length=64), nullable=True),
        sa.Column("stats", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_embedding_drift_snapshots_collection_key"),
        "embedding_drift_snapshots",
        ["collection_key"],
        unique=False,
    )
    op.create_index(
        op.f("ix_embedding_drift_snapshots_created_at"),
        "embedding_drift_snapshots",
        ["created_at"],
        unique=False,
    )
    op.create_index(
        op.f("ix_embedding_drift_snapshots_tag"),
        "embedding_drift_snapshots",
        ["tag"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_embedding_drift_snapshots_tag"), table_name="embedding_drift_snapshots")
    op.drop_index(op.f("ix_embedding_drift_snapshots_created_at"), table_name="embedding_drift_snapshots")
    op.drop_index(op.f("ix_embedding_drift_snapshots_collection_key"), table_name="embedding_drift_snapshots")
    op.drop_table("embedding_drift_snapshots")
