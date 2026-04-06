"""add name, material, subcategory to wardrobe_items

Revision ID: 20260318_0012
Revises: 20260318_0011
Create Date: 2026-03-18 19:00:00
"""

from alembic import op
import sqlalchemy as sa


revision = "20260318_0012"
down_revision = "20260318_0011"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "wardrobe_items",
        sa.Column("name", sa.String(200), nullable=True),
    )
    op.add_column(
        "wardrobe_items",
        sa.Column("material", sa.String(100), nullable=True),
    )
    op.add_column(
        "wardrobe_items",
        sa.Column("subcategory", sa.String(50), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("wardrobe_items", "subcategory")
    op.drop_column("wardrobe_items", "material")
    op.drop_column("wardrobe_items", "name")
