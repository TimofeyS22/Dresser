"""add swipe_reactions table

Revision ID: 20260318_0011
Revises: 20260318_0010
Create Date: 2026-03-18 18:00:00
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID


revision = "20260318_0011"
down_revision = "20260318_0010"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "swipe_reactions",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "outfit_id",
            UUID(as_uuid=True),
            sa.ForeignKey("outfits.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("reaction", sa.String(12), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
        ),
    )
    op.create_index(
        "ix_swipe_reactions_user_id", "swipe_reactions", ["user_id"]
    )
    op.create_index(
        "ix_swipe_reactions_outfit_id", "swipe_reactions", ["outfit_id"]
    )
    op.create_index(
        "ix_swipe_user_outfit",
        "swipe_reactions",
        ["user_id", "outfit_id"],
        unique=True,
    )
    op.create_index(
        "ix_swipe_user_created",
        "swipe_reactions",
        ["user_id", "created_at"],
    )


def downgrade() -> None:
    op.drop_table("swipe_reactions")
