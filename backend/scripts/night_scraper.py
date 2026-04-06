"""
Night scraper: runs brand scrapers + WB scraper in cycles for up to MAX_HOURS.
After each cycle, generates new outfit combinations from fresh products.
Deduplicates at the end.

Usage (inside Docker):
    python /app/scripts/night_scraper.py

Logs to stdout + /tmp/night_scraper.log
"""
import asyncio
import logging
import random
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import func, select
from shared.models.database import async_session_factory
from shared.models.product import MarketplaceProduct
from shared.models.outfit import Outfit, OutfitItem

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("/tmp/night_scraper.log", mode="a"),
    ],
)
logger = logging.getLogger("night_scraper")

MAX_HOURS = 10
WB_PRODUCTS_PER_CATEGORY = 300
BRAND_PRODUCT_LIMIT = 2000
OUTFIT_BATCH_SIZE = 100

OUTFIT_RECIPES = [
    {"style": "casual", "season": "summer", "gender": "female", "desc": "Лёгкий летний образ",
     "slots": [{"role": "Верх", "cats": ["tshirt", "shirt"]}, {"role": "Низ", "cats": ["jeans", "skirt", "trousers"]}]},
    {"style": "casual", "season": "demi", "gender": "female", "desc": "Уютный демисезонный образ",
     "slots": [{"role": "Верх", "cats": ["knitwear", "hoodie"]}, {"role": "Низ", "cats": ["jeans", "trousers"]}, {"role": "Верхняя одежда", "cats": ["jacket", "coat"]}]},
    {"style": "business", "season": "all_season", "gender": "female", "desc": "Деловой образ",
     "slots": [{"role": "Верх", "cats": ["shirt"]}, {"role": "Низ", "cats": ["trousers", "skirt"]}, {"role": "Верхняя одежда", "cats": ["jacket"]}]},
    {"style": "elegant", "season": "all_season", "gender": "female", "desc": "Элегантный вечерний образ",
     "slots": [{"role": "Платье", "cats": ["dress"]}, {"role": "Аксессуар", "cats": ["bag", "accessories"]}]},
    {"style": "streetwear", "season": "demi", "gender": "female", "desc": "Уличный стиль",
     "slots": [{"role": "Верх", "cats": ["hoodie", "tshirt"]}, {"role": "Низ", "cats": ["jeans", "trousers"]}, {"role": "Обувь", "cats": ["sneakers"]}]},
    {"style": "minimal", "season": "summer", "gender": "female", "desc": "Минималистичный образ",
     "slots": [{"role": "Верх", "cats": ["tshirt", "knitwear"]}, {"role": "Низ", "cats": ["trousers", "skirt"]}]},
    {"style": "romantic", "season": "summer", "gender": "female", "desc": "Романтичный образ",
     "slots": [{"role": "Платье/Верх", "cats": ["dress", "shirt"]}, {"role": "Сумка", "cats": ["bag"]}]},
    {"style": "smart-casual", "season": "demi", "gender": "female", "desc": "Smart casual",
     "slots": [{"role": "Верх", "cats": ["shirt", "knitwear"]}, {"role": "Низ", "cats": ["jeans", "trousers"]}]},
    {"style": "casual", "season": "winter", "gender": "female", "desc": "Тёплый зимний образ",
     "slots": [{"role": "Верх", "cats": ["knitwear"]}, {"role": "Низ", "cats": ["jeans", "trousers"]}, {"role": "Верхняя одежда", "cats": ["coat", "jacket"]}]},
    {"style": "boho", "season": "summer", "gender": "female", "desc": "Богемный стиль",
     "slots": [{"role": "Платье/Верх", "cats": ["dress", "shirt"]}, {"role": "Аксессуар", "cats": ["bag", "accessories"]}]},
    {"style": "casual", "season": "summer", "gender": "male", "desc": "Мужской летний образ",
     "slots": [{"role": "Верх", "cats": ["tshirt", "shirt"]}, {"role": "Низ", "cats": ["jeans", "trousers"]}, {"role": "Обувь", "cats": ["sneakers"]}]},
    {"style": "smart-casual", "season": "demi", "gender": "male", "desc": "Мужской smart casual",
     "slots": [{"role": "Верх", "cats": ["shirt", "knitwear"]}, {"role": "Низ", "cats": ["jeans", "trousers"]}, {"role": "Верхняя одежда", "cats": ["jacket"]}]},
    {"style": "streetwear", "season": "demi", "gender": "male", "desc": "Мужской уличный стиль",
     "slots": [{"role": "Верх", "cats": ["hoodie", "tshirt"]}, {"role": "Низ", "cats": ["jeans"]}, {"role": "Обувь", "cats": ["sneakers"]}]},
]


async def run_brand_scrapers():
    """Run all brand site scrapers."""
    from services.scraper_service.scraper_manager import ScraperManager
    manager = ScraperManager()

    brands = ["befree", "zarina", "oodji", "lime", "sela", "tvoe", "ostin", "love_republic"]
    results = {}
    for brand in brands:
        try:
            logger.info(">>> Scraping brand: %s (limit %d)", brand, BRAND_PRODUCT_LIMIT)
            stats = await manager.run_marketplace_pipeline(
                brand, max_products=BRAND_PRODUCT_LIMIT
            )
            results[brand] = stats
            saved = stats.get("saved", stats.get("new_objects", "?"))
            logger.info("<<< %s done: saved=%s", brand, saved)
        except Exception as e:
            logger.error("Brand %s failed: %s", brand, e)
            results[brand] = {"error": str(e)}
        await asyncio.sleep(5)
    return results


async def run_wb_scraper():
    """Run Wildberries scraper across all categories."""
    from services.scraper_service.wb_scraper import WildberriesScraper, WB_CATEGORIES
    scraper = WildberriesScraper()

    total_saved = 0
    total_errors = 0
    categories_done = 0

    cats = list(WB_CATEGORIES.items())
    random.shuffle(cats)

    for cat_key, query in cats:
        try:
            logger.info(">>> WB category: %s (%s), limit=%d", cat_key, query, WB_PRODUCTS_PER_CATEGORY)
            stats = await scraper.scrape_category(cat_key, query, max_products=WB_PRODUCTS_PER_CATEGORY)
            saved = stats.get("saved", 0)
            total_saved += saved
            categories_done += 1
            logger.info("<<< WB %s: saved=%d, total_saved=%d", cat_key, saved, total_saved)
        except Exception as e:
            logger.error("WB %s failed: %s", cat_key, e)
            total_errors += 1
        await asyncio.sleep(random.uniform(3, 8))

    return {
        "total_saved": total_saved,
        "categories_done": categories_done,
        "errors": total_errors,
    }


async def generate_outfits(target: int = OUTFIT_BATCH_SIZE):
    """Generate outfit combinations from products in DB."""
    async with async_session_factory() as session:
        products_by_cat: dict[str, list] = {}
        result = await session.execute(
            select(MarketplaceProduct)
            .where(MarketplaceProduct.image_url.isnot(None))
            .where(MarketplaceProduct.image_url != "")
            .where(MarketplaceProduct.category != "other")
            .where(MarketplaceProduct.category != "underwear")
        )
        for p in result.scalars().all():
            products_by_cat.setdefault(p.category, []).append(p)

        created = 0
        attempts = 0
        max_attempts = target * 5

        while created < target and attempts < max_attempts:
            attempts += 1
            recipe = random.choice(OUTFIT_RECIPES)
            items_data = []
            all_colors = []
            hero_image = None

            for slot in recipe["slots"]:
                candidates = []
                for cat in slot["cats"]:
                    candidates.extend(products_by_cat.get(cat, []))
                if not candidates:
                    break
                product = random.choice(candidates)
                items_data.append({"product": product, "role": slot["role"]})
                colors = (product.attributes or {}).get("colors", [])
                all_colors.extend(colors)
                if hero_image is None and product.image_url and product.image_url.startswith("http"):
                    hero_image = product.image_url

            if len(items_data) < len(recipe["slots"]) or not hero_image:
                continue

            outfit_id = uuid.uuid4()
            brands = {i["product"].brand for i in items_data if i["product"].brand}
            desc_parts = [recipe["desc"]]
            if brands:
                desc_parts.append(f"Бренды: {', '.join(list(brands)[:3])}")
            unique_colors = list(set(all_colors))[:4]
            if unique_colors:
                desc_parts.append(f"Цвета: {', '.join(unique_colors)}")

            outfit = Outfit(
                id=outfit_id,
                image_url=hero_image,
                style=recipe["style"],
                season=recipe["season"],
                gender=recipe["gender"],
                description=". ".join(desc_parts),
                colors=list(set(all_colors))[:6] if all_colors else None,
            )
            session.add(outfit)

            for item in items_data:
                p = item["product"]
                session.add(OutfitItem(
                    id=uuid.uuid4(),
                    outfit_id=outfit_id,
                    category=item["role"],
                    name=p.name[:200],
                    image_url=p.image_url,
                ))
            created += 1

        await session.commit()
        logger.info("Generated %d new outfits", created)
        return created


async def deduplicate():
    """Remove duplicate products."""
    from services.scraper_service.scraper_manager import ScraperManager
    manager = ScraperManager()
    removed = await manager.deduplicate_products()
    logger.info("Deduplication removed %d products", removed)
    return removed


async def log_stats(label: str):
    async with async_session_factory() as session:
        products = await session.scalar(select(func.count()).select_from(MarketplaceProduct))
        outfits = await session.scalar(select(func.count()).select_from(Outfit))
        items = await session.scalar(select(func.count()).select_from(OutfitItem))
        logger.info("[%s] Products: %d | Outfits: %d | Outfit items: %d", label, products, outfits, items)
        return {"products": products, "outfits": outfits, "items": items}


async def main():
    start_time = time.time()
    deadline = start_time + MAX_HOURS * 3600

    logger.info("=" * 60)
    logger.info("NIGHT SCRAPER STARTED — will run for up to %d hours", MAX_HOURS)
    logger.info("=" * 60)

    before = await log_stats("BEFORE")
    cycle = 0

    while time.time() < deadline:
        cycle += 1
        elapsed_h = (time.time() - start_time) / 3600
        remaining_h = MAX_HOURS - elapsed_h
        logger.info("")
        logger.info("=" * 50)
        logger.info("CYCLE %d | Elapsed: %.1fh | Remaining: %.1fh", cycle, elapsed_h, remaining_h)
        logger.info("=" * 50)

        if time.time() >= deadline:
            break

        logger.info("--- Phase 1: Brand scrapers ---")
        try:
            brand_results = await run_brand_scrapers()
            for brand, res in brand_results.items():
                logger.info("  %s: %s", brand, res)
        except Exception as e:
            logger.error("Brand scrapers phase failed: %s", e)

        if time.time() >= deadline:
            break

        logger.info("--- Phase 2: Wildberries scraper ---")
        try:
            wb_results = await run_wb_scraper()
            logger.info("  WB results: %s", wb_results)
        except Exception as e:
            logger.error("WB scraper phase failed: %s", e)

        if time.time() >= deadline:
            break

        logger.info("--- Phase 3: Generate outfits ---")
        try:
            new_outfits = await generate_outfits(target=OUTFIT_BATCH_SIZE)
            logger.info("  New outfits: %d", new_outfits)
        except Exception as e:
            logger.error("Outfit generation failed: %s", e)

        await log_stats(f"CYCLE {cycle} END")

        if time.time() >= deadline:
            break

        pause = random.uniform(30, 120)
        logger.info("Sleeping %.0fs before next cycle...", pause)
        await asyncio.sleep(pause)

    logger.info("")
    logger.info("=" * 60)
    logger.info("NIGHT SCRAPER FINISHING — running deduplication")
    logger.info("=" * 60)

    try:
        removed = await deduplicate()
    except Exception as e:
        logger.error("Deduplication failed: %s", e)

    after = await log_stats("AFTER")

    elapsed_total = (time.time() - start_time) / 3600
    logger.info("")
    logger.info("=" * 60)
    logger.info("NIGHT SCRAPER COMPLETE")
    logger.info("  Total time: %.1f hours", elapsed_total)
    logger.info("  Cycles completed: %d", cycle)
    logger.info("  Products: %d -> %d (+%d)", before["products"], after["products"], after["products"] - before["products"])
    logger.info("  Outfits:  %d -> %d (+%d)", before["outfits"], after["outfits"], after["outfits"] - before["outfits"])
    logger.info("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
