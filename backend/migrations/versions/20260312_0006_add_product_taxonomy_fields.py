"""add product taxonomy fields

Revision ID: 20260312_0006
Revises: 20260311_0005
Create Date: 2026-03-12 10:15:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "20260312_0006"
down_revision: str | None = "20260311_0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("marketplace_products", sa.Column("category", sa.String(length=64), nullable=True))
    op.add_column("marketplace_products", sa.Column("gender", sa.String(length=32), nullable=True))
    op.add_column("marketplace_products", sa.Column("season", sa.String(length=32), nullable=True))

    op.create_index(op.f("ix_marketplace_products_category"), "marketplace_products", ["category"], unique=False)
    op.create_index(op.f("ix_marketplace_products_gender"), "marketplace_products", ["gender"], unique=False)
    op.create_index(op.f("ix_marketplace_products_season"), "marketplace_products", ["season"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_marketplace_products_season"), table_name="marketplace_products")
    op.drop_index(op.f("ix_marketplace_products_gender"), table_name="marketplace_products")
    op.drop_index(op.f("ix_marketplace_products_category"), table_name="marketplace_products")

    op.drop_column("marketplace_products", "season")
    op.drop_column("marketplace_products", "gender")
    op.drop_column("marketplace_products", "category")
