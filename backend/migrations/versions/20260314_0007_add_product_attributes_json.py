"""add product attributes json

Revision ID: 20260314_0007
Revises: 20260312_0006
Create Date: 2026-03-14 23:59:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "20260314_0007"
down_revision: str | None = "20260312_0006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("marketplace_products", sa.Column("attributes", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("marketplace_products", "attributes")
