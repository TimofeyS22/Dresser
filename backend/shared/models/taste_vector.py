import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, func
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import Mapped, mapped_column

from shared.models.database import Base

EMBEDDING_DIM = 768


class UserTasteVector(Base):
    __tablename__ = "user_taste_vectors"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    positive_vector: Mapped[list[float]] = mapped_column(
        ARRAY(Float, dimensions=1), nullable=False,
    )
    negative_vector: Mapped[list[float] | None] = mapped_column(
        ARRAY(Float, dimensions=1), nullable=True,
    )
    liked_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    disliked_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(),
        onupdate=func.now(),
    )
