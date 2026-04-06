"""add outfit knowledge samples table

Revision ID: 20260315_0008
Revises: 20260314_0007
Create Date: 2026-03-15 23:20:00
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision = "20260315_0008"
down_revision = "20260314_0007"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "outfit_knowledge_samples",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("source", sa.String(length=64), nullable=False),
        sa.Column("dataset_name", sa.String(length=128), nullable=True),
        sa.Column("sample_key", sa.String(length=256), nullable=False),
        sa.Column("image_url", sa.String(length=1024), nullable=True),
        sa.Column("style", sa.String(length=64), nullable=True),
        sa.Column("season", sa.String(length=32), nullable=True),
        sa.Column("gender", sa.String(length=32), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("colors", postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column("body_type_tags", postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column("attribute_tags", postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column("metadata", postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column("quality_score", sa.Float(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("import_batch_id", sa.String(length=128), nullable=True),
        sa.Column("imported_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("source", "sample_key", name="uq_outfit_knowledge_source_sample_key"),
    )
    op.create_index(
        "ix_outfit_knowledge_samples_source",
        "outfit_knowledge_samples",
        ["source"],
        unique=False,
    )
    op.create_index(
        "ix_outfit_knowledge_samples_dataset_name",
        "outfit_knowledge_samples",
        ["dataset_name"],
        unique=False,
    )
    op.create_index(
        "ix_outfit_knowledge_samples_style",
        "outfit_knowledge_samples",
        ["style"],
        unique=False,
    )
    op.create_index(
        "ix_outfit_knowledge_samples_season",
        "outfit_knowledge_samples",
        ["season"],
        unique=False,
    )
    op.create_index(
        "ix_outfit_knowledge_samples_gender",
        "outfit_knowledge_samples",
        ["gender"],
        unique=False,
    )
    op.create_index(
        "ix_outfit_knowledge_samples_quality_score",
        "outfit_knowledge_samples",
        ["quality_score"],
        unique=False,
    )
    op.create_index(
        "ix_outfit_knowledge_samples_is_active",
        "outfit_knowledge_samples",
        ["is_active"],
        unique=False,
    )
    op.create_index(
        "ix_outfit_knowledge_samples_import_batch_id",
        "outfit_knowledge_samples",
        ["import_batch_id"],
        unique=False,
    )
    op.create_index(
        "ix_outfit_knowledge_samples_imported_at",
        "outfit_knowledge_samples",
        ["imported_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_outfit_knowledge_samples_imported_at", table_name="outfit_knowledge_samples")
    op.drop_index("ix_outfit_knowledge_samples_import_batch_id", table_name="outfit_knowledge_samples")
    op.drop_index("ix_outfit_knowledge_samples_is_active", table_name="outfit_knowledge_samples")
    op.drop_index("ix_outfit_knowledge_samples_quality_score", table_name="outfit_knowledge_samples")
    op.drop_index("ix_outfit_knowledge_samples_gender", table_name="outfit_knowledge_samples")
    op.drop_index("ix_outfit_knowledge_samples_season", table_name="outfit_knowledge_samples")
    op.drop_index("ix_outfit_knowledge_samples_style", table_name="outfit_knowledge_samples")
    op.drop_index("ix_outfit_knowledge_samples_dataset_name", table_name="outfit_knowledge_samples")
    op.drop_index("ix_outfit_knowledge_samples_source", table_name="outfit_knowledge_samples")
    op.drop_table("outfit_knowledge_samples")
