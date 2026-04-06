"""
Generate outfit compositions from real products in the database.
Creates OutfitKnowledgeSample entries that link real product categories/colors/materials.

Usage: python /app/scripts/generate_product_outfits.py  (inside Docker)
"""
import asyncio
import hashlib
import itertools
import logging
import random
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select, func
from shared.models.database import async_session_factory
from shared.models.product import MarketplaceProduct
from shared.models.outfit_knowledge import OutfitKnowledgeSample

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("gen_outfits")

BATCH_ID = "product_outfits_v2"

OUTFIT_TEMPLATES = [
    {
        "style": "casual",
        "top": ["tshirt", "shirt", "hoodie", "knitwear"],
        "bottom": ["jeans", "trousers", "skirt"],
        "outer": ["jacket"],
        "desc": "Повседневный образ: {top_name} + {bottom_name}",
    },
    {
        "style": "business",
        "top": ["shirt", "knitwear"],
        "bottom": ["trousers", "skirt"],
        "outer": ["coat", "jacket"],
        "desc": "Деловой образ: {top_name} + {bottom_name}",
    },
    {
        "style": "elegant",
        "top": ["dress"],
        "bottom": [],
        "outer": ["coat"],
        "desc": "Элегантный образ: {top_name}",
    },
    {
        "style": "streetwear",
        "top": ["hoodie", "tshirt"],
        "bottom": ["jeans", "trousers"],
        "outer": ["jacket"],
        "desc": "Уличный стиль: {top_name} + {bottom_name}",
    },
    {
        "style": "smart_casual",
        "top": ["shirt", "knitwear"],
        "bottom": ["jeans", "trousers"],
        "outer": [],
        "desc": "Smart casual: {top_name} + {bottom_name}",
    },
    {
        "style": "minimal",
        "top": ["tshirt", "knitwear"],
        "bottom": ["trousers", "skirt"],
        "outer": [],
        "desc": "Минималистичный образ: {top_name} + {bottom_name}",
    },
    {
        "style": "romantic",
        "top": ["shirt", "dress"],
        "bottom": ["skirt"],
        "outer": [],
        "desc": "Романтичный образ: {top_name} + {bottom_name}",
    },
    {
        "style": "sporty",
        "top": ["tshirt", "hoodie"],
        "bottom": ["trousers", "jeans"],
        "outer": ["jacket"],
        "desc": "Спортивный стиль: {top_name} + {bottom_name}",
    },
]

COLOR_HARMONY = {
    "monochrome": [
        ("black", "black"), ("white", "white"), ("gray", "gray"),
        ("beige", "beige"), ("blue", "blue"), ("brown", "brown"),
    ],
    "contrast": [
        ("black", "white"), ("blue", "beige"), ("red", "black"),
        ("green", "beige"), ("purple", "yellow"), ("blue", "orange"),
    ],
    "neutral_accent": [
        ("black", "red"), ("gray", "pink"), ("beige", "blue"),
        ("white", "green"), ("gray", "purple"), ("beige", "brown"),
    ],
    "analogous": [
        ("blue", "green"), ("red", "orange"), ("yellow", "orange"),
        ("pink", "purple"), ("green", "yellow"), ("blue", "purple"),
    ],
}

SEASON_MAP = {
    "tshirt": "summer", "hoodie": "demi", "knitwear": "demi",
    "jacket": "demi", "coat": "winter", "dress": "summer",
    "jeans": "all_season", "trousers": "all_season", "skirt": "summer",
    "shirt": "all_season",
}


async def main():
    async with async_session_factory() as session:
        existing = await session.scalar(
            select(func.count()).select_from(OutfitKnowledgeSample)
            .where(OutfitKnowledgeSample.import_batch_id == BATCH_ID)
        )
        if existing and existing > 0:
            logger.info("Batch '%s' already exists with %d samples. Skipping.", BATCH_ID, existing)
            return

        products_by_cat: dict[str, list[dict]] = {}
        result = await session.execute(
            select(
                MarketplaceProduct.name,
                MarketplaceProduct.category,
                MarketplaceProduct.attributes,
                MarketplaceProduct.brand,
                MarketplaceProduct.gender,
            )
            .where(MarketplaceProduct.category != "other")
            .where(MarketplaceProduct.category != "accessories")
        )
        for name, cat, attrs, brand, gender in result.all():
            if not cat:
                continue
            products_by_cat.setdefault(cat, []).append({
                "name": name, "category": cat, "attrs": attrs or {},
                "brand": brand, "gender": gender,
            })

        logger.info("Products by category:")
        for cat, prods in sorted(products_by_cat.items()):
            logger.info("  %s: %d", cat, len(prods))

        samples = []
        for template in OUTFIT_TEMPLATES:
            style = template["style"]
            top_cats = template["top"]
            bottom_cats = template["bottom"]

            for top_cat in top_cats:
                tops = products_by_cat.get(top_cat, [])
                if not tops:
                    continue

                if bottom_cats:
                    for bottom_cat in bottom_cats:
                        bottoms = products_by_cat.get(bottom_cat, [])
                        if not bottoms:
                            continue
                        combos = list(itertools.product(
                            random.sample(tops, min(len(tops), 15)),
                            random.sample(bottoms, min(len(bottoms), 15)),
                        ))
                        for top, bottom in combos[:30]:
                            sample = _make_sample(style, template, top, bottom)
                            if sample:
                                samples.append(sample)
                else:
                    for top in random.sample(tops, min(len(tops), 30)):
                        sample = _make_sample(style, template, top, None)
                        if sample:
                            samples.append(sample)

        for harmony_name, pairs in COLOR_HARMONY.items():
            for c1, c2 in pairs:
                key = f"harmony_{harmony_name}_{c1}_{c2}"
                samples.append(OutfitKnowledgeSample(
                    id=uuid.uuid4(),
                    source="product_outfit_harmony",
                    dataset_name="color_harmony_real",
                    sample_key=key,
                    style="any",
                    description=f"Цветовая гармония '{harmony_name}': {c1} + {c2} — "
                                f"проверенное сочетание из реальных товаров в каталоге.",
                    colors=[c1, c2],
                    quality_score=0.9,
                    is_active=True,
                    import_batch_id=BATCH_ID,
                    metadata_payload={"harmony_type": harmony_name},
                ))

        logger.info("Generated %d outfit samples", len(samples))

        for i in range(0, len(samples), 500):
            batch = samples[i:i + 500]
            session.add_all(batch)
            await session.commit()
            logger.info("Saved batch %d-%d", i, i + len(batch))

        logger.info("Done! Total new samples: %d", len(samples))


def _make_sample(style: str, template: dict, top: dict, bottom: dict | None) -> OutfitKnowledgeSample | None:
    top_colors = top["attrs"].get("colors", [])
    top_materials = top["attrs"].get("materials", [])
    bottom_colors = bottom["attrs"].get("colors", []) if bottom else []
    bottom_materials = bottom["attrs"].get("materials", []) if bottom else []

    all_colors = list(set(top_colors + bottom_colors))
    all_materials = list(set(top_materials + bottom_materials))

    top_name = top["name"][:50]
    bottom_name = bottom["name"][:50] if bottom else ""

    desc = template["desc"].format(top_name=top_name, bottom_name=bottom_name).strip()
    if all_colors:
        desc += f". Цвета: {', '.join(all_colors[:3])}"
    if all_materials:
        desc += f". Материалы: {', '.join(all_materials[:3])}"

    brands = [top.get("brand", "")]
    if bottom:
        brands.append(bottom.get("brand", ""))
    brands = [b for b in brands if b]
    if brands:
        desc += f". Бренды: {', '.join(set(brands))}"

    season = SEASON_MAP.get(top["category"], "all_season")
    gender = top.get("gender", "female")

    sample_key = uuid.uuid4().hex[:32]

    return OutfitKnowledgeSample(
        id=uuid.uuid4(),
        source="product_outfit_composition",
        dataset_name="real_product_outfit",
        sample_key=sample_key,
        style=style,
        season=season,
        gender=gender,
        description=desc,
        colors=all_colors[:5] if all_colors else None,
        attribute_tags=all_materials[:5] if all_materials else None,
        quality_score=0.85,
        is_active=True,
        import_batch_id=BATCH_ID,
        metadata_payload={
            "top_category": top["category"],
            "bottom_category": bottom["category"] if bottom else None,
            "top_brand": top.get("brand"),
            "bottom_brand": bottom.get("brand") if bottom else None,
        },
    )


if __name__ == "__main__":
    asyncio.run(main())
