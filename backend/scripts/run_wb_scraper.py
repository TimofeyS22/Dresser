"""
Extended Wildberries scraper runner.
Runs all WB categories with high product limits.

Usage:
    cd backend && python scripts/run_wb_scraper.py
    (or inside Docker: python /app/scripts/run_wb_scraper.py)
"""
import asyncio
import logging
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from services.scraper_service.wb_scraper import WildberriesScraper, WB_CATEGORIES

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("run_wb")

MAX_PRODUCTS_PER_CATEGORY = 200
MAX_RUNTIME_SECONDS = 3 * 60 * 60


async def main():
    started_at = datetime.now(timezone.utc)
    deadline = time.monotonic() + MAX_RUNTIME_SECONDS

    logger.info("=" * 60)
    logger.info("  WILDBERRIES EXTENDED SCRAPER")
    logger.info("  Started: %s UTC", started_at.strftime("%Y-%m-%d %H:%M:%S"))
    logger.info("  Categories: %d", len(WB_CATEGORIES))
    logger.info("  Max products/category: %d", MAX_PRODUCTS_PER_CATEGORY)
    logger.info("=" * 60)

    scraper = WildberriesScraper()
    grand_total = 0

    for cat_key, cat_query in WB_CATEGORIES.items():
        remaining = deadline - time.monotonic()
        if remaining < 60:
            logger.warning("Time limit reached, stopping.")
            break

        logger.info("-" * 40)
        logger.info("Category: %s (%s) — %.0f min remaining", cat_key, cat_query, remaining / 60)

        try:
            products = await scraper.scrape_category(
                category=cat_key,
                max_products=MAX_PRODUCTS_PER_CATEGORY,
                quality_threshold=0.3,
            )
            stats = scraper._last_category_stats.get(cat_key, {})
            saved = stats.get("saved", 0)
            grand_total += saved
            logger.info("  Saved: %d / %d fetched", saved, len(products))
        except Exception:
            logger.exception("Category %s failed", cat_key)

    finished_at = datetime.now(timezone.utc)
    elapsed = (finished_at - started_at).total_seconds()

    logger.info("")
    logger.info("=" * 60)
    logger.info("  WB SCRAPER REPORT")
    logger.info("  Total saved:  %d", grand_total)
    logger.info("  Duration:     %.1f min", elapsed / 60)
    logger.info("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
