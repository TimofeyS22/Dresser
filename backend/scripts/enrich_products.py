"""
Enrich product attributes: improve color/material detection, fix 'other' categories.

Usage: python /app/scripts/enrich_products.py  (inside Docker)
"""
import asyncio
import logging
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select, func
from shared.models.database import async_session_factory
from shared.models.product import MarketplaceProduct
from services.scraper_service.taxonomy import infer_taxonomy

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("enrich")

BATCH_SIZE = 500

EXTENDED_COLORS = {
    "black": ["черн", "чёрн", "black", "noir", "угольн", "антрацит"],
    "white": ["бел", "white", "молочн", "слоновой кости", "ivory", "снежн", "экрю", "ecru"],
    "beige": ["беж", "cream", "крем", "песочн", "карамел", "нюд", "nude", "camel", "камел", "латте"],
    "gray": ["сер", "gray", "grey", "стальн", "графит", "мелан", "пепельн", "дымчат"],
    "blue": ["син", "blue", "navy", "голуб", "индиго", "деним", "лазурн", "васильк", "кобальт",
             "сапфир", "аквамарин", "бирюз", "морск"],
    "red": ["красн", "red", "бордо", "burgundy", "алый", "вишн", "малин", "рубин", "гранат",
            "марсала", "wine", "клюкв"],
    "green": ["зелен", "green", "хаки", "khaki", "оливк", "изумруд", "мятн", "фисташк",
              "салатов", "травян", "бутылочн", "болотн"],
    "pink": ["розов", "pink", "фукс", "коралл", "пудр", "лосос", "персик", "peach",
             "пыльн роз", "пион", "маджент"],
    "brown": ["корич", "brown", "кофе", "шоколад", "какао", "табак", "ореховый", "каштан",
              "терракот", "охр", "рыж", "медн", "бронз"],
    "purple": ["фиолет", "purple", "сирен", "лаванд", "лилов", "баклажан", "аметист",
               "сливов", "ежевичн", "виноград"],
    "yellow": ["желт", "yellow", "горчич", "лимон", "золот", "gold", "янтарн", "шафран",
               "канарееч", "солнечн", "медов"],
    "orange": ["оранж", "orange", "терракот", "рыж", "абрикос", "мандарин", "тыквен",
               "морковн", "ржав"],
    "multicolor": ["принт", "цветн", "разноцветн", "мульти", "пестр", "яркий"],
}

EXTENDED_MATERIALS = {
    "cotton": ["хлопок", "cotton", "хлопк", "хб", "деним", "джинс", "denim", "батист",
               "поплин", "сатин", "фланел"],
    "linen": ["лен", "linen", "льнян"],
    "wool": ["шерсть", "wool", "кашемир", "cashmere", "мерино", "твид", "фетр",
             "драп", "букле", "шерстян"],
    "viscose": ["вискоз", "viscose", "модал", "modal", "тенсел", "tencel", "лиоцелл"],
    "polyester": ["полиэстер", "polyester", "полиамид", "нейлон", "nylon", "синтетик"],
    "leather": ["кожа", "leather", "замша", "suede", "кожан", "экокож", "нубук"],
    "silk": ["шелк", "silk", "атлас", "satin", "шифон", "chiffon", "органз", "крепдешин"],
    "knit": ["трикотаж", "вязан", "knit", "джерси", "jersey", "интерлок", "рибан"],
    "synthetic": ["акрил", "acrylic", "эластан", "elastane", "спандекс", "spandex",
                  "лайкра", "lycra", "микрофибр"],
    "fur": ["мех", "fur", "шуб", "норк"],
    "down": ["пух", "down", "утеплител", "синтепон", "холлофайбер"],
}

EXTRA_CATEGORY_KEYWORDS = {
    "tshirt": ("топ ", "кроп", "майк", "лонгслив", "поло", "водолазк"),
    "shirt": ("сорочк", "туник"),
    "trousers": ("бриджи", "капри", "комбинезон", "джоггер", "карго"),
    "knitwear": ("жилет вязан", "кофт", "бадлон"),
    "jacket": ("анорак", "ветровк", "косух", "пиджак", "жакет", "блейзер"),
    "coat": ("тренч", "макинтош"),
    "accessories": ("шарф", "шапк", "перчатк", "ремен", "очк", "серьг", "колье",
                    "браслет", "кольц", "заколк", "носк", "колготк", "зонт",
                    "платок", "палантин", "бижутер", "брошь", "подвеск", "цеп",
                    "кепк", "бейсболк", "панам", "берет", "повязк", "резинк"),
    "bag": ("клатч", "шопер", "тоут", "кросс-боди", "поясн сумк", "рюкзак",
            "портфел", "саквояж", "несессер"),
    "underwear": ("бюстгальтер", "лифчик", "трус", "пижам", "халат", "корсет",
                  "боди", "комбинац", "сорочк ночн", "пеньюар"),
    "swimwear": ("купальн", "плавк", "бикини", "парео"),
    "suit": ("костюм", "комплект"),
    "hoodie": ("свитшот", "толстовк", "олимпийк"),
    "dress": ("комбинезон", "ромпер"),
}


def detect_colors(text: str) -> list[str]:
    found = []
    for label, kws in EXTENDED_COLORS.items():
        if any(kw in text for kw in kws):
            found.append(label)
    return sorted(set(found))


def detect_materials(text: str) -> list[str]:
    found = []
    for label, kws in EXTENDED_MATERIALS.items():
        if any(kw in text for kw in kws):
            found.append(label)
    return sorted(set(found))


def reclassify_other(name_lower: str) -> str | None:
    for cat, kws in EXTRA_CATEGORY_KEYWORDS.items():
        if any(kw in name_lower for kw in kws):
            return cat
    return None


async def main():
    async with async_session_factory() as session:
        total = await session.scalar(select(func.count()).select_from(MarketplaceProduct))
        logger.info("Total products: %d", total)

        offset = 0
        enriched_color = 0
        enriched_material = 0
        reclassified = 0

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

            for p in products:
                attrs = dict(p.attributes) if p.attributes else {}
                name_lower = (p.name or "").lower().replace("ё", "е")
                changed = False

                if not attrs.get("colors"):
                    colors = detect_colors(name_lower)
                    if colors:
                        attrs["colors"] = colors
                        changed = True
                        enriched_color += 1

                if not attrs.get("materials"):
                    materials = detect_materials(name_lower)
                    if materials:
                        attrs["materials"] = materials
                        changed = True
                        enriched_material += 1

                if p.category == "other":
                    new_cat = reclassify_other(name_lower)
                    if new_cat:
                        p.category = new_cat
                        reclassified += 1
                        changed = True

                if changed:
                    p.attributes = attrs

            await session.commit()
            offset += BATCH_SIZE
            logger.info("Processed %d / %d", min(offset, total), total)

    logger.info("")
    logger.info("=== ENRICHMENT COMPLETE ===")
    logger.info("Colors enriched:    %d products", enriched_color)
    logger.info("Materials enriched: %d products", enriched_material)
    logger.info("Reclassified:       %d products (from 'other')", reclassified)

    async with async_session_factory() as session:
        has_color = 0
        has_material = 0
        has_both = 0
        result = await session.execute(select(MarketplaceProduct.attributes))
        for (attrs,) in result.all():
            if not attrs:
                continue
            c = bool(attrs.get("colors"))
            m = bool(attrs.get("materials"))
            if c:
                has_color += 1
            if m:
                has_material += 1
            if c and m:
                has_both += 1
        t = await session.scalar(select(func.count()).select_from(MarketplaceProduct))
        logger.info("")
        logger.info("Final coverage:")
        logger.info("  Color:    %d/%d (%d%%)", has_color, t, has_color * 100 // max(t, 1))
        logger.info("  Material: %d/%d (%d%%)", has_material, t, has_material * 100 // max(t, 1))
        logger.info("  Both:     %d/%d (%d%%)", has_both, t, has_both * 100 // max(t, 1))

        other_cnt = await session.scalar(
            select(func.count()).select_from(MarketplaceProduct)
            .where(MarketplaceProduct.category == "other")
        )
        logger.info("  Remaining 'other': %d", other_cnt)


if __name__ == "__main__":
    asyncio.run(main())
