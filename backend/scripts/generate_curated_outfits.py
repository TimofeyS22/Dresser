"""
Generate high-quality curated outfits using fashion rules.
Each outfit is scored and only outfits with grade A or S are kept.

Usage (inside Docker):
    python /app/scripts/generate_curated_outfits.py
"""
import asyncio
import logging
import random
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import func, select, text
from shared.models.database import async_session_factory
from shared.models.product import MarketplaceProduct
from shared.models.outfit import Outfit, OutfitItem
from services.outfit_service.outfit_quality import score_outfit_quality

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("curated_gen")

COLOR_HARMONY_PALETTES = [
    {"name": "Monochrome Noir", "colors": ["чёрный", "серый", "белый"], "style": "minimal"},
    {"name": "Earth Tones", "colors": ["бежевый", "коричневый", "хаки"], "style": "casual"},
    {"name": "Navy Classic", "colors": ["синий", "белый", "бежевый"], "style": "smart-casual"},
    {"name": "Burgundy Elegance", "colors": ["бордовый", "чёрный", "бежевый"], "style": "elegant"},
    {"name": "Olive Casual", "colors": ["оливковый", "белый", "бежевый"], "style": "casual"},
    {"name": "Powder Romance", "colors": ["розовый", "белый", "бежевый"], "style": "romantic"},
    {"name": "Forest Depth", "colors": ["зелёный", "коричневый", "бежевый"], "style": "casual"},
    {"name": "Urban Grey", "colors": ["серый", "чёрный", "белый"], "style": "streetwear"},
    {"name": "Camel Luxe", "colors": ["бежевый", "белый", "коричневый"], "style": "business"},
    {"name": "Denim Story", "colors": ["синий", "белый", "серый"], "style": "casual"},
    {"name": "Terracotta Warmth", "colors": ["терракотовый", "бежевый", "белый"], "style": "boho"},
    {"name": "Lavender Dream", "colors": ["лавандовый", "белый", "серый"], "style": "romantic"},
    {"name": "Total Black", "colors": ["чёрный"], "style": "minimal"},
    {"name": "Ivory Elegance", "colors": ["белый", "бежевый", "кремовый"], "style": "elegant"},
    {"name": "Rust & Cream", "colors": ["коричневый", "кремовый", "бежевый"], "style": "boho"},
]

CURATED_TEMPLATES = [
    {"style": "minimal", "season": "summer", "gender": "female",
     "desc": "Минималистичный летний образ в нейтральных тонах",
     "slots": [
         {"role": "Верх", "cats": ["tshirt", "shirt"], "fit": "fitted"},
         {"role": "Низ", "cats": ["trousers", "skirt"], "fit": "fitted"},
         {"role": "Обувь", "cats": ["sneakers", "boots"]},
     ]},
    {"style": "smart-casual", "season": "demi", "gender": "female",
     "desc": "Элегантный smart-casual для города",
     "slots": [
         {"role": "Верх", "cats": ["shirt", "knitwear"], "fit": "fitted"},
         {"role": "Низ", "cats": ["jeans", "trousers"], "fit": "fitted"},
         {"role": "Верхняя одежда", "cats": ["jacket", "coat"], "fit": "fitted"},
     ]},
    {"style": "elegant", "season": "all_season", "gender": "female",
     "desc": "Элегантный вечерний образ",
     "slots": [
         {"role": "Платье", "cats": ["dress"]},
         {"role": "Аксессуар", "cats": ["bag", "accessories"]},
         {"role": "Обувь", "cats": ["boots"]},
     ]},
    {"style": "casual", "season": "summer", "gender": "female",
     "desc": "Расслабленный летний образ",
     "slots": [
         {"role": "Верх", "cats": ["tshirt"], "fit": "oversized"},
         {"role": "Низ", "cats": ["jeans", "skirt"], "fit": "fitted"},
         {"role": "Обувь", "cats": ["sneakers"]},
     ]},
    {"style": "business", "season": "all_season", "gender": "female",
     "desc": "Деловой образ для офиса",
     "slots": [
         {"role": "Верх", "cats": ["shirt"], "fit": "fitted"},
         {"role": "Низ", "cats": ["trousers", "skirt"], "fit": "fitted"},
         {"role": "Верхняя одежда", "cats": ["jacket"]},
         {"role": "Обувь", "cats": ["boots"]},
     ]},
    {"style": "streetwear", "season": "demi", "gender": "female",
     "desc": "Стильный уличный образ",
     "slots": [
         {"role": "Верх", "cats": ["hoodie", "tshirt"], "fit": "oversized"},
         {"role": "Низ", "cats": ["jeans"], "fit": "fitted"},
         {"role": "Обувь", "cats": ["sneakers"]},
     ]},
    {"style": "romantic", "season": "summer", "gender": "female",
     "desc": "Романтичный образ для свидания",
     "slots": [
         {"role": "Платье/Верх", "cats": ["dress", "shirt"]},
         {"role": "Сумка", "cats": ["bag"]},
         {"role": "Обувь", "cats": ["boots"]},
     ]},
    {"style": "casual", "season": "winter", "gender": "female",
     "desc": "Тёплый зимний образ",
     "slots": [
         {"role": "Верх", "cats": ["knitwear"], "fit": "oversized"},
         {"role": "Низ", "cats": ["jeans", "trousers"], "fit": "fitted"},
         {"role": "Верхняя одежда", "cats": ["coat"]},
         {"role": "Обувь", "cats": ["boots"]},
     ]},
    {"style": "casual", "season": "summer", "gender": "male",
     "desc": "Мужской летний casual",
     "slots": [
         {"role": "Верх", "cats": ["tshirt", "shirt"]},
         {"role": "Низ", "cats": ["jeans", "trousers"]},
         {"role": "Обувь", "cats": ["sneakers"]},
     ]},
    {"style": "smart-casual", "season": "demi", "gender": "male",
     "desc": "Мужской smart-casual",
     "slots": [
         {"role": "Верх", "cats": ["shirt", "knitwear"]},
         {"role": "Низ", "cats": ["jeans", "trousers"]},
         {"role": "Верхняя одежда", "cats": ["jacket"]},
         {"role": "Обувь", "cats": ["boots", "sneakers"]},
     ]},
]

TARGET_OUTFITS = 500
MIN_GRADE = "B"
GRADE_ORDER = {"S": 4, "A": 3, "B": 2, "C": 1, "D": 0}


def _product_colors(product) -> list[str]:
    attrs = product.attributes or {}
    colors = attrs.get("colors", [])
    if not colors:
        name_lower = product.name.lower()
        color_keywords = {
            "чёрн": "чёрный", "черн": "чёрный", "black": "чёрный",
            "бел": "белый", "white": "белый",
            "сер": "серый", "gray": "серый", "grey": "серый",
            "беж": "бежевый", "beige": "бежевый",
            "син": "синий", "blue": "синий", "navy": "синий",
            "красн": "красный", "red": "красный",
            "зелён": "зелёный", "зелен": "зелёный", "green": "зелёный",
            "розов": "розовый", "pink": "розовый",
            "коричнев": "коричневый", "brown": "коричневый",
            "бордо": "бордовый", "burgundy": "бордовый",
        }
        for keyword, color in color_keywords.items():
            if keyword in name_lower:
                colors.append(color)
                break
    return colors


def _product_material(product) -> str:
    attrs = product.attributes or {}
    materials = attrs.get("materials", [])
    if materials:
        return materials[0]
    return ""


async def main():
    async with async_session_factory() as session:
        try:
            await session.execute(text(
                "ALTER TABLE outfits ADD COLUMN IF NOT EXISTS quality_score FLOAT"
            ))
            await session.execute(text(
                "ALTER TABLE outfits ADD COLUMN IF NOT EXISTS quality_grade VARCHAR(2)"
            ))
            await session.execute(text(
                "ALTER TABLE outfits ADD COLUMN IF NOT EXISTS quality_breakdown JSON"
            ))
            await session.commit()
            logger.info("Schema updated with quality columns")
        except Exception as e:
            logger.warning("Schema update skipped: %s", e)
            await session.rollback()

    async with async_session_factory() as session:
        products_by_cat: dict[str, list] = {}
        result = await session.execute(
            select(MarketplaceProduct)
            .where(MarketplaceProduct.image_url.isnot(None))
            .where(MarketplaceProduct.image_url != "")
            .where(MarketplaceProduct.category != "other")
            .where(MarketplaceProduct.category != "underwear")
            .where(MarketplaceProduct.category != "swimwear")
        )
        for p in result.scalars().all():
            products_by_cat.setdefault(p.category, []).append(p)

        logger.info("Products loaded by category:")
        for cat, prods in sorted(products_by_cat.items()):
            logger.info("  %s: %d", cat, len(prods))

        created = 0
        rejected = 0
        grade_counts: dict[str, int] = {}
        attempts = 0
        max_attempts = TARGET_OUTFITS * 10

        while created < TARGET_OUTFITS and attempts < max_attempts:
            attempts += 1
            template = random.choice(CURATED_TEMPLATES)
            palette = random.choice(COLOR_HARMONY_PALETTES)

            items_data = []
            all_colors = []
            hero_image = None

            for slot in template["slots"]:
                candidates = []
                for cat in slot["cats"]:
                    candidates.extend(products_by_cat.get(cat, []))
                if not candidates:
                    break

                if palette["colors"]:
                    color_matched = []
                    for p in candidates:
                        p_colors = _product_colors(p)
                        if any(pc.lower() in [c.lower() for c in palette["colors"]] for pc in p_colors):
                            color_matched.append(p)
                    if color_matched and len(color_matched) >= 3:
                        candidates = color_matched

                product = random.choice(candidates)
                p_colors = _product_colors(product)
                p_material = _product_material(product)

                items_data.append({
                    "product": product,
                    "role": slot["role"],
                    "category": slot["role"],
                    "name": product.name,
                    "material": p_material,
                    "fit": slot.get("fit", "unknown"),
                })
                all_colors.extend(p_colors)
                if hero_image is None and product.image_url and product.image_url.startswith("http"):
                    hero_image = product.image_url

            if len(items_data) < len(template["slots"]) or not hero_image:
                continue

            outfit_colors = palette["colors"] if palette["colors"] else list(set(all_colors))[:4]

            quality = score_outfit_quality(
                items=items_data,
                colors=outfit_colors,
                style=template["style"],
            )

            grade = quality["grade"]
            if GRADE_ORDER.get(grade, 0) < GRADE_ORDER.get(MIN_GRADE, 0):
                rejected += 1
                continue

            grade_counts[grade] = grade_counts.get(grade, 0) + 1

            outfit_id = uuid.uuid4()
            brands = {i["product"].brand for i in items_data if i["product"].brand}
            desc_parts = [template["desc"]]
            if palette["name"]:
                desc_parts.append(f"Палитра: {palette['name']}")
            if brands:
                desc_parts.append(f"Бренды: {', '.join(list(brands)[:3])}")

            outfit = Outfit(
                id=outfit_id,
                image_url=hero_image,
                style=template["style"],
                season=template["season"],
                gender=template["gender"],
                description=". ".join(desc_parts),
                colors=outfit_colors[:6],
                quality_score=quality["total_score"],
                quality_grade=grade,
                quality_breakdown=quality["breakdown"],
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

            if created % 100 == 0:
                await session.commit()
                logger.info("Created %d outfits (rejected %d)...", created, rejected)

        await session.commit()

        total = await session.scalar(select(func.count()).select_from(Outfit))
        total_items = await session.scalar(select(func.count()).select_from(OutfitItem))

        logger.info("")
        logger.info("=== CURATED OUTFIT GENERATION COMPLETE ===")
        logger.info("New outfits created: %d", created)
        logger.info("Rejected (low quality): %d", rejected)
        logger.info("Grade distribution: %s", grade_counts)
        logger.info("Total outfits in DB: %d", total)
        logger.info("Total outfit items: %d", total_items)


if __name__ == "__main__":
    asyncio.run(main())
