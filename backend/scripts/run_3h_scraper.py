"""
Standalone 3-hour brand scraper runner.

Runs all enabled brand scrapers (befree, zarina, 12storeez, oodji) sequentially
with high product limits and deduplication at the end.

Usage:
    cd backend && python scripts/run_3h_scraper.py
"""
import asyncio
import logging
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from services.scraper_service.scraper_manager import ScraperManager

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("run_3h_scraper")

MAX_RUNTIME_SECONDS = 3 * 60 * 60
MAX_PRODUCTS_PER_CATEGORY = 800
QUALITY_THRESHOLD = 0.3
PROFILE = "dev"

BRANDS = ["befree", "zarina", "12storeez", "oodji"]


async def run_brand(manager: ScraperManager, brand: str, deadline: float) -> dict:
    remaining = deadline - time.monotonic()
    if remaining < 60:
        logger.warning("Skipping %s — less than 60s remaining", brand)
        return {"brand": brand, "skipped": True, "reason": "time_limit"}

    logger.info("=" * 60)
    logger.info("Starting %s (%.0f min remaining)", brand, remaining / 60)
    logger.info("=" * 60)

    try:
        stats = await manager.run_marketplace_pipeline(
            marketplace=brand,
            max_products=MAX_PRODUCTS_PER_CATEGORY,
            profile=PROFILE,
            quality_threshold=QUALITY_THRESHOLD,
        )
        total_saved = sum(max(int(v), 0) for v in stats.values())
        logger.info(
            "%s done: %d categories, %d products saved",
            brand, len(stats), total_saved,
        )
        return {"brand": brand, "stats": stats, "total_saved": total_saved}
    except Exception as exc:
        logger.exception("Brand %s failed", brand)
        return {"brand": brand, "error": str(exc)}


async def main():
    started_at = datetime.now(timezone.utc)
    deadline = time.monotonic() + MAX_RUNTIME_SECONDS

    logger.info("=" * 60)
    logger.info("  DRESSER 3-HOUR BRAND SCRAPER")
    logger.info("  Started: %s UTC", started_at.strftime("%Y-%m-%d %H:%M:%S"))
    logger.info("  Brands: %s", ", ".join(BRANDS))
    logger.info("  Max products/category: %d", MAX_PRODUCTS_PER_CATEGORY)
    logger.info("  Time limit: %.0f hours", MAX_RUNTIME_SECONDS / 3600)
    logger.info("=" * 60)

    manager = ScraperManager()
    enabled = set(manager.enabled_marketplaces)
    active_brands = [b for b in BRANDS if b in enabled]

    if not active_brands:
        logger.error("No brands enabled. Check INGESTION_ENABLED_MARKETPLACES in .env")
        logger.info("Available: %s", sorted(enabled))
        return

    logger.info("Active brands: %s", ", ".join(active_brands))

    results = []
    for brand in active_brands:
        if time.monotonic() >= deadline:
            logger.warning("Time limit reached, stopping.")
            break
        result = await run_brand(manager, brand, deadline)
        results.append(result)

    logger.info("")
    logger.info("Running deduplication...")
    try:
        deduped = await manager.deduplicate_products()
        logger.info("Deduplication: %d products removed", deduped)
    except Exception:
        logger.exception("Deduplication failed")
        deduped = 0

    finished_at = datetime.now(timezone.utc)
    elapsed = (finished_at - started_at).total_seconds()

    logger.info("")
    logger.info("=" * 60)
    logger.info("  SCRAPER REPORT")
    logger.info("=" * 60)
    grand_total = 0
    for r in results:
        brand = r["brand"]
        if r.get("skipped"):
            logger.info("  %-15s SKIPPED (%s)", brand, r.get("reason", ""))
        elif r.get("error"):
            logger.info("  %-15s ERROR: %s", brand, r["error"][:80])
        else:
            saved = r.get("total_saved", 0)
            grand_total += saved
            cats = len(r.get("stats", {}))
            logger.info("  %-15s %d products (%d categories)", brand, saved, cats)

    logger.info("-" * 60)
    logger.info("  Total products:       %d", grand_total)
    logger.info("  Duplicates removed:   %d", deduped)
    logger.info("  Duration:             %.1f min", elapsed / 60)
    logger.info("  Started:              %s", started_at.strftime("%H:%M:%S"))
    logger.info("  Finished:             %s", finished_at.strftime("%H:%M:%S"))
    logger.info("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
