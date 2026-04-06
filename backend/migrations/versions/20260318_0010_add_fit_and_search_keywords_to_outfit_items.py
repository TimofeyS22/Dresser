"""add fit and search_keywords to outfit_items

Revision ID: 20260318_0010
Revises: 20260318_0009
Create Date: 2026-03-18 14:30:00
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSON


revision = "20260318_0010"
down_revision = "20260318_0009"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "outfit_items",
        sa.Column("fit", sa.String(20), nullable=True),
    )
    op.add_column(
        "outfit_items",
        sa.Column("search_keywords", JSON, nullable=True),
    )


def downgrade() -> None:
    op.drop_column("outfit_items", "search_keywords")
    op.drop_column("outfit_items", "fit")
