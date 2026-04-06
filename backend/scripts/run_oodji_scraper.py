"""
Standalone oodji scraper runner.
Usage: cd backend && python scripts/run_oodji_scraper.py
"""
import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from services.scraper_service.scraper_manager import ScraperManager

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("run_oodji")


async def main():
    manager = ScraperManager()
    logger.info("Starting oodji scraper...")
    try:
        stats = await manager.run_marketplace_pipeline(
            marketplace="oodji",
            max_products=1000,
            profile="dev",
            quality_threshold=0.3,
        )
        total = sum(max(int(v), 0) for v in stats.values())
        logger.info("Oodji done: %d categories, %d products", len(stats), total)
        for cat, count in stats.items():
            logger.info("  %s: %s", cat, count)
    except Exception:
        logger.exception("Oodji scraper failed")


if __name__ == "__main__":
    asyncio.run(main())
