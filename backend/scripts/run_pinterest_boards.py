"""
Scrape curated Pinterest fashion boards for high-quality outfit images.

Uses the pinterest-dl library's ApiScraper to fetch pins from public boards
known for quality fashion content, then saves them as Outfit records.

Usage (inside Docker):
    python /app/scripts/run_pinterest_boards.py [--max-per-board 60]
"""
import asyncio
import argparse
import logging
import random
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import func, select
from shared.models.database import async_session_factory
from shared.models.outfit import Outfit, OutfitItem

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("pinterest_boards")

FASHION_BOARDS = [
    # ── Verified working boards (tested 2026-03) ──

    # ═══════════════════════════════════════════════
    # Female — Street Style & General
    # ═══════════════════════════════════════════════
    {"url": "https://www.pinterest.com/voguemagazine/street-style/", "style": "streetwear", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/whowhatwear/street-style/", "style": "smart-casual", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/whowhatwear/outfit-ideas/", "style": "casual", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/whowhatwear/work-outfits/", "style": "business", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/whowhatwear/casual-outfits/", "style": "casual", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/revolve/date-night-outfits/", "style": "romantic", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/revolve/festival-outfits/", "style": "boho", "gender": "female", "season": "summer"},
    {"url": "https://www.pinterest.com/revolve/vacation-outfits/", "style": "casual", "gender": "female", "season": "summer"},

    # ═══════════════════════════════════════════════
    # Female — Brand Boards
    # ═══════════════════════════════════════════════
    {"url": "https://www.pinterest.com/hm/spring-fashion/", "style": "casual", "gender": "female", "season": "spring"},
    {"url": "https://www.pinterest.com/hm/summer-fashion/", "style": "casual", "gender": "female", "season": "summer"},
    {"url": "https://www.pinterest.com/hm/winter-fashion/", "style": "casual", "gender": "female", "season": "winter"},
    {"url": "https://www.pinterest.com/nordstrom/trend-shop/", "style": "smart-casual", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/nordstrom/work-style/", "style": "business", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/nordstrom/date-night/", "style": "romantic", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/asos/asos-outfits/", "style": "casual", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/mango/woman/", "style": "elegant", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/cosstores/women/", "style": "minimal", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/nastygal/outfit-inspo/", "style": "streetwear", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/zaboraveronika/my-style/", "style": "minimal", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/theeverygirl_/outfit-inspiration/", "style": "smart-casual", "gender": "female", "season": "all_season"},

    # ═══════════════════════════════════════════════
    # Female — Influencer & Editorial
    # ═══════════════════════════════════════════════
    {"url": "https://www.pinterest.com/voguemagazine/fashion/", "style": "elegant", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/harpersbazaarus/best-dressed/", "style": "elegant", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/elleusa/fashion/", "style": "smart-casual", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/marieclairemag/fashion/", "style": "elegant", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/stylebop/outfit-inspiration/", "style": "smart-casual", "gender": "female", "season": "all_season"},

    # ═══════════════════════════════════════════════
    # Female — Seasonal
    # ═══════════════════════════════════════════════
    {"url": "https://www.pinterest.com/whowhatwear/fall-outfits/", "style": "smart-casual", "gender": "female", "season": "autumn"},
    {"url": "https://www.pinterest.com/whowhatwear/spring-outfits/", "style": "casual", "gender": "female", "season": "spring"},
    {"url": "https://www.pinterest.com/whowhatwear/summer-outfits/", "style": "casual", "gender": "female", "season": "summer"},
    {"url": "https://www.pinterest.com/whowhatwear/winter-outfits/", "style": "casual", "gender": "female", "season": "winter"},

    # ═══════════════════════════════════════════════
    # Male
    # ═══════════════════════════════════════════════
    {"url": "https://www.pinterest.com/hm/men-s-fashion/", "style": "casual", "gender": "male", "season": "all_season"},
    {"url": "https://www.pinterest.com/nordstrom/men-s-style/", "style": "smart-casual", "gender": "male", "season": "all_season"},
    {"url": "https://www.pinterest.com/mrporter/style/", "style": "elegant", "gender": "male", "season": "all_season"},
    {"url": "https://www.pinterest.com/asos/asos-menswear/", "style": "casual", "gender": "male", "season": "all_season"},
    {"url": "https://www.pinterest.com/zaboraveronika/men-s-style/", "style": "minimal", "gender": "male", "season": "all_season"},
    {"url": "https://www.pinterest.com/gaborfriedrich/men-s-fashion/", "style": "smart-casual", "gender": "male", "season": "all_season"},
    {"url": "https://www.pinterest.com/hespokestyle/outfit-grids/", "style": "smart-casual", "gender": "male", "season": "all_season"},

    # ═══════════════════════════════════════════════
    # Unisex / Niche Styles
    # ═══════════════════════════════════════════════
    {"url": "https://www.pinterest.com/urbanoutfitters/outfit-inspo/", "style": "streetwear", "gender": "unisex", "season": "all_season"},
    {"url": "https://www.pinterest.com/freepeople/outfit-ideas/", "style": "boho", "gender": "female", "season": "all_season"},

    # ═══════════════════════════════════════════════
    # Additional Brand + Style Boards (2026 expansion)
    # ═══════════════════════════════════════════════
    {"url": "https://www.pinterest.com/zaboraveronika/autumn-outfits/", "style": "smart-casual", "gender": "female", "season": "autumn"},
    {"url": "https://www.pinterest.com/revolve/casual-style/", "style": "casual", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/nordstrom/casual-style/", "style": "casual", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/zara/woman/", "style": "smart-casual", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/uniqlo/outfits/", "style": "minimal", "gender": "unisex", "season": "all_season"},
    {"url": "https://www.pinterest.com/aritzia/outfit-inspo/", "style": "minimal", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/everlane/outfit-ideas/", "style": "minimal", "gender": "unisex", "season": "all_season"},
    {"url": "https://www.pinterest.com/thereformation/outfits/", "style": "romantic", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/abercrombie/outfit-inspo/", "style": "casual", "gender": "unisex", "season": "all_season"},
    {"url": "https://www.pinterest.com/allsaintsltd/outfit-inspiration/", "style": "grunge", "gender": "unisex", "season": "all_season"},
    {"url": "https://www.pinterest.com/ralphlauren/men-s-style/", "style": "preppy", "gender": "male", "season": "all_season"},
    {"url": "https://www.pinterest.com/ralphlauren/women-s-style/", "style": "preppy", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/jcrew/women-s-outfits/", "style": "smart-casual", "gender": "female", "season": "all_season"},
    {"url": "https://www.pinterest.com/levis/outfits/", "style": "casual", "gender": "unisex", "season": "all_season"},
    {"url": "https://www.pinterest.com/stories_official/women/", "style": "elegant", "gender": "female", "season": "all_season"},

    # ═══════════════════════════════════════════════
    # Male — expanded seasonal
    # ═══════════════════════════════════════════════
    {"url": "https://www.pinterest.com/hm/men-s-summer/", "style": "casual", "gender": "male", "season": "summer"},
    {"url": "https://www.pinterest.com/hm/men-s-winter/", "style": "casual", "gender": "male", "season": "winter"},
    {"url": "https://www.pinterest.com/mrporter/casual-style/", "style": "smart-casual", "gender": "male", "season": "all_season"},
]


def scrape_board_sync(board_url: str, max_pins: int) -> list[dict]:
    """Synchronous wrapper around pinterest-dl ApiScraper."""
    from pinterest_dl.scrapers.api_scraper import ApiScraper

    scraper = ApiScraper(timeout=15, verbose=False, max_retries=3, retry_delay=3.0)
    try:
        results = scraper.scrape(
            board_url,
            num=max_pins,
            delay=random.uniform(1.5, 3.0),
            min_resolution=(300, 300),
        )
        pins = []
        for media in results:
            if not media.src:
                continue
            pins.append({
                "pin_id": str(media.id),
                "image_url": media.src,
                "pin_url": media.origin or "",
                "description": media.alt or "",
                "resolution": media.resolution,
            })
        return pins
    except Exception as e:
        logger.error("Failed to scrape board %s: %s", board_url, e)
        return []


async def save_outfit(pin: dict, board_meta: dict) -> uuid.UUID | None:
    image_url = pin.get("image_url", "")
    if not image_url:
        return None

    async with async_session_factory() as session:
        existing = await session.scalar(
            select(func.count()).select_from(Outfit)
            .where(Outfit.image_url == image_url)
        )
        if (existing or 0) > 0:
            return None

        outfit_id = uuid.uuid4()
        outfit = Outfit(
            id=outfit_id,
            image_url=image_url,
            style=board_meta["style"],
            season=board_meta["season"],
            gender=board_meta["gender"],
            description=pin.get("description", "")[:500] or None,
            colors=None,
        )
        session.add(outfit)
        await session.commit()
    return outfit_id


async def log_stats(label: str):
    async with async_session_factory() as session:
        total = await session.scalar(select(func.count()).select_from(Outfit))
        items = await session.scalar(select(func.count()).select_from(OutfitItem))
        styles = (await session.execute(
            select(Outfit.style, func.count())
            .group_by(Outfit.style)
            .order_by(func.count().desc())
        )).all()
        logger.info("=== %s ===", label)
        logger.info("Total outfits: %d | Items: %d", total or 0, items or 0)
        for style, count in styles:
            logger.info("  %s: %d", style, count)


async def main(max_per_board: int):
    await log_stats("BEFORE SCRAPING")

    boards = list(FASHION_BOARDS)
    random.shuffle(boards)

    total_scraped = 0
    total_saved = 0

    for i, board in enumerate(boards, 1):
        url = board["url"]
        logger.info("[%d/%d] Scraping: %s (%s / %s)", i, len(boards), url, board["style"], board["gender"])

        loop = asyncio.get_event_loop()
        pins = await loop.run_in_executor(None, scrape_board_sync, url, max_per_board)

        scraped = len(pins)
        saved = 0
        for pin in pins:
            outfit_id = await save_outfit(pin, board)
            if outfit_id:
                saved += 1

        total_scraped += scraped
        total_saved += saved
        logger.info("  -> scraped=%d, saved=%d (new)", scraped, saved)

        pause = random.uniform(8.0, 20.0)
        logger.info("  Pausing %.1fs before next board...", pause)
        await asyncio.sleep(pause)

    logger.info("")
    logger.info("=== PINTEREST BOARD SCRAPING COMPLETE ===")
    logger.info("Boards processed: %d", len(boards))
    logger.info("Total pins scraped: %d", total_scraped)
    logger.info("Total new outfits saved: %d", total_saved)

    await log_stats("AFTER SCRAPING")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-per-board", type=int, default=40, help="Max pins per board (56 boards × 40 = 2240 potential)")
    args = parser.parse_args()
    asyncio.run(main(args.max_per_board))
