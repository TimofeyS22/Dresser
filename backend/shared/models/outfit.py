import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.models.database import Base

_CATEGORY_ORDER = {
    "верхняя одежда": 0,
    "верх": 1,
    "платье": 1,
    "комбинезон": 1,
    "костюм": 1,
    "низ": 2,
    "обувь": 3,
    "сумки": 4,
    "аксессуары": 5,
    "головные уборы": 5,
    "украшения": 5,
    "бельё": 6,
}


class Outfit(Base):
    __tablename__ = "outfits"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    image_url: Mapped[str] = mapped_column(String(512), nullable=False)
    style: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    season: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    gender: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text)
    colors: Mapped[list | None] = mapped_column(JSON)
    quality_score: Mapped[float | None] = mapped_column(nullable=True, index=True)
    quality_grade: Mapped[str | None] = mapped_column(String(2), nullable=True)
    quality_breakdown: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    embedding_id: Mapped[str | None] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    is_analyzed: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false", index=True)
    analyzed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    occasion: Mapped[str | None] = mapped_column(String(100), nullable=True)
    body_type_tags: Mapped[list | None] = mapped_column(JSON, nullable=True)
    weather_conditions: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    materials: Mapped[list | None] = mapped_column(JSON, nullable=True)
    ai_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    source: Mapped[str | None] = mapped_column(String(30), nullable=True, index=True)

    items: Mapped[list["OutfitItem"]] = relationship(
        back_populates="outfit", lazy="selectin",
        order_by="OutfitItem.layer_position",
    )

    @property
    def sorted_items(self) -> list["OutfitItem"]:
        return sorted(
            self.items,
            key=lambda i: (
                i.layer_position if i.layer_position is not None
                else _CATEGORY_ORDER.get(i.category.lower(), 99)
            ),
        )


class OutfitItem(Base):
    __tablename__ = "outfit_items"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    outfit_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("outfits.id", ondelete="CASCADE"), nullable=False, index=True
    )
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    image_url: Mapped[str | None] = mapped_column(String(512))
    color: Mapped[str | None] = mapped_column(String(50), nullable=True)
    material: Mapped[str | None] = mapped_column(String(100), nullable=True)
    fit: Mapped[str | None] = mapped_column(String(20), nullable=True)
    search_keywords: Mapped[list | None] = mapped_column(JSON, nullable=True)
    bounding_box: Mapped[dict | None] = mapped_column(JSON)
    embedding_id: Mapped[str | None] = mapped_column(String(64))
    layer_position: Mapped[int | None] = mapped_column(Integer, nullable=True)

    outfit: Mapped["Outfit"] = relationship(back_populates="items")
