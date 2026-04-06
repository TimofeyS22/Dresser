import uuid
from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, Integer, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from shared.models.database import Base


class EmbeddingDriftSnapshot(Base):
    __tablename__ = "embedding_drift_snapshots"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    collection_key: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    collection_name: Mapped[str] = mapped_column(String(128), nullable=False)
    sample_size: Mapped[int] = mapped_column(Integer, nullable=False)
    vector_dim: Mapped[int] = mapped_column(Integer, nullable=False)

    mean_norm: Mapped[float] = mapped_column(Float, nullable=False)
    std_norm: Mapped[float] = mapped_column(Float, nullable=False)
    mean_abs_value: Mapped[float] = mapped_column(Float, nullable=False)
    p50_norm: Mapped[float] = mapped_column(Float, nullable=False)
    p90_norm: Mapped[float] = mapped_column(Float, nullable=False)

    tag: Mapped[str | None] = mapped_column(String(64), index=True)
    stats: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True,
        server_default=func.now(),
    )
