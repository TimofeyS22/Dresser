import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import Mapped, mapped_column

from shared.models.database import Base


class OutfitKnowledgeSample(Base):
    __tablename__ = "outfit_knowledge_samples"
    __table_args__ = (
        UniqueConstraint("source", "sample_key", name="uq_outfit_knowledge_source_sample_key"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    dataset_name: Mapped[str | None] = mapped_column(String(128), index=True)
    sample_key: Mapped[str] = mapped_column(String(256), nullable=False)

    image_url: Mapped[str | None] = mapped_column(String(1024))
    style: Mapped[str | None] = mapped_column(String(64), index=True)
    season: Mapped[str | None] = mapped_column(String(32), index=True)
    gender: Mapped[str | None] = mapped_column(String(32), index=True)
    description: Mapped[str | None] = mapped_column(Text)

    colors: Mapped[list | None] = mapped_column(JSON)
    body_type_tags: Mapped[list | None] = mapped_column(JSON)
    attribute_tags: Mapped[list | None] = mapped_column(JSON)
    metadata_payload: Mapped[dict | None] = mapped_column("metadata", JSON)

    quality_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, index=True)
    import_batch_id: Mapped[str | None] = mapped_column(String(128), index=True)

    imported_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        index=True,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
