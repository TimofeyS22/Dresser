"""Generate embeddings for products that don't have them yet."""
import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import httpx
from qdrant_client import AsyncQdrantClient
from qdrant_client.models import PointStruct
from sqlalchemy import select, func, or_

from shared.config.settings import settings
from shared.models.database import async_session_factory
from shared.models.product import MarketplaceProduct

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-7s | %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger("embed")


async def main():
    async with async_session_factory() as db:
        total = await db.scalar(select(func.count()).select_from(MarketplaceProduct))
        missing = await db.scalar(
            select(func.count()).select_from(MarketplaceProduct).where(
                or_(
                    MarketplaceProduct.embedding_id.is_(None),
                    MarketplaceProduct.embedding_id == "",
                )
            )
        )
        logger.info("Products: total=%d, missing embeddings=%d", total, missing)

        if not missing:
            logger.info("All products have embeddings")
            return

        query = (
            select(MarketplaceProduct)
            .where(or_(
                MarketplaceProduct.embedding_id.is_(None),
                MarketplaceProduct.embedding_id == "",
            ))
            .where(MarketplaceProduct.image_url.isnot(None))
            .where(MarketplaceProduct.image_url != "")
            .limit(5000)
        )
        products = (await db.execute(query)).scalars().all()
        logger.info("Will embed %d products", len(products))

    qdrant = AsyncQdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)
    generated = 0
    failed = 0

    for i, product in enumerate(products):
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                resp = await client.post(
                    f"{settings.EMBEDDING_GATEWAY_URL}/embed/url",
                    json={"url": product.image_url},
                )
                resp.raise_for_status()
                embedding = resp.json().get("embedding")

            if embedding:
                point = PointStruct(
                    id=str(product.id),
                    vector=embedding,
                    payload={
                        "product_id": str(product.id),
                        "marketplace": product.marketplace,
                        "name": product.name,
                        "brand": product.brand or "",
                        "price": product.price,
                    },
                )
                await qdrant.upsert(collection_name="product_embeddings", points=[point])

                async with async_session_factory() as db:
                    p = await db.get(MarketplaceProduct, product.id)
                    if p:
                        p.embedding_id = str(product.id)
                        await db.commit()
                generated += 1
        except Exception as e:
            failed += 1
            if failed <= 5:
                logger.warning("Failed for %s: %s", product.id, str(e)[:80])

        if (i + 1) % 50 == 0:
            logger.info("Progress: %d/%d (generated=%d, failed=%d)", i + 1, len(products), generated, failed)

    await qdrant.close()
    logger.info("=== EMBEDDING COMPLETE: generated=%d, failed=%d ===", generated, failed)


if __name__ == "__main__":
    asyncio.run(main())
