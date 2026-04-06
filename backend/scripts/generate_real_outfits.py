"""
Generate real outfit records from product combinations in the database.
Each outfit uses actual product images and links real products as outfit items.

Usage: python /app/scripts/generate_real_outfits.py  (inside Docker)
"""
import asyncio
import logging
import random
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select, func
from shared.models.database import async_session_factory
from shared.models.product import MarketplaceProduct
from shared.models.outfit import Outfit, OutfitItem

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("gen_outfits")

OUTFIT_RECIPES = [
    {
        "style": "casual",
        "season": "summer",
        "gender": "female",
        "desc": "Лёгкий летний образ для прогулок и встреч с друзьями",
        "slots": [
            {"role": "Верх", "categories": ["tshirt", "shirt"]},
            {"role": "Низ", "categories": ["jeans", "skirt", "trousers"]},
        ],
    },
    {
        "style": "casual",
        "season": "demi",
        "gender": "female",
        "desc": "Уютный образ для прохладных дней",
        "slots": [
            {"role": "Верх", "categories": ["knitwear", "hoodie"]},
            {"role": "Низ", "categories": ["jeans", "trousers"]},
            {"role": "Верхняя одежда", "categories": ["jacket", "coat"]},
        ],
    },
    {
        "style": "business",
        "season": "all_season",
        "gender": "female",
        "desc": "Деловой образ для офиса и встреч",
        "slots": [
            {"role": "Верх", "categories": ["shirt"]},
            {"role": "Низ", "categories": ["trousers", "skirt"]},
            {"role": "Верхняя одежда", "categories": ["jacket", "coat"]},
        ],
    },
    {
        "style": "elegant",
        "season": "all_season",
        "gender": "female",
        "desc": "Элегантный вечерний образ",
        "slots": [
            {"role": "Платье", "categories": ["dress"]},
            {"role": "Аксессуар", "categories": ["bag", "accessories"]},
        ],
    },
    {
        "style": "streetwear",
        "season": "demi",
        "gender": "female",
        "desc": "Уличный стиль для города",
        "slots": [
            {"role": "Верх", "categories": ["hoodie", "tshirt"]},
            {"role": "Низ", "categories": ["jeans", "trousers"]},
            {"role": "Обувь", "categories": ["sneakers"]},
        ],
    },
    {
        "style": "minimal",
        "season": "summer",
        "gender": "female",
        "desc": "Минималистичный образ в нейтральных тонах",
        "slots": [
            {"role": "Верх", "categories": ["tshirt", "knitwear"]},
            {"role": "Низ", "categories": ["trousers", "skirt"]},
        ],
    },
    {
        "style": "romantic",
        "season": "summer",
        "gender": "female",
        "desc": "Романтичный образ для свидания",
        "slots": [
            {"role": "Платье/Верх", "categories": ["dress", "shirt"]},
            {"role": "Низ", "categories": ["skirt"]},
            {"role": "Сумка", "categories": ["bag"]},
        ],
    },
    {
        "style": "smart-casual",
        "season": "demi",
        "gender": "female",
        "desc": "Smart casual — между офисом и отдыхом",
        "slots": [
            {"role": "Верх", "categories": ["shirt", "knitwear"]},
            {"role": "Низ", "categories": ["jeans", "trousers"]},
        ],
    },
    {
        "style": "casual",
        "season": "winter",
        "gender": "female",
        "desc": "Тёплый зимний образ",
        "slots": [
            {"role": "Верх", "categories": ["knitwear"]},
            {"role": "Низ", "categories": ["jeans", "trousers"]},
            {"role": "Верхняя одежда", "categories": ["coat", "jacket"]},
            {"role": "Аксессуар", "categories": ["accessories"]},
        ],
    },
    {
        "style": "boho",
        "season": "summer",
        "gender": "female",
        "desc": "Богемный стиль для лета",
        "slots": [
            {"role": "Платье/Верх", "categories": ["dress", "shirt"]},
            {"role": "Аксессуар", "categories": ["bag", "accessories"]},
        ],
    },
]

TARGET_OUTFITS = 200


async def main():
    async with async_session_factory() as session:
        existing = await session.scalar(select(func.count()).select_from(Outfit))
        logger.info("Existing outfits: %d", existing)

        products_by_cat: dict[str, list] = {}
        result = await session.execute(
            select(MarketplaceProduct)
            .where(MarketplaceProduct.image_url.isnot(None))
            .where(MarketplaceProduct.image_url != "")
            .where(MarketplaceProduct.category != "other")
            .where(MarketplaceProduct.category != "underwear")
        )
        for product in result.scalars().all():
            products_by_cat.setdefault(product.category, []).append(product)

        logger.info("Products by category:")
        for cat, prods in sorted(products_by_cat.items()):
            logger.info("  %s: %d", cat, len(prods))

        created = 0
        attempts = 0
        max_attempts = TARGET_OUTFITS * 5

        while created < TARGET_OUTFITS and attempts < max_attempts:
            attempts += 1
            recipe = random.choice(OUTFIT_RECIPES)

            items_data = []
            all_colors = []
            hero_image = None

            for slot in recipe["slots"]:
                candidates = []
                for cat in slot["categories"]:
                    candidates.extend(products_by_cat.get(cat, []))
                if not candidates:
                    break

                product = random.choice(candidates)
                items_data.append({
                    "product": product,
                    "role": slot["role"],
                })
                colors = (product.attributes or {}).get("colors", [])
                all_colors.extend(colors)

                if hero_image is None and product.image_url.startswith("http"):
                    hero_image = product.image_url

            if len(items_data) < len(recipe["slots"]) or not hero_image:
                continue

            outfit_id = uuid.uuid4()
            desc_parts = [recipe["desc"]]
            brands = set()
            for item in items_data:
                p = item["product"]
                if p.brand:
                    brands.add(p.brand)
            if brands:
                desc_parts.append(f"Бренды: {', '.join(list(brands)[:3])}")
            if all_colors:
                unique_colors = list(set(all_colors))[:4]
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
                outfit_item = OutfitItem(
                    id=uuid.uuid4(),
                    outfit_id=outfit_id,
                    category=item["role"],
                    name=p.name[:200],
                    image_url=p.image_url,
                )
                session.add(outfit_item)

            created += 1
            if created % 50 == 0:
                await session.commit()
                logger.info("Created %d outfits...", created)

        await session.commit()

        total = await session.scalar(select(func.count()).select_from(Outfit))
        total_items = await session.scalar(select(func.count()).select_from(OutfitItem))
        logger.info("")
        logger.info("=== OUTFIT GENERATION COMPLETE ===")
        logger.info("New outfits created: %d", created)
        logger.info("Total outfits in DB: %d", total)
        logger.info("Total outfit items:  %d", total_items)


if __name__ == "__main__":
    asyncio.run(main())
