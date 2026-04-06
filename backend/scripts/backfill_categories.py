"""
Backfill script: re-categorize all brand products using improved taxonomy.

Usage:
    cd backend && python3 scripts/backfill_categories.py
    (or inside Docker: python /app/scripts/backfill_categories.py)
"""
import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select, func
from shared.models.database import async_session_factory
from shared.models.product import MarketplaceProduct
from services.scraper_service.taxonomy import infer_taxonomy
from services.scraper_service.brand_scraper_base import BrandScraperBase

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("backfill_categories")

BATCH_SIZE = 500


async def main():
    async with async_session_factory() as session:
        total = await session.scalar(
            select(func.count()).select_from(MarketplaceProduct)
        )
        logger.info("Total products to re-categorize: %d", total)

        offset = 0
        updated = 0
        cat_stats: dict[str, int] = {}
        gender_stats: dict[str, int] = {}

        while offset < total:
            result = await session.execute(
                select(MarketplaceProduct)
                .order_by(MarketplaceProduct.id)
                .offset(offset)
                .limit(BATCH_SIZE)
            )
            products = result.scalars().all()
            if not products:
                break

            for product in products:
                old_cat = product.category
                old_gender = product.gender

                cat, gender, season = infer_taxonomy(
                    None,
                    product.name,
                    url=product.deep_link,
                    gender_hint=None,
                )

                attrs = product.attributes or {}
                if not attrs.get("colors") or not attrs.get("materials"):
                    new_attrs = BrandScraperBase.extract_attributes(
                        product.name,
                        "",
                        attrs.get("composition", "") or "",
                        cat,
                    )
                    merged = {**attrs, **{k: v for k, v in new_attrs.items() if v}}
                    if merged.get("colors") and not attrs.get("colors"):
                        attrs["colors"] = merged["colors"]
                    if merged.get("materials") and not attrs.get("materials"):
                        attrs["materials"] = merged["materials"]
                    if merged.get("fit") and not attrs.get("fit"):
                        attrs["fit"] = merged["fit"]
                    if merged.get("pattern") and not attrs.get("pattern"):
                        attrs["pattern"] = merged["pattern"]
                    product.attributes = attrs

                changed = False
                if cat != old_cat:
                    product.category = cat
                    changed = True
                if gender != old_gender:
                    product.gender = gender
                    changed = True
                if season != product.season:
                    product.season = season
                    changed = True

                if changed:
                    updated += 1

                cat_stats[cat] = cat_stats.get(cat, 0) + 1
                gender_stats[gender] = gender_stats.get(gender, 0) + 1

            await session.commit()
            offset += BATCH_SIZE
            logger.info("Processed %d / %d (updated: %d)", min(offset, total), total, updated)

    logger.info("")
    logger.info("=== BACKFILL COMPLETE ===")
    logger.info("Updated: %d / %d products", updated, total)
    logger.info("")
    logger.info("Categories:")
    for cat, count in sorted(cat_stats.items(), key=lambda x: -x[1]):
        logger.info("  %-20s: %d", cat, count)
    logger.info("")
    logger.info("Genders:")
    for g, count in sorted(gender_stats.items(), key=lambda x: -x[1]):
        logger.info("  %-10s: %d", g, count)


if __name__ == "__main__":
    asyncio.run(main())
