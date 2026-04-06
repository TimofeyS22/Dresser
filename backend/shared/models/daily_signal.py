"""Persists daily outfit decision signals (confirm, reject, reject-item)."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from shared.models.database import Base


class DailyOutfitSignal(Base):
    __tablename__ = "daily_outfit_signals"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    signal_type: Mapped[str] = mapped_column(
        String(20), nullable=False
    )  # "confirm" | "reject" | "reject_item"
    outfit_item_ids: Mapped[str] = mapped_column(
        String(2000), nullable=False
    )  # comma-separated wardrobe item UUIDs that formed the outfit
    rejected_item_id: Mapped[str | None] = mapped_column(
        String(64), nullable=True
    )  # specific item rejected (for reject_item signals)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
