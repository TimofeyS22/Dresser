"""add layer_position to outfit_items

Revision ID: 20260318_0009
Revises: 20260315_0008
Create Date: 2026-03-18 12:00:00
"""

from alembic import op
import sqlalchemy as sa


revision = "20260318_0009"
down_revision = "20260315_0008"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "outfit_items",
        sa.Column("layer_position", sa.Integer(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("outfit_items", "layer_position")
