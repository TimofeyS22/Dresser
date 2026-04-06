"""
Run the Pinterest outfit scraper.

Usage (inside Docker):
    python /app/scripts/run_pinterest_scraper.py [--max-pins 80] [--categories casual_women_summer,streetwear_men]
"""
import asyncio
import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import func, select
from shared.models.database import async_session_factory
from shared.models.outfit import Outfit, OutfitItem
from services.scraper_service.pinterest_scraper import PinterestScraper, CATEGORIES

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("pinterest_runner")


async def log_stats(label: str):
    async with async_session_factory() as session:
        outfits = await session.scalar(select(func.count()).select_from(Outfit))
        items = await session.scalar(select(func.count()).select_from(OutfitItem))

        styles = (await session.execute(
            select(Outfit.style, func.count())
            .group_by(Outfit.style)
            .order_by(func.count().desc())
        )).all()

        logger.info("=== %s ===", label)
        logger.info("Total outfits: %d | Total items: %d", outfits or 0, items or 0)
        for style, count in styles:
            logger.info("  %s: %d", style, count)


async def main(max_pins: int, category_filter: list[str] | None):
    await log_stats("BEFORE PINTEREST SCRAPING")

    scraper = PinterestScraper()

    if category_filter:
        cats = {k: v for k, v in CATEGORIES.items() if k in category_filter}
        if not cats:
            logger.error("No matching categories found. Available: %s", list(CATEGORIES.keys()))
            return
        logger.info("Running %d filtered categories", len(cats))
    else:
        cats = None
        logger.info("Running all %d categories", len(CATEGORIES))

    stats = await scraper.run_full_pipeline(
        categories=cats,
        max_pins_per_category=max_pins,
    )

    total_scraped = sum(s["scraped"] for s in stats.values())
    total_saved = sum(s["saved"] for s in stats.values())
    total_errors = sum(s["errors"] for s in stats.values())

    logger.info("")
    logger.info("=== PINTEREST SCRAPING RESULTS ===")
    logger.info("Categories processed: %d", len(stats))
    logger.info("Total pins scraped: %d", total_scraped)
    logger.info("Total outfits saved: %d", total_saved)
    logger.info("Total errors: %d", total_errors)
    logger.info("")

    best = sorted(stats.items(), key=lambda x: x[1]["saved"], reverse=True)[:10]
    logger.info("Top categories by saved:")
    for cat, s in best:
        logger.info("  %s: scraped=%d saved=%d", cat, s["scraped"], s["saved"])

    await log_stats("AFTER PINTEREST SCRAPING")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-pins", type=int, default=80, help="Max pins per category")
    parser.add_argument("--categories", type=str, default="", help="Comma-separated category keys")
    args = parser.parse_args()

    cat_filter = [c.strip() for c in args.categories.split(",") if c.strip()] if args.categories else None
    asyncio.run(main(args.max_pins, cat_filter))
