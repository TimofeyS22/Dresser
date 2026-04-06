"""One-off script to remove non-clothing junk products from DB and Qdrant.

Run inside the app container:
    docker exec backend-app-1 python3 /app/scripts/cleanup_junk_products.py
"""
import asyncio
import logging
import sys

from sqlalchemy import delete, func, or_, select, text

sys.path.insert(0, "/app")

from shared.config.settings import settings  # noqa: E402
from shared.models.database import async_session_factory  # noqa: E402
from shared.models.product import MarketplaceProduct  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("cleanup")

APPAREL_CATEGORIES = {
    "dress", "shirt", "trousers", "jeans", "skirt", "jacket", "coat",
    "tshirt", "knitwear", "hoodie", "sneakers", "boots", "bag",
    "outerwear", "suit", "accessories", "underwear", "swimwear",
}

JUNK_NAME_KEYWORDS = (
    "салфетк", "парфюм", "духи", "туалетн", "крем", "косметик",
    "шампун", "гель для", "мыло", "дезодорант", "маск для лица",
    "чехол", "телефон", "книг", "блокнот", "ручка шарик",
    "свеч", "ваз", "статуэтк", "игрушк", "конструктор",
    "бытов", "посуд", "кастрюл", "сковород", "ободок",
)


async def main():
    async with async_session_factory() as session:
        total_q = await session.execute(select(func.count(MarketplaceProduct.id)))
        total = total_q.scalar() or 0
        logger.info("Total products in DB: %d", total)

        junk_name_conditions = [
            MarketplaceProduct.name.ilike(f"%{kw}%") for kw in JUNK_NAME_KEYWORDS
        ]
        junk_by_name = select(MarketplaceProduct.id).where(or_(*junk_name_conditions))

        junk_by_category = select(MarketplaceProduct.id).where(
            MarketplaceProduct.category.isnot(None),
            ~MarketplaceProduct.category.in_(APPAREL_CATEGORIES),
            MarketplaceProduct.category != "",
        )

        junk_name_count = await session.execute(
            select(func.count()).select_from(junk_by_name.subquery())
        )
        junk_cat_count = await session.execute(
            select(func.count()).select_from(junk_by_category.subquery())
        )
        logger.info(
            "Junk by name keywords: %d, by wrong category: %d",
            junk_name_count.scalar() or 0,
            junk_cat_count.scalar() or 0,
        )

        combined = select(MarketplaceProduct.id).where(
            or_(
                or_(*junk_name_conditions),
                MarketplaceProduct.category.isnot(None).__and__(
                    ~MarketplaceProduct.category.in_(APPAREL_CATEGORIES)
                ).__and__(
                    MarketplaceProduct.category != ""
                ),
            )
        )

        junk_ids_result = await session.execute(combined)
        junk_ids = [str(row[0]) for row in junk_ids_result.all()]
        logger.info("Total unique junk products to delete: %d", len(junk_ids))

        if not junk_ids:
            logger.info("Nothing to clean up.")
            return

        if len(junk_ids) > total * 0.3:
            logger.warning(
                "Safety: refusing to delete more than 30%% of products (%d / %d). Review manually.",
                len(junk_ids), total,
            )
            return

        from qdrant_client import QdrantClient

        qdrant = QdrantClient(
            host=settings.QDRANT_HOST,
            port=settings.QDRANT_PORT,
        )
        collection = settings.QDRANT_PRODUCT_COLLECTION

        batch_size = 100
        deleted_qdrant = 0
        for i in range(0, len(junk_ids), batch_size):
            batch = junk_ids[i : i + batch_size]
            try:
                qdrant.delete(
                    collection_name=collection,
                    points_selector={
                        "filter": {
                            "must": [
                                {"key": "product_id", "match": {"any": batch}}
                            ]
                        }
                    },
                )
                deleted_qdrant += len(batch)
            except Exception as e:
                logger.warning("Qdrant delete batch failed: %s", e)

        logger.info("Deleted %d product vectors from Qdrant", deleted_qdrant)

        from uuid import UUID

        uuid_junk_ids = [UUID(jid) for jid in junk_ids]
        for i in range(0, len(uuid_junk_ids), batch_size):
            batch = uuid_junk_ids[i : i + batch_size]
            await session.execute(
                text("DELETE FROM price_history WHERE product_id = ANY(:ids)"),
                {"ids": batch},
            )
            await session.execute(
                delete(MarketplaceProduct).where(MarketplaceProduct.id.in_(batch))
            )
        await session.commit()

        logger.info("Deleted %d junk products from DB", len(junk_ids))


if __name__ == "__main__":
    asyncio.run(main())
