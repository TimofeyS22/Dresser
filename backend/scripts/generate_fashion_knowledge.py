#!/usr/bin/env python3
"""Generate expert-level fashion knowledge JSONL files for AI stylist training.

Usage:
    python -m scripts.generate_fashion_knowledge [--output-dir artifacts/knowledge] [--domain all]

Domains: color, material, capsule, style, body, seasonal, outfits, all
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import logging
import random
import sys
from pathlib import Path
from typing import Any

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

random.seed(42)

# =====================================================================
#  SHARED DATA
# =====================================================================

STYLES = [
    "casual", "smart_casual", "business", "formal", "streetwear",
    "minimalist", "romantic", "bohemian", "sporty", "grunge", "preppy", "avant_garde",
]
SEASONS = ["spring", "summer", "autumn", "winter"]
GENDERS = ["female", "male", "unisex"]
OCCASIONS = [
    "office", "date_night", "brunch", "wedding_guest", "travel", "gym",
    "evening_out", "business_meeting", "casual_friday", "vacation",
    "theater", "gallery_opening", "weekend_walk", "party", "interview",
]
BODY_TYPES = [
    "hourglass", "pear", "apple", "rectangle",
    "inverted_triangle", "athletic", "petite", "plus_size",
]

ALL_COLORS = {
    "black": "#000000", "white": "#FFFFFF", "navy": "#000080", "gray": "#808080",
    "charcoal": "#36454F", "beige": "#F5F5DC", "cream": "#FFFDD0", "ivory": "#FFFFF0",
    "camel": "#C19A6B", "tan": "#D2B48C", "brown": "#8B4513", "chocolate": "#7B3F00",
    "cognac": "#9F381D", "burgundy": "#800020", "wine": "#722F37", "red": "#FF0000",
    "coral": "#FF7F50", "salmon": "#FA8072", "pink": "#FFC0CB", "blush": "#DE5D83",
    "fuchsia": "#FF00FF", "mauve": "#E0B0FF", "lavender": "#E6E6FA", "lilac": "#C8A2C8",
    "purple": "#800080", "plum": "#8E4585", "violet": "#7F00FF", "royal_blue": "#4169E1",
    "cobalt": "#0047AB", "sky_blue": "#87CEEB", "teal": "#008080", "turquoise": "#40E0D0",
    "mint": "#3EB489", "sage": "#BCB88A", "olive": "#808000", "khaki": "#C3B091",
    "forest_green": "#228B22", "emerald": "#50C878", "green": "#008000", "lime": "#BFFF00",
    "yellow": "#FFFF00", "mustard": "#FFDB58", "gold": "#FFD700", "amber": "#FFBF00",
    "orange": "#FF8C00", "rust": "#B7410E", "terracotta": "#E2725B", "peach": "#FFCBA4",
    "taupe": "#483C32", "sand": "#C2B280", "silver": "#C0C0C0", "pewter": "#96A8A1",
}

NEUTRALS = ["black", "white", "gray", "charcoal", "navy", "beige", "cream", "ivory", "camel", "tan", "taupe", "sand"]

MATERIALS = {
    "cotton": {"weight": "light-medium", "formality": "casual", "seasons": ["spring", "summer"], "texture": "matte"},
    "linen": {"weight": "light", "formality": "casual", "seasons": ["summer"], "texture": "matte-textured"},
    "silk": {"weight": "light", "formality": "formal", "seasons": ["spring", "summer"], "texture": "shiny"},
    "satin": {"weight": "light-medium", "formality": "formal", "seasons": ["all"], "texture": "shiny"},
    "chiffon": {"weight": "ultra-light", "formality": "dressy", "seasons": ["spring", "summer"], "texture": "sheer"},
    "wool": {"weight": "medium-heavy", "formality": "smart", "seasons": ["autumn", "winter"], "texture": "matte"},
    "cashmere": {"weight": "medium", "formality": "luxury", "seasons": ["autumn", "winter"], "texture": "soft-matte"},
    "merino": {"weight": "medium", "formality": "smart", "seasons": ["autumn", "winter", "spring"], "texture": "soft"},
    "tweed": {"weight": "heavy", "formality": "smart", "seasons": ["autumn", "winter"], "texture": "textured"},
    "flannel": {"weight": "medium", "formality": "casual", "seasons": ["autumn", "winter"], "texture": "soft-matte"},
    "denim": {"weight": "medium-heavy", "formality": "casual", "seasons": ["all"], "texture": "matte-textured"},
    "leather": {"weight": "heavy", "formality": "edgy-smart", "seasons": ["autumn", "winter", "spring"], "texture": "smooth-shiny"},
    "suede": {"weight": "medium", "formality": "smart", "seasons": ["autumn", "spring"], "texture": "matte-soft"},
    "velvet": {"weight": "medium-heavy", "formality": "dressy", "seasons": ["autumn", "winter"], "texture": "plush"},
    "corduroy": {"weight": "medium", "formality": "casual-smart", "seasons": ["autumn", "winter"], "texture": "ridged"},
    "jersey": {"weight": "light-medium", "formality": "casual", "seasons": ["all"], "texture": "stretch"},
    "knit": {"weight": "medium", "formality": "casual", "seasons": ["autumn", "winter"], "texture": "textured"},
    "organza": {"weight": "light", "formality": "formal", "seasons": ["spring", "summer"], "texture": "sheer-structured"},
    "lace": {"weight": "light", "formality": "romantic-dressy", "seasons": ["spring", "summer"], "texture": "openwork"},
    "neoprene": {"weight": "medium", "formality": "sporty-modern", "seasons": ["all"], "texture": "structured"},
    "polyester": {"weight": "light-medium", "formality": "varies", "seasons": ["all"], "texture": "smooth"},
    "viscose": {"weight": "light", "formality": "casual-smart", "seasons": ["spring", "summer"], "texture": "draped"},
    "twill": {"weight": "medium", "formality": "smart", "seasons": ["all"], "texture": "diagonal"},
    "gabardine": {"weight": "medium", "formality": "formal", "seasons": ["autumn", "winter", "spring"], "texture": "smooth-structured"},
    "crepe": {"weight": "light-medium", "formality": "dressy", "seasons": ["all"], "texture": "crinkled"},
    "sequin": {"weight": "medium", "formality": "evening", "seasons": ["all"], "texture": "sparkle"},
    "fur_faux": {"weight": "heavy", "formality": "luxury-statement", "seasons": ["winter"], "texture": "plush"},
    "down": {"weight": "light-warm", "formality": "casual-sporty", "seasons": ["winter"], "texture": "quilted"},
}


def _key(source: str, *parts: str) -> str:
    raw = ":".join([source] + list(parts))
    return hashlib.md5(raw.encode()).hexdigest()[:16]


def _sample(
    source: str,
    dataset_name: str,
    sample_key: str,
    *,
    style: str | None = None,
    season: str | None = None,
    gender: str | None = None,
    description: str = "",
    colors: list[str] | None = None,
    body_type_tags: list[str] | None = None,
    attribute_tags: list[str] | None = None,
    metadata: dict | None = None,
    quality_score: float = 0.7,
) -> dict:
    return {
        "source": source,
        "dataset_name": dataset_name,
        "sample_key": sample_key,
        "style": style,
        "season": season,
        "gender": gender,
        "description": description,
        "colors": colors,
        "body_type_tags": body_type_tags,
        "attribute_tags": attribute_tags,
        "metadata": metadata or {},
        "quality_score": round(quality_score, 3),
    }


# =====================================================================
#  DOMAIN 1: COLOR THEORY & HARMONY
# =====================================================================

HARMONY_TYPES = {
    "monochromatic": "Один цвет в разных оттенках и насыщенности. Создаёт элегантный, целостный образ с глубиной через вариации одного тона.",
    "analogous": "Соседние цвета на цветовом круге. Гармоничное, мягкое сочетание без резких контрастов — идеально для спокойного, уравновешенного образа.",
    "complementary": "Противоположные цвета на круге. Высокий контраст и энергия — для смелых, выразительных образов.",
    "split_complementary": "Цвет + два соседних к его комплементарному. Контрастно, но мягче чистого комплемента — универсальнее для повседневных образов.",
    "triadic": "Три цвета, равноудалённых на круге. Яркая, сбалансированная палитра — требует осторожности с пропорциями (60-30-10).",
    "analogous_complementary": "Пара аналоговых + один комплементарный акцент. Основа спокойная, акцент — яркий. Профессиональный приём стилистов.",
    "neutral_accent": "Нейтральная база (чёрный, белый, серый, бежевый) + один яркий акцент. Безошибочная стратегия для создания стильных образов.",
}

MONOCHROMATIC_PALETTES = {
    "blue_mono": (["navy", "cobalt", "royal_blue", "sky_blue"], "Синяя гамма: от тёмного к светлому. Благородно и универсально для делового и casual стиля."),
    "green_mono": (["forest_green", "emerald", "sage", "mint"], "Зелёная гамма: от глубокого изумрудного до мятного. Свежесть и природная элегантность."),
    "brown_mono": (["chocolate", "cognac", "camel", "tan"], "Коричневая гамма: тёплая и уютная. Идеальна для осенних образов и casual шика."),
    "pink_mono": (["fuchsia", "blush", "pink", "mauve"], "Розовая гамма: от насыщенного к нежному. Женственность и современный романтизм."),
    "gray_mono": (["charcoal", "gray", "silver", "pewter"], "Серая гамма: минимализм и городская элегантность. Основа smart casual гардероба."),
    "purple_mono": (["plum", "purple", "violet", "lavender"], "Фиолетовая гамма: роскошь и глубина. От вечернего выхода до креативного casual."),
    "red_mono": (["burgundy", "wine", "red", "coral"], "Красная гамма: от глубокого бордо до живого коралла. Энергия и уверенность."),
    "beige_mono": (["taupe", "sand", "camel", "cream"], "Бежевая гамма: нюдовая палитра. Изысканная простота и французский шик."),
}

ANALOGOUS_PALETTES = {
    "warm_earth": (["rust", "terracotta", "amber", "mustard"], "Тёплые земляные тона — гармония осенних красок природы."),
    "ocean": (["navy", "teal", "turquoise", "mint"], "Палитра океана — от глубины до бирюзового мелководья."),
    "sunset": (["red", "coral", "orange", "amber"], "Палитра заката — тёплая, энергичная, романтичная."),
    "garden": (["emerald", "sage", "olive", "khaki"], "Садовая палитра — естественная зелень с землистыми акцентами."),
    "berry": (["burgundy", "plum", "fuchsia", "mauve"], "Ягодная палитра — глубокие, сочные тона для осени и зимы."),
    "ice": (["sky_blue", "lavender", "mint", "silver"], "Ледяная палитра — холодные, свежие тона для лета и зимы."),
    "spice": (["cognac", "rust", "terracotta", "sand"], "Пряная палитра — тёплые, уютные тона с характером."),
    "forest": (["forest_green", "olive", "khaki", "brown"], "Лесная палитра — глубокая, природная, мужественная."),
}

COMPLEMENTARY_PALETTES = {
    "blue_orange": (["navy", "cobalt", "orange", "amber"], "Синий + оранжевый — классическая пара с энергичным контрастом."),
    "purple_yellow": (["purple", "plum", "mustard", "gold"], "Фиолетовый + жёлтый — королевский контраст, роскошь и яркость."),
    "red_green": (["burgundy", "wine", "emerald", "forest_green"], "Красный + зелёный — в приглушённых тонах это элегантный, не рождественский дуэт."),
    "teal_coral": (["teal", "turquoise", "coral", "salmon"], "Бирюзовый + коралловый — свежая летняя пара с тропическим настроением."),
    "navy_rust": (["navy", "charcoal", "rust", "terracotta"], "Тёмно-синий + ржавый — мужественный, осенний контраст."),
    "plum_olive": (["plum", "mauve", "olive", "sage"], "Сливовый + оливковый — неочевидная пара с богемным характером."),
}

NEUTRAL_ACCENT_RULES = {
    "black_red": (["black"], ["red"], "Чёрный + красный: классика power dressing. Уверенность и элегантность."),
    "black_white": (["black"], ["white"], "Чёрный + белый: абсолютная графичность. Работает всегда и везде."),
    "navy_white": (["navy"], ["white"], "Тёмно-синий + белый: морская свежесть. Основа летнего гардероба."),
    "beige_black": (["beige", "camel"], ["black"], "Бежевый + чёрный: утончённый контраст. Парижский шик."),
    "gray_yellow": (["gray", "charcoal"], ["mustard", "yellow"], "Серый + горчичный: современный городской акцент. Оживляет нейтральность."),
    "cream_navy": (["cream", "ivory"], ["navy"], "Кремовый + тёмно-синий: мягкий контраст. Элегантность без напряжения."),
    "black_emerald": (["black"], ["emerald"], "Чёрный + изумрудный: роскошь и глубина. Вечерний и smart casual."),
    "white_cobalt": (["white"], ["cobalt", "royal_blue"], "Белый + кобальт: свежесть и чёткость. Летний smart look."),
    "beige_burgundy": (["beige", "cream"], ["burgundy"], "Бежевый + бордо: тёплый, осенний шик. Романтика и зрелость."),
    "charcoal_blush": (["charcoal", "gray"], ["blush", "pink"], "Серый + румяный розовый: современная мягкость. Идеально для женственного smart casual."),
    "black_gold": (["black"], ["gold", "amber"], "Чёрный + золото: вечерняя роскошь и гламур без лишнего."),
    "navy_camel": (["navy"], ["camel", "tan"], "Тёмно-синий + кэмел: британская классика. Безупречный деловой стиль."),
    "white_terracotta": (["white", "cream"], ["terracotta", "rust"], "Белый + терракота: средиземноморское тепло. Летний и весенний must-have."),
    "gray_lavender": (["gray"], ["lavender", "lilac"], "Серый + лавандовый: утончённая нежность. Женственный минимализм."),
    "black_fuchsia": (["black"], ["fuchsia"], "Чёрный + фуксия: дерзкий акцент на нейтральной базе. Party и streetwear."),
}

SEASONAL_COLOR_TYPES = {
    "warm_spring": {
        "description": "Тёплая весна — яркие, чистые, тёплые тона с золотистым подтоном. Для людей с тёплой кожей и светлыми волосами.",
        "best_colors": ["coral", "peach", "amber", "gold", "turquoise", "lime", "salmon", "cream", "camel", "ivory", "mint", "terracotta"],
        "avoid": ["black", "charcoal", "navy", "plum", "burgundy"],
        "neutrals": ["cream", "camel", "tan", "ivory"],
    },
    "cool_summer": {
        "description": "Холодное лето — мягкие, приглушённые, прохладные тона. Для людей с розоватой кожей и пепельными волосами.",
        "best_colors": ["lavender", "mauve", "sky_blue", "sage", "pewter", "silver", "blush", "lilac", "teal", "pink", "gray", "plum"],
        "avoid": ["orange", "rust", "mustard", "gold", "terracotta"],
        "neutrals": ["gray", "taupe", "pewter", "silver"],
    },
    "warm_autumn": {
        "description": "Тёплая осень — глубокие, насыщенные, землистые тона. Для людей с тёплой кожей и тёмно-русыми/каштановыми волосами.",
        "best_colors": ["rust", "terracotta", "mustard", "olive", "cognac", "burgundy", "forest_green", "amber", "chocolate", "gold", "khaki", "brown"],
        "avoid": ["fuchsia", "cobalt", "silver", "lavender", "pink"],
        "neutrals": ["camel", "tan", "brown", "khaki"],
    },
    "cool_winter": {
        "description": "Холодная зима — яркие, чистые, контрастные, холодные тона. Для людей с фарфоровой или оливковой кожей и тёмными волосами.",
        "best_colors": ["black", "white", "navy", "cobalt", "royal_blue", "emerald", "fuchsia", "red", "purple", "silver", "charcoal", "burgundy"],
        "avoid": ["cream", "camel", "peach", "salmon", "mustard"],
        "neutrals": ["black", "white", "charcoal", "navy"],
    },
}

CLASH_COMBOS = [
    (["red", "pink"], "Красный + розовый: конфликт тёплого и холодного в одной гамме. Один перебивает другой, если оба насыщенные."),
    (["red", "orange"], "Красный + оранжевый: слишком близки по теплоте, сливаются в пятно. Работает только если один сильно приглушён."),
    (["brown", "black"], "Коричневый + чёрный: старомодное сочетание. Допустимо только при чёткой разнице текстур (кожа + шерсть)."),
    (["navy", "black"], "Тёмно-синий + чёрный: оба слишком тёмные, выглядят грязно при плохом освещении. Нужен чёткий контраст текстур."),
    (["purple", "brown"], "Фиолетовый + коричневый: мутное, невыразительное сочетание. Требует третьего, светлого цвета-разбавителя."),
    (["olive", "gray"], "Оливковый + серый: оба тусклые и невыразительные. Без яркого акцента выглядит уныло."),
    (["mustard", "peach"], "Горчичный + персиковый: близкие тёплые тона без контраста. Размывают друг друга."),
]

RULE_6030_10 = "Правило 60-30-10: 60% — доминирующий цвет (низ, верхняя одежда), 30% — вторичный (верх, аксессуары), 10% — акцент (сумка, шарф, украшение)."


def generate_color_theory() -> list[dict]:
    samples: list[dict] = []
    src = "color_theory"
    ds = "color_harmony_rules"

    for htype, desc in HARMONY_TYPES.items():
        samples.append(_sample(
            src, ds, _key(src, "harmony_type", htype),
            description=f"Тип цветовой гармонии: {htype}. {desc}",
            attribute_tags=[f"harmony_type:{htype}", "theory:color_wheel"],
            metadata={"harmony_type": htype, "theory": "color_wheel"},
            quality_score=0.95,
        ))

    samples.append(_sample(
        src, ds, _key(src, "rule_60_30_10"),
        description=RULE_6030_10,
        attribute_tags=["proportion:60-30-10", "theory:color_proportion"],
        metadata={"rule": "60-30-10", "applies_to": "all_outfits"},
        quality_score=0.95,
    ))

    for name, (colors, desc) in MONOCHROMATIC_PALETTES.items():
        for season in SEASONS:
            for style in STYLES:
                for gender in GENDERS:
                    samples.append(_sample(
                        src, "monochromatic_palettes", _key(src, "mono", name, season, style, gender),
                        season=season, style=style, gender=gender,
                        description=f"Монохром: {desc}",
                        colors=colors,
                        attribute_tags=["harmony_type:monochromatic", f"palette:{name}", f"style:{style}"],
                        metadata={"palette_name": name, "color_hex": {c: ALL_COLORS.get(c, "") for c in colors}},
                        quality_score=0.88,
                    ))

    for name, (colors, desc) in ANALOGOUS_PALETTES.items():
        for season in SEASONS:
            for style in STYLES:
                for gender in GENDERS:
                    samples.append(_sample(
                        src, "analogous_palettes", _key(src, "analogous", name, season, style, gender),
                        season=season, style=style, gender=gender,
                        description=f"Аналоговая палитра: {desc}",
                        colors=colors,
                        attribute_tags=["harmony_type:analogous", f"palette:{name}", f"style:{style}"],
                        metadata={"palette_name": name, "color_hex": {c: ALL_COLORS.get(c, "") for c in colors}},
                        quality_score=0.87,
                    ))

    for name, (colors, desc) in COMPLEMENTARY_PALETTES.items():
        for season in SEASONS:
            for style in STYLES:
                for gender in GENDERS:
                    samples.append(_sample(
                        src, "complementary_palettes", _key(src, "compl", name, season, style, gender),
                        season=season, style=style, gender=gender,
                        description=f"Комплементарная палитра: {desc}",
                        colors=colors,
                        attribute_tags=["harmony_type:complementary", f"palette:{name}", f"style:{style}", "contrast:high"],
                        metadata={"palette_name": name, "color_hex": {c: ALL_COLORS.get(c, "") for c in colors}},
                        quality_score=0.88,
                    ))

    for name, (neutrals, accents, desc) in NEUTRAL_ACCENT_RULES.items():
        for style in ["casual", "smart_casual", "business", "minimalist"]:
            for season in SEASONS:
                samples.append(_sample(
                    src, "neutral_accent", _key(src, "na", name, style, season),
                    style=style, season=season,
                    description=f"Нейтраль + акцент: {desc}",
                    colors=neutrals + accents,
                    attribute_tags=["harmony_type:neutral_accent", f"combo:{name}", f"style:{style}"],
                    metadata={"neutrals": neutrals, "accents": accents, "rule": "neutral_accent"},
                    quality_score=0.90,
                ))

    for sc_name, sc_data in SEASONAL_COLOR_TYPES.items():
        for gender in GENDERS:
            for style in STYLES:
                for season in SEASONS:
                    samples.append(_sample(
                        src, "seasonal_color_analysis", _key(src, "sca", sc_name, gender, style, season),
                        gender=gender, style=style, season=season,
                        description=f"Цветотип: {sc_name}. {sc_data['description']}",
                        colors=sc_data["best_colors"],
                        attribute_tags=[f"colortype:{sc_name}", "theory:seasonal_color_analysis", f"style:{style}"],
                        metadata={
                            "colortype": sc_name, "best_colors": sc_data["best_colors"],
                            "avoid_colors": sc_data["avoid"], "best_neutrals": sc_data["neutrals"],
                        },
                        quality_score=0.92,
                    ))

    for clash_colors, clash_desc in CLASH_COMBOS:
        for style in ["casual", "business", "formal"]:
            samples.append(_sample(
                src, "color_clashes", _key(src, "clash", "-".join(clash_colors), style),
                style=style,
                description=f"Нежелательное сочетание: {clash_desc}",
                colors=clash_colors,
                attribute_tags=["type:clash", "compatibility:poor"] + [f"color:{c}" for c in clash_colors],
                metadata={"clash_colors": clash_colors, "severity": "medium"},
                quality_score=0.85,
            ))

    for neutral in NEUTRALS:
        good_accents = [c for c in ALL_COLORS if c not in NEUTRALS]
        random.shuffle(good_accents)
        for accent in good_accents[:6]:
            for style in ["casual", "smart_casual", "minimalist"]:
                samples.append(_sample(
                    src, "neutral_pairing", _key(src, "np", neutral, accent, style),
                    style=style,
                    description=f"Нейтральная база {neutral} + акцентный {accent}: безошибочный приём. Нейтраль занимает 70–80% образа, акцент — 20–30%.",
                    colors=[neutral, accent],
                    attribute_tags=["harmony_type:neutral_accent", f"neutral:{neutral}", f"accent:{accent}", f"style:{style}"],
                    metadata={"neutral": neutral, "accent": accent, "neutral_hex": ALL_COLORS.get(neutral, ""), "accent_hex": ALL_COLORS.get(accent, "")},
                    quality_score=0.82,
                ))

    all_color_list = list(ALL_COLORS.keys())
    for i, c1 in enumerate(all_color_list):
        for c2 in all_color_list[i+1:i+4]:
            for c3 in random.sample([c for c in NEUTRALS if c != c1 and c != c2], min(2, len(NEUTRALS))):
                samples.append(_sample(
                    src, "three_color_combo", _key(src, "3c", c1, c2, c3),
                    description=f"Трёхцветная комбинация: {c1} + {c2} + {c3}. Правило 60-30-10: {c3} (60%), {c1} (30%), {c2} (10%).",
                    colors=[c1, c2, c3],
                    attribute_tags=["harmony_type:three_color", f"color:{c1}", f"color:{c2}", f"base:{c3}"],
                    metadata={"primary": c3, "secondary": c1, "accent": c2},
                    quality_score=0.78,
                ))

    logger.info("Color theory: %d samples", len(samples))
    return samples


# =====================================================================
#  DOMAIN 2: MATERIAL & TEXTURE COMPATIBILITY
# =====================================================================

MATERIAL_PAIRS_EXCELLENT = [
    ("silk", "wool", "Шёлк + шерсть: роскошный контраст текстур. Шёлковая блузка + шерстяные брюки — классика делового стиля."),
    ("cashmere", "denim", "Кашемир + деним: smart casual идеал. Мягкость кашемира + структура денима создают идеальный баланс."),
    ("cotton", "leather", "Хлопок + кожа: расслабленная дерзость. Базовая футболка + кожаная куртка — вечный streetwear."),
    ("linen", "cotton", "Лён + хлопок: лёгкость и дышащая комбинация для жаркого лета."),
    ("silk", "lace", "Шёлк + кружево: романтическая элегантность. Вечерний и свадебный must-have."),
    ("wool", "leather", "Шерсть + кожа: осенний дуэт. Шерстяное пальто + кожаные аксессуары — зрелый стиль."),
    ("velvet", "silk", "Бархат + шёлк: текстурная роскошь. Глубина бархата + блеск шёлка — для вечера."),
    ("denim", "jersey", "Деним + трикотаж: повседневный комфорт. Джинсы + трикотажный свитер — основа casual."),
    ("cashmere", "silk", "Кашемир + шёлк: ультра-люкс. Оба тактильно прекрасны, дополняют друг друга."),
    ("tweed", "silk", "Твид + шёлк: контраст грубости и нежности. Твидовый жакет + шёлковый топ — Chanel heritage."),
    ("linen", "leather", "Лён + кожа: богемный шик. Летняя лёгкость с структурным акцентом."),
    ("wool", "cotton", "Шерсть + хлопок: многослойность. Хлопковая рубашка под шерстяным свитером — осенний layering."),
    ("velvet", "denim", "Бархат + деним: неожиданный контраст. Бархатный топ + джинсы — вечерний casual."),
    ("suede", "knit", "Замша + вязаное: осенний уют. Замшевая юбка + объёмный свитер — тёплый шик."),
    ("silk", "cotton", "Шёлк + хлопок: универсальная пара. Шёлковая юбка + хлопковая рубашка — smart casual."),
    ("crepe", "satin", "Креп + сатин: элегантная игра матового и блестящего. Вечерний выход."),
    ("gabardine", "silk", "Габардин + шёлк: деловой шик. Габардиновые брюки + шёлковая блузка — офис haute."),
    ("corduroy", "cashmere", "Вельвет + кашемир: осенняя текстурная пара. Уютно и стильно."),
    ("neoprene", "leather", "Неопрен + кожа: современный edge. Структурность и футуризм."),
    ("flannel", "denim", "Фланель + деним: americana casual. Клетчатая рубашка + джинсы — вечная классика."),
]

MATERIAL_PAIRS_POOR = [
    ("silk", "neoprene", "Шёлк + неопрен: конфликт роскоши и спорта. Слишком разные формальности."),
    ("velvet", "linen", "Бархат + лён: сезонное противоречие. Бархат — зима, лён — лето."),
    ("sequin", "denim", "Пайетки + деним: формальный конфликт. Допустимо только в streetwear."),
    ("tweed", "chiffon", "Твид + шифон: текстурная несовместимость. Тяжёлый + невесомый."),
    ("fur_faux", "linen", "Мех + лён: абсурдное сезонное сочетание."),
    ("lace", "neoprene", "Кружево + неопрен: романтика vs. техно — стилевой конфликт."),
    ("corduroy", "satin", "Вельвет + сатин: конфликт текстур. Рельефная vs. гладкая."),
    ("down", "silk", "Пуховик + шёлк: casual спорт vs. изысканность."),
]

TEXTURE_CONTRAST_RULES = [
    ("matte", "shiny", "Матовый + глянцевый: создаёт глубину и интерес. Шерстяной свитер + кожаная юбка, кашемир + сатин.", 0.9),
    ("smooth", "textured", "Гладкий + текстурный: тактильный контраст. Шёлк + твид, габардин + вязаное.", 0.88),
    ("structured", "flowing", "Структурный + струящийся: контраст форм. Жёсткий пиджак + мягкая юбка.", 0.9),
    ("heavy", "light", "Тяжёлый + лёгкий: визуальный баланс. Кожаная куртка + шифоновая блузка.", 0.87),
    ("plush", "smooth", "Плюшевый + гладкий: сенсорный контраст. Бархат + сатин, мех + шёлк.", 0.85),
    ("matte", "sparkle", "Матовый + мерцающий: вечерняя игра света. Шерстяной блейзер + топ с пайетками.", 0.83),
]

FORMALITY_TIERS = {
    "ultra_formal": (["silk", "satin", "crepe", "organza", "lace"], "Ультра-формальный: натуральные благородные ткани. Вечер, red carpet, торжество."),
    "formal": (["wool", "gabardine", "cashmere", "twill", "silk"], "Формальный: костюмные ткани. Деловые встречи, переговоры."),
    "smart_casual": (["cotton", "merino", "corduroy", "suede", "viscose"], "Smart casual: качественные повседневные ткани. Офис, ресторан."),
    "casual": (["denim", "jersey", "cotton", "flannel", "knit"], "Casual: комфортные, неприхотливые ткани. Прогулка, встреча с друзьями."),
    "sporty": (["jersey", "neoprene", "polyester", "down"], "Спортивный: функциональные ткани. Тренировка, активный отдых."),
}


def generate_material_compatibility() -> list[dict]:
    samples: list[dict] = []
    src = "material_compat"

    for m1, m2, desc in MATERIAL_PAIRS_EXCELLENT:
        for season in SEASONS:
            s1 = MATERIALS.get(m1, {}).get("seasons", ["all"])
            s2 = MATERIALS.get(m2, {}).get("seasons", ["all"])
            seasonal_ok = ("all" in s1 or season in s1) and ("all" in s2 or season in s2)
            q = 0.92 if seasonal_ok else 0.72
            samples.append(_sample(
                src, "excellent_pairs", _key(src, "exc", m1, m2, season),
                season=season,
                description=desc,
                attribute_tags=[f"material:{m1}", f"material:{m2}", "compatibility:excellent", f"season_fit:{'yes' if seasonal_ok else 'off_season'}"],
                metadata={"fabric_1": m1, "fabric_2": m2, "compatibility": "excellent", "season_appropriate": seasonal_ok},
                quality_score=q,
            ))

    for m1, m2, desc in MATERIAL_PAIRS_POOR:
        samples.append(_sample(
            src, "poor_pairs", _key(src, "poor", m1, m2),
            description=desc,
            attribute_tags=[f"material:{m1}", f"material:{m2}", "compatibility:poor"],
            metadata={"fabric_1": m1, "fabric_2": m2, "compatibility": "poor"},
            quality_score=0.85,
        ))

    for t1, t2, desc, q in TEXTURE_CONTRAST_RULES:
        for style in ["casual", "smart_casual", "formal", "minimalist"]:
            samples.append(_sample(
                src, "texture_contrast", _key(src, "tex", t1, t2, style),
                style=style,
                description=f"Текстурный контраст: {desc}",
                attribute_tags=[f"texture:{t1}", f"texture:{t2}", "principle:texture_contrast"],
                metadata={"texture_1": t1, "texture_2": t2},
                quality_score=q,
            ))

    for tier, (fabrics, desc) in FORMALITY_TIERS.items():
        for season in SEASONS:
            samples.append(_sample(
                src, "formality_tiers", _key(src, "form", tier, season),
                season=season,
                description=f"Уровень формальности: {desc}",
                attribute_tags=[f"formality:{tier}"] + [f"material:{f}" for f in fabrics],
                metadata={"tier": tier, "fabrics": fabrics},
                quality_score=0.88,
            ))

    for mat, props in MATERIALS.items():
        for season in SEASONS:
            seasonal_ok = "all" in props["seasons"] or season in props["seasons"]
            for style in ["casual", "smart_casual", "formal", "minimalist"]:
                samples.append(_sample(
                    src, "material_profiles", _key(src, "prof", mat, season, style),
                    season=season, style=style,
                    description=f"Материал {mat}: вес {props['weight']}, формальность {props['formality']}, текстура {props['texture']}. {'Подходит для сезона.' if seasonal_ok else 'Не сезонный материал.'}",
                    attribute_tags=[f"material:{mat}", f"weight:{props['weight']}", f"formality:{props['formality']}", f"texture:{props['texture']}", f"style:{style}"],
                    metadata={"material": mat, **props, "season_appropriate": seasonal_ok},
                    quality_score=0.80 if seasonal_ok else 0.60,
                ))

    mat_list = list(MATERIALS.keys())
    for i, m1 in enumerate(mat_list):
        for m2 in mat_list[i+1:]:
            p1, p2 = MATERIALS[m1], MATERIALS[m2]
            t1, t2 = p1["texture"], p2["texture"]
            if t1 != t2:
                contrast = "good" if (("matte" in t1 and "shiny" in t2) or ("shiny" in t1 and "matte" in t2) or ("structured" in t1 and "soft" in t2) or ("soft" in t1 and "structured" in t2)) else "moderate"
                for season in SEASONS:
                    s1ok = "all" in p1["seasons"] or season in p1["seasons"]
                    s2ok = "all" in p2["seasons"] or season in p2["seasons"]
                    if s1ok and s2ok:
                        samples.append(_sample(
                            src, "auto_material_pair", _key(src, "auto", m1, m2, season),
                            season=season,
                            description=f"{m1} ({t1}) + {m2} ({t2}): текстурный контраст — {contrast}.",
                            attribute_tags=[f"material:{m1}", f"material:{m2}", f"contrast:{contrast}", f"texture:{t1}", f"texture:{t2}"],
                            metadata={"fabric_1": m1, "fabric_2": m2, "texture_contrast": contrast},
                            quality_score=0.75 if contrast == "moderate" else 0.85,
                        ))

    logger.info("Material compatibility: %d samples", len(samples))
    return samples


# =====================================================================
#  DOMAIN 3: CAPSULE WARDROBE COMPOSITIONS
# =====================================================================

CAPSULE_FORMULAS = {
    "minimalist": {
        "description": "Минималистичная капсула: 30 вещей на сезон. Чистые линии, нейтральная палитра, качество превыше количества.",
        "core_colors": ["black", "white", "gray", "beige", "navy"],
        "accent_colors": ["camel", "burgundy"],
        "essentials": [
            {"category": "top", "name": "Белая рубашка оверсайз", "color": "white", "material": "cotton"},
            {"category": "top", "name": "Чёрная водолазка", "color": "black", "material": "merino"},
            {"category": "top", "name": "Серый кашемировый свитер", "color": "gray", "material": "cashmere"},
            {"category": "top", "name": "Бежевый трикотажный топ", "color": "beige", "material": "knit"},
            {"category": "bottom", "name": "Прямые чёрные брюки", "color": "black", "material": "wool"},
            {"category": "bottom", "name": "Синие джинсы straight", "color": "navy", "material": "denim"},
            {"category": "bottom", "name": "Бежевая юбка миди", "color": "beige", "material": "crepe"},
            {"category": "outerwear", "name": "Серое пальто оверсайз", "color": "gray", "material": "wool"},
            {"category": "outerwear", "name": "Чёрный блейзер", "color": "black", "material": "gabardine"},
            {"category": "shoes", "name": "Белые кеды", "color": "white", "material": "leather"},
            {"category": "shoes", "name": "Чёрные ботинки челси", "color": "black", "material": "leather"},
            {"category": "bag", "name": "Чёрная кожаная сумка", "color": "black", "material": "leather"},
        ],
    },
    "business": {
        "description": "Деловая капсула: профессионализм и уверенность. Структурированные силуэты, сдержанные цвета.",
        "core_colors": ["navy", "charcoal", "white", "black"],
        "accent_colors": ["burgundy", "cobalt", "camel"],
        "essentials": [
            {"category": "top", "name": "Белая рубашка slim fit", "color": "white", "material": "cotton"},
            {"category": "top", "name": "Голубая рубашка", "color": "sky_blue", "material": "cotton"},
            {"category": "top", "name": "Шёлковая блузка с бантом", "color": "ivory", "material": "silk"},
            {"category": "top", "name": "Тонкий кашемировый свитер", "color": "navy", "material": "cashmere"},
            {"category": "bottom", "name": "Серые классические брюки", "color": "charcoal", "material": "gabardine"},
            {"category": "bottom", "name": "Тёмно-синие брюки", "color": "navy", "material": "wool"},
            {"category": "bottom", "name": "Карандашная юбка миди", "color": "black", "material": "crepe"},
            {"category": "outerwear", "name": "Тёмно-синий блейзер", "color": "navy", "material": "wool"},
            {"category": "outerwear", "name": "Бежевый тренч", "color": "beige", "material": "gabardine"},
            {"category": "shoes", "name": "Чёрные лодочки", "color": "black", "material": "leather"},
            {"category": "shoes", "name": "Коричневые лоферы", "color": "cognac", "material": "leather"},
            {"category": "bag", "name": "Структурная сумка-тоут", "color": "black", "material": "leather"},
        ],
    },
    "casual": {
        "description": "Повседневная капсула: комфорт и стиль. Мягкие ткани, расслабленные силуэты, тёплые акценты.",
        "core_colors": ["white", "gray", "navy", "beige"],
        "accent_colors": ["rust", "olive", "mustard"],
        "essentials": [
            {"category": "top", "name": "Белая футболка", "color": "white", "material": "cotton"},
            {"category": "top", "name": "Бретонская тельняшка", "color": "navy", "material": "cotton"},
            {"category": "top", "name": "Серый худи", "color": "gray", "material": "jersey"},
            {"category": "top", "name": "Фланелевая рубашка", "color": "rust", "material": "flannel"},
            {"category": "bottom", "name": "Голубые джинсы", "color": "sky_blue", "material": "denim"},
            {"category": "bottom", "name": "Чиносы", "color": "khaki", "material": "cotton"},
            {"category": "bottom", "name": "Трикотажные брюки", "color": "gray", "material": "jersey"},
            {"category": "outerwear", "name": "Джинсовая куртка", "color": "sky_blue", "material": "denim"},
            {"category": "outerwear", "name": "Куртка-бомбер", "color": "olive", "material": "neoprene"},
            {"category": "shoes", "name": "Белые кроссовки", "color": "white", "material": "leather"},
            {"category": "shoes", "name": "Ботинки на шнуровке", "color": "brown", "material": "suede"},
            {"category": "bag", "name": "Холщовая сумка-шоппер", "color": "beige", "material": "cotton"},
        ],
    },
    "romantic": {
        "description": "Романтичная капсула: женственность и изящество. Мягкие ткани, цветочные мотивы, нежные оттенки.",
        "core_colors": ["blush", "cream", "lavender", "white"],
        "accent_colors": ["mauve", "sage", "gold"],
        "essentials": [
            {"category": "top", "name": "Шёлковая блузка с рюшами", "color": "cream", "material": "silk"},
            {"category": "top", "name": "Кружевной топ", "color": "blush", "material": "lace"},
            {"category": "top", "name": "Мохеровый свитер", "color": "lavender", "material": "knit"},
            {"category": "bottom", "name": "Юбка-миди плиссе", "color": "mauve", "material": "crepe"},
            {"category": "bottom", "name": "Расклёшённые брюки", "color": "cream", "material": "viscose"},
            {"category": "dress", "name": "Платье с цветочным принтом", "color": "blush", "material": "chiffon"},
            {"category": "outerwear", "name": "Кардиган oversize", "color": "cream", "material": "cashmere"},
            {"category": "shoes", "name": "Бежевые балетки", "color": "beige", "material": "leather"},
            {"category": "bag", "name": "Маленькая сумка на цепочке", "color": "gold", "material": "leather"},
        ],
    },
    "streetwear": {
        "description": "Уличная капсула: дерзость, графика, комфорт. Объёмные силуэты, контрасты, спортивные элементы.",
        "core_colors": ["black", "white", "gray"],
        "accent_colors": ["red", "orange", "lime"],
        "essentials": [
            {"category": "top", "name": "Оверсайз-футболка с принтом", "color": "black", "material": "cotton"},
            {"category": "top", "name": "Худи с графикой", "color": "gray", "material": "jersey"},
            {"category": "top", "name": "Укороченный топ", "color": "white", "material": "cotton"},
            {"category": "bottom", "name": "Карго-брюки", "color": "black", "material": "cotton"},
            {"category": "bottom", "name": "Wide-leg джинсы", "color": "navy", "material": "denim"},
            {"category": "outerwear", "name": "Пуховик оверсайз", "color": "black", "material": "down"},
            {"category": "outerwear", "name": "Бомбер", "color": "olive", "material": "neoprene"},
            {"category": "shoes", "name": "Массивные кроссовки", "color": "white", "material": "leather"},
            {"category": "bag", "name": "Поясная сумка", "color": "black", "material": "neoprene"},
        ],
    },
    "bohemian": {
        "description": "Богемная капсула: свобода и артистизм. Натуральные ткани, этнические мотивы, многослойность.",
        "core_colors": ["cream", "tan", "olive", "terracotta"],
        "accent_colors": ["turquoise", "amber", "rust"],
        "essentials": [
            {"category": "top", "name": "Льняная туника с вышивкой", "color": "cream", "material": "linen"},
            {"category": "top", "name": "Кроше-топ", "color": "tan", "material": "cotton"},
            {"category": "top", "name": "Блузка с бахромой", "color": "terracotta", "material": "viscose"},
            {"category": "bottom", "name": "Широкие льняные брюки", "color": "cream", "material": "linen"},
            {"category": "bottom", "name": "Юбка макси", "color": "olive", "material": "cotton"},
            {"category": "dress", "name": "Ярусное платье с принтом", "color": "rust", "material": "viscose"},
            {"category": "outerwear", "name": "Замшевая куртка", "color": "tan", "material": "suede"},
            {"category": "shoes", "name": "Плетёные сандалии", "color": "tan", "material": "leather"},
            {"category": "bag", "name": "Плетёная корзина-сумка", "color": "tan", "material": "cotton"},
        ],
    },
}

LAYERING_RULES = [
    {"base": "cotton", "mid": "cashmere", "outer": "wool", "season": "winter", "desc": "Зимняя многослойность: хлопковый лонгслив + кашемировый свитер + шерстяное пальто. Тепло и элегантно при -10…+5°C."},
    {"base": "cotton", "mid": "merino", "outer": "leather", "season": "autumn", "desc": "Осенний layering: хлопковая футболка + мериносовый джемпер + кожаная куртка. Стильно при +5…+15°C."},
    {"base": "silk", "mid": "cashmere", "outer": "gabardine", "season": "winter", "desc": "Деловой зимний layering: шёлковая блузка + тонкий кашемировый свитер + габардиновый блейзер."},
    {"base": "cotton", "mid": "denim", "outer": "down", "season": "winter", "desc": "Casual зимний: футболка + джинсовая куртка + пуховик. Расслабленный городской стиль."},
    {"base": "linen", "mid": None, "outer": "cotton", "season": "summer", "desc": "Летний лёгкий layering: льняной топ + хлопковая рубашка нараспашку. Для вечерней прохлады."},
    {"base": "jersey", "mid": "knit", "outer": "wool", "season": "autumn", "desc": "Уютный осенний: трикотажная база + вязаный кардиган + пальто. Textures on textures."},
    {"base": "silk", "mid": "velvet", "outer": None, "season": "autumn", "desc": "Вечерний осенний: шёлковая блузка + бархатный блейзер. Роскошь без верхней одежды."},
    {"base": "cotton", "mid": "flannel", "outer": "denim", "season": "spring", "desc": "Весенний casual: футболка + фланелевая рубашка + джинсовая куртка. Америкна на русский лад."},
]

OUTFIT_FORMULAS = [
    {"formula": "Белая рубашка + прямые брюки + лоферы", "style": "smart_casual", "colors": ["white", "charcoal", "cognac"], "materials": ["cotton", "wool", "leather"], "desc": "Безошибочная формула smart casual: чистый верх, структурный низ, качественная обувь."},
    {"formula": "Водолазка + юбка миди + ботильоны", "style": "minimalist", "colors": ["black", "beige", "black"], "materials": ["merino", "crepe", "leather"], "desc": "Минималистичная формула: монохром + один контрастный элемент + силуэт."},
    {"formula": "Футболка + джинсы + кроссовки + пиджак", "style": "casual", "colors": ["white", "navy", "white", "gray"], "materials": ["cotton", "denim", "leather", "wool"], "desc": "Elevated casual: базовая тройка поднимается на уровень пиджаком."},
    {"formula": "Шёлковая блузка + юбка-карандаш + лодочки", "style": "business", "colors": ["ivory", "navy", "black"], "materials": ["silk", "gabardine", "leather"], "desc": "Деловая элегантность: женственный верх + строгий низ + классическая обувь."},
    {"formula": "Худи + карго + кроссовки", "style": "streetwear", "colors": ["gray", "black", "white"], "materials": ["jersey", "cotton", "leather"], "desc": "Базовый streetwear: объём + утилитарность + массивная обувь."},
    {"formula": "Кашемировый свитер + wide-leg брюки + мюли", "style": "minimalist", "colors": ["beige", "cream", "tan"], "materials": ["cashmere", "viscose", "suede"], "desc": "Нюдовый минимализм: монохромная палитра в тёплых нейтралах."},
    {"formula": "Платье миди + тренч + ботинки", "style": "smart_casual", "colors": ["burgundy", "beige", "black"], "materials": ["crepe", "gabardine", "leather"], "desc": "Осенний шик: платье как базу закрываем тренчем, контрастная обувь."},
    {"formula": "Льняной костюм + сандалии + соломенная сумка", "style": "bohemian", "colors": ["cream", "tan", "tan"], "materials": ["linen", "leather", "cotton"], "desc": "Средиземноморский бохо: натуральные материалы и цвета."},
    {"formula": "Кожаная куртка + платье + combat boots", "style": "grunge", "colors": ["black", "plum", "black"], "materials": ["leather", "velvet", "leather"], "desc": "Гранж-романтика: женственное платье жёстко обрамлённое кожей."},
    {"formula": "Блейзер + водолазка + широкие брюки + лоферы", "style": "business", "colors": ["navy", "black", "charcoal", "burgundy"], "materials": ["wool", "merino", "gabardine", "leather"], "desc": "Power dressing: тёмная палитра, структурные силуэты, уверенность."},
]


def generate_capsule_wardrobe() -> list[dict]:
    samples: list[dict] = []
    src = "capsule_wardrobe"

    for style_name, capsule in CAPSULE_FORMULAS.items():
        for season in SEASONS:
            samples.append(_sample(
                src, "capsule_overview", _key(src, "capsule", style_name, season),
                style=style_name, season=season, gender="female",
                description=capsule["description"],
                colors=capsule["core_colors"] + capsule["accent_colors"],
                attribute_tags=[f"style:{style_name}", "type:capsule_overview"],
                metadata={
                    "core_colors": capsule["core_colors"],
                    "accent_colors": capsule["accent_colors"],
                    "essentials_count": len(capsule["essentials"]),
                },
                quality_score=0.93,
            ))
            for item in capsule["essentials"]:
                samples.append(_sample(
                    src, "capsule_item", _key(src, "item", style_name, item["name"], season),
                    style=style_name, season=season, gender="female",
                    description=f"Капсула '{style_name}': {item['name']} — {item['material']}, цвет {item['color']}.",
                    colors=[item["color"]],
                    attribute_tags=[f"style:{style_name}", f"category:{item['category']}", f"material:{item['material']}"],
                    metadata={"item": item, "capsule_style": style_name},
                    quality_score=0.82,
                ))

    for rule in LAYERING_RULES:
        layers = [l for l in [rule["base"], rule.get("mid"), rule.get("outer")] if l]
        for bt in BODY_TYPES:
            for gender in GENDERS:
                samples.append(_sample(
                    src, "layering_rules", _key(src, "layer", "-".join(layers), rule["season"], bt, gender),
                    season=rule["season"], gender=gender,
                    description=rule["desc"],
                    body_type_tags=[bt],
                    attribute_tags=["type:layering"] + [f"layer:{l}" for l in layers],
                    metadata={"base": rule["base"], "mid": rule.get("mid"), "outer": rule.get("outer")},
                    quality_score=0.90,
                ))

    for formula in OUTFIT_FORMULAS:
        for season in SEASONS:
            for gender in ["female", "male"]:
                for bt in BODY_TYPES:
                    samples.append(_sample(
                        src, "outfit_formulas", _key(src, "formula", formula["formula"][:30], season, gender, bt),
                        style=formula["style"], season=season, gender=gender,
                        description=f"Формула: {formula['formula']}. {formula['desc']}",
                        colors=formula["colors"],
                        body_type_tags=[bt],
                        attribute_tags=[f"style:{formula['style']}", "type:outfit_formula"] + [f"material:{m}" for m in formula["materials"]],
                        metadata={"formula": formula["formula"], "materials": formula["materials"]},
                        quality_score=0.88,
                    ))

    for style_name, capsule in CAPSULE_FORMULAS.items():
        essentials = capsule["essentials"]
        for i, item1 in enumerate(essentials):
            for item2 in essentials[i+1:]:
                if item1["category"] != item2["category"]:
                    for season in SEASONS:
                        samples.append(_sample(
                            src, "capsule_mix_match", _key(src, "mm", style_name, item1["name"][:15], item2["name"][:15], season),
                            style=style_name, season=season,
                            description=f"Капсула '{style_name}': {item1['name']} + {item2['name']} — совместимая пара.",
                            colors=[item1["color"], item2["color"]],
                            attribute_tags=[f"style:{style_name}", f"cat1:{item1['category']}", f"cat2:{item2['category']}", "type:mix_match"],
                            metadata={"item_1": item1, "item_2": item2},
                            quality_score=0.80,
                        ))

    logger.info("Capsule wardrobe: %d samples", len(samples))
    return samples


# =====================================================================
#  DOMAIN 4: STYLE ARCHETYPES & OCCASION RULES
# =====================================================================

STYLE_ARCHETYPES = {
    "casual": {
        "ru_name": "Повседневный",
        "description": "Расслабленный, комфортный стиль для каждого дня. Мягкие ткани, свободные силуэты, практичная обувь.",
        "key_pieces": ["джинсы", "футболка", "кроссовки", "худи", "рубашка оверсайз"],
        "avoid": ["каблуки выше 5 см", "костюмные ткани", "галстук", "лакированная кожа"],
        "icons": "Jennifer Aniston, Ryan Reynolds",
        "occasions": ["weekend_walk", "brunch", "travel", "casual_friday"],
        "colors": ["navy", "white", "gray", "beige", "olive"],
        "materials": ["cotton", "denim", "jersey", "knit"],
    },
    "smart_casual": {
        "ru_name": "Стильный повседневный",
        "description": "Баланс между комфортом и ухоженностью. Структурные вещи сочетаются с расслабленными.",
        "key_pieces": ["блейзер", "лоферы", "прямые брюки", "рубашка", "шёлковый топ"],
        "avoid": ["спортивная обувь", "шорты", "логомания", "чрезмерная многослойность"],
        "icons": "Victoria Beckham, George Clooney",
        "occasions": ["date_night", "gallery_opening", "brunch", "casual_friday"],
        "colors": ["navy", "white", "camel", "burgundy", "charcoal"],
        "materials": ["cotton", "wool", "silk", "leather", "cashmere"],
    },
    "business": {
        "ru_name": "Деловой",
        "description": "Профессиональный, авторитетный стиль. Структурированные силуэты, сдержанная палитра, безупречная посадка.",
        "key_pieces": ["костюм", "рубашка", "классические туфли", "тренч", "портфель"],
        "avoid": ["открытые плечи", "яркие принты", "массивные аксессуары", "кроссовки"],
        "icons": "Christine Lagarde, Barack Obama",
        "occasions": ["office", "business_meeting", "interview", "conference"],
        "colors": ["navy", "charcoal", "white", "black", "cobalt"],
        "materials": ["wool", "gabardine", "silk", "cotton", "leather"],
    },
    "formal": {
        "ru_name": "Формальный / Вечерний",
        "description": "Торжественный стиль для особых случаев. Благородные ткани, утончённые силуэты, внимание к деталям.",
        "key_pieces": ["вечернее платье", "смокинг", "шёлковый галстук", "клатч", "туфли на каблуке"],
        "avoid": ["деним", "кроссовки", "рюкзак", "casual ткани"],
        "icons": "Cate Blanchett, James Bond",
        "occasions": ["wedding_guest", "evening_out", "theater", "party"],
        "colors": ["black", "navy", "burgundy", "emerald", "gold"],
        "materials": ["silk", "satin", "velvet", "crepe", "lace"],
    },
    "streetwear": {
        "ru_name": "Уличный",
        "description": "Городская культура и самовыражение. Объёмные силуэты, графика, спортивные элементы, бренд-микс.",
        "key_pieces": ["оверсайз-футболка", "кроссовки", "бомбер", "карго-брюки", "кепка"],
        "avoid": ["классические костюмы", "лодочки", "жемчуг", "приталенные вещи"],
        "icons": "Virgil Abloh, Rihanna",
        "occasions": ["weekend_walk", "party", "vacation", "concert"],
        "colors": ["black", "white", "red", "orange", "lime"],
        "materials": ["cotton", "jersey", "neoprene", "denim", "leather"],
    },
    "minimalist": {
        "ru_name": "Минималист",
        "description": "Меньше — больше. Чистые линии, монохром, отсутствие декора, премиальное качество тканей.",
        "key_pieces": ["кашемировый свитер", "прямые брюки", "пальто оверсайз", "белая рубашка", "тотал-лук"],
        "avoid": ["принты", "логомания", "многослойность более 3", "яркие акценты"],
        "icons": "Jil Sander, Steve Jobs",
        "occasions": ["office", "gallery_opening", "date_night", "casual_friday"],
        "colors": ["black", "white", "gray", "beige", "camel"],
        "materials": ["cashmere", "wool", "silk", "cotton", "leather"],
    },
    "romantic": {
        "ru_name": "Романтичный",
        "description": "Женственность, нежность, изящество. Мягкие ткани, пастельные тона, цветочные принты, рюши.",
        "key_pieces": ["платье с запахом", "шёлковая блузка", "юбка плиссе", "балетки", "жемчуг"],
        "avoid": ["грубая кожа", "массивная обувь", "тёмная палитра целиком", "спортивные элементы"],
        "icons": "Grace Kelly, Natalia Vodianova",
        "occasions": ["date_night", "brunch", "wedding_guest", "theater"],
        "colors": ["blush", "lavender", "cream", "mauve", "sage"],
        "materials": ["silk", "chiffon", "lace", "cashmere", "crepe"],
    },
    "bohemian": {
        "ru_name": "Богемный / Бохо",
        "description": "Свобода и артистизм. Этнические мотивы, натуральные ткани, многослойность, ручная работа.",
        "key_pieces": ["длинная юбка", "туника", "замшевые сапоги", "бахрома", "широкополая шляпа"],
        "avoid": ["корпоративный крой", "синтетика", "минимализм", "строгие силуэты"],
        "icons": "Sienna Miller, Lenny Kravitz",
        "occasions": ["vacation", "festival", "weekend_walk", "brunch"],
        "colors": ["cream", "tan", "terracotta", "olive", "turquoise"],
        "materials": ["linen", "cotton", "suede", "leather", "viscose"],
    },
    "sporty": {
        "ru_name": "Спортивный",
        "description": "Активный стиль: функциональность, комфорт, динамика. Athleisure — от зала до улицы.",
        "key_pieces": ["леггинсы", "кроссовки", "бомбер", "свитшот", "рюкзак"],
        "avoid": ["каблуки", "деловые костюмы", "вечерние ткани", "массивные украшения"],
        "icons": "Gigi Hadid, David Beckham",
        "occasions": ["gym", "weekend_walk", "travel", "casual_friday"],
        "colors": ["black", "white", "gray", "navy", "red"],
        "materials": ["jersey", "neoprene", "cotton", "polyester", "denim"],
    },
    "grunge": {
        "ru_name": "Гранж",
        "description": "Бунтарство и нон-конформизм. Рваный деним, клетка, кожа, тёмная палитра, нарочитая небрежность.",
        "key_pieces": ["кожаная куртка", "рваные джинсы", "фланелевая рубашка", "combat boots", "чёрная футболка"],
        "avoid": ["пастель", "романтические детали", "гладкие ткани", "аккуратность"],
        "icons": "Kurt Cobain, Kate Moss (90s)",
        "occasions": ["party", "concert", "weekend_walk"],
        "colors": ["black", "charcoal", "burgundy", "plum", "olive"],
        "materials": ["leather", "denim", "flannel", "cotton", "velvet"],
    },
    "preppy": {
        "ru_name": "Преппи",
        "description": "Элитная школа и Ivy League. Чистые линии, классические принты, ухоженность, polo и блейзеры.",
        "key_pieces": ["блейзер", "поло", "чиносы", "лоферы", "кардиган с V-образным вырезом"],
        "avoid": ["рваный деним", "графичные принты", "массивная обувь", "оверсайз"],
        "icons": "Ralph Lauren, Blair Waldorf",
        "occasions": ["brunch", "office", "casual_friday", "gallery_opening"],
        "colors": ["navy", "white", "red", "green", "camel"],
        "materials": ["cotton", "wool", "cashmere", "leather", "tweed"],
    },
    "avant_garde": {
        "ru_name": "Авангард",
        "description": "Мода как искусство. Деконструкция, асимметрия, необычные силуэты, монохром, statement pieces.",
        "key_pieces": ["асимметричное пальто", "drape-топ", "structured юбка", "architectural обувь"],
        "avoid": ["конвенциональные силуэты", "банальные цвета", "массмаркет базовые вещи"],
        "icons": "Rei Kawakubo, Rick Owens",
        "occasions": ["gallery_opening", "fashion_event", "party"],
        "colors": ["black", "white", "charcoal", "silver"],
        "materials": ["leather", "neoprene", "organza", "crepe", "jersey"],
    },
}

STYLING_TRICKS = [
    {"from_style": "casual", "to_style": "smart_casual", "trick": "Замените кроссовки на лоферы и добавьте блейзер — casual мгновенно превращается в smart casual.", "key_change": "обувь + третий слой"},
    {"from_style": "business", "to_style": "evening_out", "trick": "Снимите блейзер, расстегните верхнюю пуговицу, замените портфель на клатч — переход от офиса к ужину.", "key_change": "аксессуары + детали"},
    {"from_style": "casual", "to_style": "date_night", "trick": "Замените футболку на шёлковый топ и добавьте каблуки — джинсы заиграют по-новому.", "key_change": "верх + обувь"},
    {"from_style": "sporty", "to_style": "streetwear", "trick": "Добавьте оверсайз-куртку и statement-кроссовки — athleisure становится streetwear.", "key_change": "верхний слой + обувь"},
    {"from_style": "minimalist", "to_style": "formal", "trick": "Замените кеды на каблуки и добавьте ювелирный акцент — минималистичный total look для вечера.", "key_change": "обувь + ювелирка"},
    {"from_style": "bohemian", "to_style": "smart_casual", "trick": "Структурируйте бохо пиджаком и замените сандалии на ботильоны.", "key_change": "структурный слой + обувь"},
]


def generate_style_archetypes() -> list[dict]:
    samples: list[dict] = []
    src = "style_archetype"

    for style_key, arch in STYLE_ARCHETYPES.items():
        for gender in GENDERS:
            samples.append(_sample(
                src, "archetype_overview", _key(src, "arch", style_key, gender),
                style=style_key, gender=gender,
                description=f"{arch['ru_name']}: {arch['description']}",
                colors=arch["colors"],
                attribute_tags=[f"style:{style_key}", "type:archetype_overview"] + [f"key_piece:{p}" for p in arch["key_pieces"][:3]],
                metadata={
                    "ru_name": arch["ru_name"], "key_pieces": arch["key_pieces"],
                    "avoid": arch["avoid"], "icons": arch["icons"],
                    "materials": arch["materials"],
                },
                quality_score=0.95,
            ))

        for occasion in arch["occasions"]:
            for season in SEASONS:
                for gender in GENDERS:
                    for bt in BODY_TYPES[:4]:
                        samples.append(_sample(
                            src, "style_occasion", _key(src, "occ", style_key, occasion, season, gender, bt),
                            style=style_key, season=season, gender=gender,
                            description=f"Стиль '{arch['ru_name']}' для {occasion} ({season}): подбирайте {', '.join(arch['key_pieces'][:3])} в палитре {', '.join(arch['colors'][:3])}.",
                            colors=arch["colors"],
                            body_type_tags=[bt],
                            attribute_tags=[f"style:{style_key}", f"occasion:{occasion}", f"season:{season}"],
                            metadata={"occasion": occasion, "recommended_pieces": arch["key_pieces"]},
                            quality_score=0.85,
                        ))

    for trick in STYLING_TRICKS:
        for season in SEASONS:
            samples.append(_sample(
                src, "styling_tricks", _key(src, "trick", trick["from_style"], trick["to_style"], season),
                season=season,
                description=f"Трансформация: {trick['trick']}",
                attribute_tags=[f"from:{trick['from_style']}", f"to:{trick['to_style']}", f"key_change:{trick['key_change']}"],
                metadata=trick,
                quality_score=0.88,
            ))

    logger.info("Style archetypes: %d samples", len(samples))
    return samples


# =====================================================================
#  DOMAIN 5: BODY TYPE RECOMMENDATIONS
# =====================================================================

BODY_TYPE_RULES = {
    "hourglass": {
        "ru_name": "Песочные часы",
        "description": "Выраженная талия, пропорциональные плечи и бёдра. Подчёркивайте талию и следуйте естественным линиям тела.",
        "do": ["Платья и топы с запахом", "Приталенные силуэты", "Ремни на талии", "V-образные и округлые вырезы", "Юбки-карандаш", "Брюки со средней посадкой"],
        "avoid": ["Бесформенные оверсайз вещи", "Прямые балахоны", "Заниженная талия", "Горизонтальные полосы на бёдрах"],
        "best_silhouettes": ["wrap", "fitted", "A-line", "peplum", "bodycon"],
        "best_necklines": ["v-neck", "sweetheart", "scoop", "off-shoulder"],
        "best_lengths": ["midi", "knee", "above_knee"],
        "color_placement": "Тёмные цвета по бокам, светлый акцент на талии. Монохромные вертикали удлиняют.",
        "patterns": ["Вертикальные полосы", "Мелкий и средний принт", "Wrap-детали"],
    },
    "pear": {
        "ru_name": "Груша / Треугольник",
        "description": "Бёдра шире плеч, часто тонкая талия. Балансируйте пропорции, привлекая внимание к верхней части тела.",
        "do": ["Яркие топы и детали сверху", "Boat neck и квадратные вырезы", "Структурные плечи", "Юбки А-силуэта", "Тёмный низ + светлый верх"],
        "avoid": ["Узкие юбки на бёдрах", "Горизонтальные полосы внизу", "Принты на бёдрах", "Заниженная талия"],
        "best_silhouettes": ["A-line", "empire", "fit-and-flare", "wide-leg"],
        "best_necklines": ["boat", "square", "off-shoulder", "statement collar"],
        "best_lengths": ["midi", "maxi", "knee"],
        "color_placement": "Яркие и светлые цвета сверху, тёмные и приглушённые — снизу. Акцентные детали у лица.",
        "patterns": ["Крупный принт сверху", "Однотонный тёмный низ", "Горизонтальные полосы на верхе"],
    },
    "apple": {
        "ru_name": "Яблоко / Овал",
        "description": "Округлый торс, стройные ноги. Создавайте вертикали, подчёркивайте ноги и зону декольте.",
        "do": ["Empire-линия", "V-образные вырезы", "Прямые и расклёшённые платья", "Акцент на ноги (юбки до колена)", "Вертикальные детали"],
        "avoid": ["Обтягивающее на животе", "Широкие ремни на талии", "Горизонтальные полосы на торсе", "Объёмные верха"],
        "best_silhouettes": ["empire", "straight", "shift", "wrap"],
        "best_necklines": ["v-neck", "deep-v", "open-collar"],
        "best_lengths": ["knee", "above_knee", "midi"],
        "color_placement": "Монохромные вертикали. Тёмный центр, акценты на вырезе и ногах.",
        "patterns": ["Вертикальные полосы", "Мелкий принт", "Асимметричные детали"],
    },
    "rectangle": {
        "ru_name": "Прямоугольник / H-силуэт",
        "description": "Плечи, талия и бёдра примерно одной ширины. Создавайте иллюзию талии и изгибов.",
        "do": ["Пеплум", "Баска", "Ремни на талии", "Текстурный микс", "Многослойность", "Юбки с воланами"],
        "avoid": ["Прямые бесформенные платья", "Однотонные прямые силуэты без деталей"],
        "best_silhouettes": ["peplum", "fit-and-flare", "wrap", "belted"],
        "best_necklines": ["sweetheart", "v-neck", "statement collar"],
        "best_lengths": ["above_knee", "knee", "midi"],
        "color_placement": "Контрастные верх и низ для создания визуальной талии. Двухцветные платья.",
        "patterns": ["Цветочные принты", "Детали на талии", "Текстурные панели"],
    },
    "inverted_triangle": {
        "ru_name": "Перевёрнутый треугольник / V-силуэт",
        "description": "Широкие плечи, узкие бёдра. Балансируйте, добавляя объём внизу и смягчая линию плеч.",
        "do": ["Широкие и расклёшённые брюки", "Юбки А-силуэта", "V-образные вырезы", "Детали и объём на бёдрах", "Реглан"],
        "avoid": ["Подплечники", "Boat neck", "Пышные рукава", "Горизонтальные полосы на плечах"],
        "best_silhouettes": ["A-line", "wide-leg", "flared", "wrap"],
        "best_necklines": ["v-neck", "deep-v", "raglan", "halter"],
        "best_lengths": ["midi", "maxi", "above_knee"],
        "color_placement": "Тёмный верх + светлый или яркий низ. Акценты ниже талии.",
        "patterns": ["Принты на нижней части", "Однотонный верх", "Горизонтальные полосы внизу"],
    },
    "athletic": {
        "ru_name": "Атлетичный / Спортивный",
        "description": "Широкие плечи, развитая мускулатура, мало изгибов. Добавляйте женственные детали и мягкие линии.",
        "do": ["Мягкие ткани", "Обёрточные платья", "Баска и пеплум", "Юбки с движением", "Деликатные украшения"],
        "avoid": ["Слишком обтягивающее", "Спортивные ткани для выхода", "Прямые жёсткие силуэты"],
        "best_silhouettes": ["wrap", "peplum", "A-line", "draped"],
        "best_necklines": ["v-neck", "sweetheart", "off-shoulder"],
        "best_lengths": ["knee", "midi", "above_knee"],
        "color_placement": "Мягкие цвета у лица. Монохромные образы с текстурным интересом.",
        "patterns": ["Цветочные", "Абстрактные", "Мягкие геометрические"],
    },
    "petite": {
        "ru_name": "Миниатюрный",
        "description": "Рост ниже 162 см. Создавайте вертикали и пропорции, избегайте визуально укорачивающих элементов.",
        "do": ["Монохромные образы", "Вертикальные линии", "Высокая посадка", "Укороченные жакеты", "V-образные вырезы", "Каблуки или платформа"],
        "avoid": ["Крупные принты", "Макси-длина (если не моно)", "Широкие ремни", "Объёмная многослойность", "Заниженная талия"],
        "best_silhouettes": ["high-waist", "cropped", "column", "fitted"],
        "best_necklines": ["v-neck", "scoop", "open-collar"],
        "best_lengths": ["above_knee", "knee", "midi"],
        "color_placement": "Монохромные вертикали. Один цвет сверху донизу визуально вытягивает. Каблук в тон брюкам.",
        "patterns": ["Мелкий принт", "Вертикальные полосы", "Тон-в-тон"],
    },
    "plus_size": {
        "ru_name": "Плюс-сайз",
        "description": "Пышные формы. Структурированные вещи, правильная посадка и уверенные цвета — ключ к элегантности.",
        "do": ["Структурированные ткани", "Wrap-силуэт", "V-образные вырезы", "Правильная посадка (не oversize, не tight)", "Тёмный монохром", "Каблуки"],
        "avoid": ["Бесформенный оверсайз", "Слишком обтягивающее", "Мелкий принт на большой площади", "Горизонтальные полосы"],
        "best_silhouettes": ["wrap", "A-line", "empire", "structured"],
        "best_necklines": ["v-neck", "sweetheart", "scoop"],
        "best_lengths": ["knee", "midi", "below_knee"],
        "color_placement": "Тёмные цвета вертикальными блоками. Яркие акценты у лица. Единый цвет вытягивает.",
        "patterns": ["Средний принт", "Вертикальные линии", "Диагональные детали"],
    },
}


def generate_body_type() -> list[dict]:
    samples: list[dict] = []
    src = "body_type"

    for bt, rules in BODY_TYPE_RULES.items():
        for gender in ["female", "unisex"]:
            samples.append(_sample(
                src, "body_type_overview", _key(src, "bt", bt, gender),
                gender=gender,
                description=f"Тип фигуры '{rules['ru_name']}': {rules['description']}",
                body_type_tags=[bt],
                attribute_tags=[f"body_type:{bt}", "type:overview"],
                metadata={
                    "ru_name": rules["ru_name"], "do": rules["do"], "avoid": rules["avoid"],
                    "best_silhouettes": rules["best_silhouettes"], "best_necklines": rules["best_necklines"],
                    "color_placement": rules["color_placement"],
                },
                quality_score=0.95,
            ))

        for sil in rules["best_silhouettes"]:
            for season in SEASONS:
                for gender in GENDERS:
                    for occasion in OCCASIONS[:5]:
                        samples.append(_sample(
                            src, "body_silhouette", _key(src, "sil", bt, sil, season, gender, occasion),
                            season=season, gender=gender,
                            description=f"Силуэт '{sil}' для фигуры '{rules['ru_name']}' ({occasion}, {season}): рекомендуется.",
                            body_type_tags=[bt],
                            attribute_tags=[f"body_type:{bt}", f"silhouette:{sil}", "recommendation:positive", f"occasion:{occasion}"],
                            metadata={"silhouette": sil, "body_type": bt, "effect": "flattering"},
                            quality_score=0.88,
                        ))

        for neck in rules["best_necklines"]:
            samples.append(_sample(
                src, "body_neckline", _key(src, "neck", bt, neck),
                description=f"Вырез '{neck}' для фигуры '{rules['ru_name']}': визуально улучшает пропорции.",
                body_type_tags=[bt],
                attribute_tags=[f"body_type:{bt}", f"neckline:{neck}", "recommendation:positive"],
                metadata={"neckline": neck, "body_type": bt},
                quality_score=0.85,
            ))

        for length in rules["best_lengths"]:
            for season in SEASONS:
                samples.append(_sample(
                    src, "body_length", _key(src, "len", bt, length, season),
                    season=season,
                    description=f"Длина '{length}' для фигуры '{rules['ru_name']}': оптимальная длина.",
                    body_type_tags=[bt],
                    attribute_tags=[f"body_type:{bt}", f"length:{length}", "recommendation:positive"],
                    metadata={"length": length, "body_type": bt},
                    quality_score=0.83,
                ))

        samples.append(_sample(
            src, "body_color_placement", _key(src, "color_place", bt),
            description=f"Цветовые зоны для фигуры '{rules['ru_name']}': {rules['color_placement']}",
            body_type_tags=[bt],
            attribute_tags=[f"body_type:{bt}", "type:color_placement"],
            metadata={"color_strategy": rules["color_placement"], "patterns": rules["patterns"]},
            quality_score=0.90,
        ))

        samples.append(_sample(
            src, "body_pattern_rules", _key(src, "pattern", bt),
            description=f"Принты для фигуры '{rules['ru_name']}': рекомендуются {', '.join(rules['patterns'])}.",
            body_type_tags=[bt],
            attribute_tags=[f"body_type:{bt}", "type:pattern_rules"] + [f"pattern:{p}" for p in rules["patterns"]],
            metadata={"recommended_patterns": rules["patterns"]},
            quality_score=0.85,
        ))

    for bt1, bt2 in itertools.combinations(BODY_TYPES, 2):
        r1, r2 = BODY_TYPE_RULES[bt1], BODY_TYPE_RULES[bt2]
        shared_sil = set(r1["best_silhouettes"]) & set(r2["best_silhouettes"])
        if shared_sil:
            samples.append(_sample(
                src, "body_type_shared", _key(src, "shared", bt1, bt2),
                description=f"Общие силуэты для '{r1['ru_name']}' и '{r2['ru_name']}': {', '.join(shared_sil)}.",
                body_type_tags=[bt1, bt2],
                attribute_tags=[f"body_type:{bt1}", f"body_type:{bt2}", "type:shared_silhouettes"],
                metadata={"shared_silhouettes": list(shared_sil)},
                quality_score=0.78,
            ))

    for bt, rules in BODY_TYPE_RULES.items():
        for style_key, arch in STYLE_ARCHETYPES.items():
            for season in SEASONS:
                samples.append(_sample(
                    src, "body_style_combo", _key(src, "bsc", bt, style_key, season),
                    style=style_key, season=season,
                    description=f"Фигура '{rules['ru_name']}' + стиль '{arch['ru_name']}' ({season}): выбирайте силуэты {', '.join(rules['best_silhouettes'][:2])} из материалов {', '.join(arch['materials'][:3])} в палитре {', '.join(arch['colors'][:3])}.",
                    colors=arch["colors"],
                    body_type_tags=[bt],
                    attribute_tags=[f"body_type:{bt}", f"style:{style_key}", f"season:{season}"],
                    metadata={"best_silhouettes": rules["best_silhouettes"], "style_materials": arch["materials"]},
                    quality_score=0.83,
                ))

    logger.info("Body type: %d samples", len(samples))
    return samples


# =====================================================================
#  DOMAIN 6: SEASONAL & TREND GUIDE
# =====================================================================

SEASONAL_PALETTES = {
    "spring": {
        "name": "Весенняя палитра",
        "colors": ["blush", "mint", "lavender", "sky_blue", "peach", "sage", "cream", "coral"],
        "description": "Весна: пастельные, свежие тона. Нежные розовые, мятные, лавандовые — пробуждение после зимы.",
        "ru_desc": "Весенняя палитра для российского климата: после долгой зимы — время светлых, радостных цветов. Пальто пастельных тонов, лёгкие шарфы.",
    },
    "summer": {
        "name": "Летняя палитра",
        "colors": ["white", "turquoise", "coral", "lime", "yellow", "sky_blue", "fuchsia", "orange"],
        "description": "Лето: яркие, насыщенные цвета. Белый, бирюзовый, коралловый — энергия и лёгкость.",
        "ru_desc": "Короткое российское лето — время максимальной яркости. Льняные платья, открытые плечи, сандалии.",
    },
    "autumn": {
        "name": "Осенняя палитра",
        "colors": ["rust", "burgundy", "olive", "mustard", "cognac", "terracotta", "forest_green", "camel"],
        "description": "Осень: тёплые земляные тона. Бордо, ржавый, горчичный — уют и глубина.",
        "ru_desc": "Российская осень: время многослойности. Кашемировые свитера, шерстяные пальто, кожаные ботинки. Тёплая палитра согревает.",
    },
    "winter": {
        "name": "Зимняя палитра",
        "colors": ["black", "navy", "emerald", "burgundy", "silver", "white", "charcoal", "cobalt"],
        "description": "Зима: глубокие, ювелирные тона. Изумрудный, сапфировый, бордо — роскошь холодного сезона.",
        "ru_desc": "Российская зима: функциональность + стиль. Пуховики, шубы, шерстяные костюмы. Тёмная база с ювелирными акцентами.",
    },
}

TRANSITION_STRATEGIES = [
    {"from": "winter", "to": "spring", "desc": "Зима→Весна: замените пуховик на шерстяное пальто, тёмную базу — на нейтральную с пастельными акцентами. Добавьте лёгкий шарф.", "colors": ["beige", "lavender", "sky_blue"]},
    {"from": "spring", "to": "summer", "desc": "Весна→Лето: уберите верхний слой, перейдите на лён и хлопок. Пастель → яркие цвета. Закрытая обувь → открытая.", "colors": ["white", "coral", "turquoise"]},
    {"from": "summer", "to": "autumn", "desc": "Лето→Осень: добавьте слои (кардиган, жакет). Яркие → тёплые земляные тона. Начните вводить шерсть и замшу.", "colors": ["rust", "olive", "camel"]},
    {"from": "autumn", "to": "winter", "desc": "Осень→Зима: утеплите многослойность. Добавьте пуховик/шубу, шерстяные аксессуары. Земляные → тёмные ювелирные тона.", "colors": ["navy", "emerald", "burgundy"]},
]

RUSSIAN_CLIMATE_TIPS = [
    {"temp_range": "-25..-10°C", "season": "winter", "desc": "Экстремальный холод: пуховик или шуба обязательны. Под низ — термобельё, шерстяной свитер, утеплённые брюки. Обувь на меху. Шапка, перчатки, шарф.", "style": "casual", "colors": ["black", "navy", "charcoal"]},
    {"temp_range": "-10..0°C", "season": "winter", "desc": "Умеренный мороз: тёплое пальто + свитер + рубашка. Ботинки на толстой подошве. Кашемировый шарф как акцент.", "style": "smart_casual", "colors": ["charcoal", "camel", "burgundy"]},
    {"temp_range": "0..10°C", "season": "spring", "desc": "Начало весны / поздняя осень: тренч или лёгкое пальто. Многослойность 2-3 слоя. Непромокаемая обувь.", "style": "smart_casual", "colors": ["beige", "navy", "sage"]},
    {"temp_range": "10..20°C", "season": "spring", "desc": "Тёплая весна: жакет или кардиган достаточно. Лёгкие ткани, переходная обувь (лоферы, ботильоны).", "style": "casual", "colors": ["cream", "lavender", "mint"]},
    {"temp_range": "20..30°C", "season": "summer", "desc": "Жаркое лето: максимум лёгкости. Лён, хлопок, вискоза. Открытая обувь. Головной убор от солнца.", "style": "casual", "colors": ["white", "sky_blue", "coral"]},
    {"temp_range": "10..20°C", "season": "autumn", "desc": "Золотая осень: идеальное время для layering. Кожаная куртка + свитер + рубашка. Ботинки, шарфы.", "style": "smart_casual", "colors": ["cognac", "olive", "mustard"]},
]


def generate_seasonal_trends() -> list[dict]:
    samples: list[dict] = []
    src = "seasonal_trend"

    for season, palette in SEASONAL_PALETTES.items():
        for style in STYLES:
            for gender in GENDERS:
                samples.append(_sample(
                    src, "seasonal_palette", _key(src, "pal", season, style, gender),
                    style=style, season=season, gender=gender,
                    description=f"{palette['name']}: {palette['description']} {palette['ru_desc']}",
                    colors=palette["colors"],
                    attribute_tags=[f"season:{season}", f"style:{style}", "type:seasonal_palette"],
                    metadata={"palette_name": palette["name"]},
                    quality_score=0.88,
                ))

    for tr in TRANSITION_STRATEGIES:
        for style in STYLES:
            for gender in GENDERS:
                for bt in BODY_TYPES:
                    samples.append(_sample(
                        src, "transition", _key(src, "trans", tr["from"], tr["to"], style, gender, bt),
                        style=style, gender=gender,
                        description=tr["desc"],
                        colors=tr["colors"],
                        body_type_tags=[bt],
                        attribute_tags=[f"transition:{tr['from']}_to_{tr['to']}", f"style:{style}", "type:transitional"],
                        metadata={"from_season": tr["from"], "to_season": tr["to"]},
                        quality_score=0.87,
                    ))

    for tip in RUSSIAN_CLIMATE_TIPS:
        for gender in GENDERS:
            for bt in BODY_TYPES:
                samples.append(_sample(
                    src, "russian_climate", _key(src, "ru_climate", tip["temp_range"], gender, bt),
                    style=tip["style"], season=tip["season"], gender=gender,
                    description=f"Россия, {tip['temp_range']}: {tip['desc']}",
                    colors=tip["colors"],
                    body_type_tags=[bt],
                    attribute_tags=[f"temp:{tip['temp_range']}", f"season:{tip['season']}", "region:russia"],
                    metadata={"temperature_range": tip["temp_range"], "region": "russia"},
                    quality_score=0.90,
                ))

    for season, palette in SEASONAL_PALETTES.items():
        for bt in BODY_TYPES:
            for occasion in OCCASIONS:
                for gender in GENDERS:
                    samples.append(_sample(
                        src, "season_body_occasion", _key(src, "sbo", season, bt, occasion, gender),
                        season=season, gender=gender,
                        description=f"Сезон {season}, фигура {bt}, повод {occasion}: рекомендуемая палитра {', '.join(palette['colors'][:4])}.",
                        colors=palette["colors"][:5],
                        body_type_tags=[bt],
                        attribute_tags=[f"season:{season}", f"body_type:{bt}", f"occasion:{occasion}", "type:seasonal_body_occasion"],
                        metadata={"palette": palette["name"]},
                        quality_score=0.78,
                    ))

    logger.info("Seasonal trends: %d samples", len(samples))
    return samples


# =====================================================================
#  DOMAIN 7: REAL OUTFIT COMPOSITIONS
# =====================================================================

OUTFIT_TEMPLATES = [
    {
        "name": "Парижский минимализм",
        "style": "minimalist", "season": "autumn", "gender": "female",
        "story": "Чистые линии, нейтральная палитра, безупречный крой. Меньше деталей — больше элегантности.",
        "items": [
            {"category": "top", "name": "Чёрная водолазка", "color": "black", "material": "cashmere"},
            {"category": "bottom", "name": "Бежевые широкие брюки", "color": "beige", "material": "wool"},
            {"category": "outerwear", "name": "Серое пальто оверсайз", "color": "gray", "material": "wool"},
            {"category": "shoes", "name": "Чёрные лоферы", "color": "black", "material": "leather"},
            {"category": "bag", "name": "Минималистичная чёрная сумка", "color": "black", "material": "leather"},
        ],
    },
    {
        "name": "Деловая уверенность",
        "style": "business", "season": "autumn", "gender": "female",
        "story": "Власть через стиль. Тёмная палитра + идеальная посадка = авторитет.",
        "items": [
            {"category": "top", "name": "Белая шёлковая блузка", "color": "white", "material": "silk"},
            {"category": "bottom", "name": "Тёмно-синие классические брюки", "color": "navy", "material": "gabardine"},
            {"category": "outerwear", "name": "Тёмно-синий блейзер", "color": "navy", "material": "wool"},
            {"category": "shoes", "name": "Бежевые лодочки", "color": "beige", "material": "leather"},
            {"category": "bag", "name": "Структурная тоут-сумка", "color": "cognac", "material": "leather"},
        ],
    },
    {
        "name": "Воскресный бранч",
        "style": "casual", "season": "spring", "gender": "female",
        "story": "Непринуждённая элегантность для утренней встречи с друзьями.",
        "items": [
            {"category": "top", "name": "Хлопковая тельняшка", "color": "navy", "material": "cotton"},
            {"category": "bottom", "name": "Светлые джинсы прямого кроя", "color": "sky_blue", "material": "denim"},
            {"category": "outerwear", "name": "Бежевый тренч", "color": "beige", "material": "gabardine"},
            {"category": "shoes", "name": "Белые кеды", "color": "white", "material": "leather"},
            {"category": "bag", "name": "Плетёная корзинка", "color": "tan", "material": "cotton"},
        ],
    },
    {
        "name": "Вечернее свидание",
        "style": "smart_casual", "season": "winter", "gender": "female",
        "story": "Изысканность без вычурности. Тёмные тона + мягкие текстуры.",
        "items": [
            {"category": "top", "name": "Шёлковый топ на бретелях", "color": "burgundy", "material": "silk"},
            {"category": "bottom", "name": "Чёрные брюки с высокой посадкой", "color": "black", "material": "crepe"},
            {"category": "outerwear", "name": "Кашемировое пальто", "color": "charcoal", "material": "cashmere"},
            {"category": "shoes", "name": "Чёрные ботильоны на каблуке", "color": "black", "material": "leather"},
            {"category": "accessories", "name": "Золотые серьги-кольца", "color": "gold", "material": "metal"},
        ],
    },
    {
        "name": "Уличный стиль Москва",
        "style": "streetwear", "season": "winter", "gender": "unisex",
        "story": "Московская зима: тепло + стиль. Объёмные силуэты, монохром, statement-кроссовки.",
        "items": [
            {"category": "top", "name": "Чёрный худи оверсайз", "color": "black", "material": "jersey"},
            {"category": "bottom", "name": "Чёрные утеплённые карго", "color": "black", "material": "cotton"},
            {"category": "outerwear", "name": "Пуховик-одеяло", "color": "black", "material": "down"},
            {"category": "shoes", "name": "Белые утеплённые кроссовки", "color": "white", "material": "leather"},
            {"category": "accessories", "name": "Шерстяная шапка-бини", "color": "black", "material": "wool"},
        ],
    },
    {
        "name": "Летний бохо",
        "style": "bohemian", "season": "summer", "gender": "female",
        "story": "Свобода и солнце. Натуральные ткани, земляные тона, этнические детали.",
        "items": [
            {"category": "dress", "name": "Льняное ярусное платье макси", "color": "cream", "material": "linen"},
            {"category": "shoes", "name": "Кожаные плетёные сандалии", "color": "tan", "material": "leather"},
            {"category": "bag", "name": "Соломенная сумка-корзина", "color": "tan", "material": "cotton"},
            {"category": "accessories", "name": "Широкополая шляпа", "color": "sand", "material": "cotton"},
            {"category": "accessories", "name": "Многослойные браслеты", "color": "gold", "material": "metal"},
        ],
    },
    {
        "name": "Офис casual friday",
        "style": "smart_casual", "season": "spring", "gender": "female",
        "story": "Пятничная свобода в деловых рамках. Деним встречает блейзер.",
        "items": [
            {"category": "top", "name": "Белая рубашка оверсайз", "color": "white", "material": "cotton"},
            {"category": "bottom", "name": "Тёмные джинсы straight", "color": "navy", "material": "denim"},
            {"category": "outerwear", "name": "Бежевый блейзер", "color": "beige", "material": "wool"},
            {"category": "shoes", "name": "Бежевые лоферы", "color": "beige", "material": "leather"},
            {"category": "bag", "name": "Кожаная сумка-хобо", "color": "tan", "material": "leather"},
        ],
    },
    {
        "name": "Гранж романтика",
        "style": "grunge", "season": "autumn", "gender": "female",
        "story": "Противоречие: нежное платье в жёстких объятиях кожи и грубых ботинок.",
        "items": [
            {"category": "dress", "name": "Бархатное миди-платье", "color": "plum", "material": "velvet"},
            {"category": "outerwear", "name": "Чёрная кожаная куртка", "color": "black", "material": "leather"},
            {"category": "shoes", "name": "Combat boots", "color": "black", "material": "leather"},
            {"category": "accessories", "name": "Цепочка-чокер", "color": "silver", "material": "metal"},
        ],
    },
    {
        "name": "Спортивный шик",
        "style": "sporty", "season": "spring", "gender": "unisex",
        "story": "Athleisure для города: спортивная база + стильные акценты.",
        "items": [
            {"category": "top", "name": "Белый свитшот", "color": "white", "material": "jersey"},
            {"category": "bottom", "name": "Серые джоггеры", "color": "gray", "material": "jersey"},
            {"category": "outerwear", "name": "Бомбер оливковый", "color": "olive", "material": "neoprene"},
            {"category": "shoes", "name": "Белые кроссовки", "color": "white", "material": "leather"},
            {"category": "bag", "name": "Чёрный рюкзак", "color": "black", "material": "neoprene"},
        ],
    },
    {
        "name": "Преппи осень",
        "style": "preppy", "season": "autumn", "gender": "female",
        "story": "Ivy League эстетика: клетка, кашемир, лоферы. Ухоженная классика.",
        "items": [
            {"category": "top", "name": "Кашемировый свитер с V-вырезом", "color": "navy", "material": "cashmere"},
            {"category": "top", "name": "Белая рубашка (под свитер)", "color": "white", "material": "cotton"},
            {"category": "bottom", "name": "Клетчатая юбка миди", "color": "charcoal", "material": "wool"},
            {"category": "shoes", "name": "Бордовые лоферы", "color": "burgundy", "material": "leather"},
            {"category": "bag", "name": "Кожаный сэтчел", "color": "cognac", "material": "leather"},
        ],
    },
    {
        "name": "Авангардный вечер",
        "style": "avant_garde", "season": "winter", "gender": "female",
        "story": "Мода как высказывание. Асимметрия, скульптурные формы, монохромная драма.",
        "items": [
            {"category": "top", "name": "Драпированный асимметричный топ", "color": "black", "material": "jersey"},
            {"category": "bottom", "name": "Широкие структурные брюки", "color": "black", "material": "gabardine"},
            {"category": "outerwear", "name": "Пальто-кокон", "color": "charcoal", "material": "wool"},
            {"category": "shoes", "name": "Архитектурные ботильоны", "color": "black", "material": "leather"},
            {"category": "accessories", "name": "Геометрическая брошь", "color": "silver", "material": "metal"},
        ],
    },
    {
        "name": "Романтический вечер",
        "style": "romantic", "season": "summer", "gender": "female",
        "story": "Нежность летнего вечера. Текучие ткани, пастельные тона, деликатные детали.",
        "items": [
            {"category": "dress", "name": "Шёлковое платье на запах", "color": "blush", "material": "silk"},
            {"category": "shoes", "name": "Золотые босоножки на каблуке", "color": "gold", "material": "leather"},
            {"category": "bag", "name": "Маленький клатч", "color": "cream", "material": "satin"},
            {"category": "accessories", "name": "Жемчужные серьги", "color": "cream", "material": "pearl"},
        ],
    },
    {
        "name": "Формальный приём",
        "style": "formal", "season": "winter", "gender": "female",
        "story": "Red carpet домашнего масштаба. Глубокие цвета, роскошные ткани, минимум аксессуаров.",
        "items": [
            {"category": "dress", "name": "Изумрудное платье в пол", "color": "emerald", "material": "crepe"},
            {"category": "shoes", "name": "Чёрные атласные туфли", "color": "black", "material": "satin"},
            {"category": "bag", "name": "Золотой мини-клатч", "color": "gold", "material": "metal"},
            {"category": "accessories", "name": "Бриллиантовые серьги-подвески", "color": "silver", "material": "metal"},
        ],
    },
    {
        "name": "Мужской деловой",
        "style": "business", "season": "autumn", "gender": "male",
        "story": "Классический мужской бизнес: безупречный костюм, качественные аксессуары.",
        "items": [
            {"category": "top", "name": "Голубая рубашка", "color": "sky_blue", "material": "cotton"},
            {"category": "bottom", "name": "Тёмно-серые классические брюки", "color": "charcoal", "material": "gabardine"},
            {"category": "outerwear", "name": "Тёмно-синий пиджак", "color": "navy", "material": "wool"},
            {"category": "shoes", "name": "Коричневые оксфорды", "color": "cognac", "material": "leather"},
            {"category": "accessories", "name": "Кожаный ремень", "color": "cognac", "material": "leather"},
        ],
    },
    {
        "name": "Мужской casual weekend",
        "style": "casual", "season": "spring", "gender": "male",
        "story": "Расслабленный мужской стиль на выходные: качественные базовые вещи.",
        "items": [
            {"category": "top", "name": "Серая футболка", "color": "gray", "material": "cotton"},
            {"category": "bottom", "name": "Тёмные джинсы slim", "color": "navy", "material": "denim"},
            {"category": "outerwear", "name": "Оливковая куртка", "color": "olive", "material": "cotton"},
            {"category": "shoes", "name": "Белые минималистичные кроссовки", "color": "white", "material": "leather"},
            {"category": "accessories", "name": "Часы на кожаном ремешке", "color": "brown", "material": "leather"},
        ],
    },
]

ADDITIONAL_OUTFIT_TEMPLATES = [
    {
        "name": "Мужской smart casual зима",
        "style": "smart_casual", "season": "winter", "gender": "male",
        "story": "Сдержанная мужественность: кашемир, тёмные тона, структура.",
        "items": [
            {"category": "top", "name": "Серый кашемировый свитер", "color": "charcoal", "material": "cashmere"},
            {"category": "bottom", "name": "Тёмные чиносы", "color": "navy", "material": "cotton"},
            {"category": "outerwear", "name": "Шерстяное пальто", "color": "charcoal", "material": "wool"},
            {"category": "shoes", "name": "Замшевые desert boots", "color": "brown", "material": "suede"},
        ],
    },
    {
        "name": "Свадебный гость лето",
        "style": "formal", "season": "summer", "gender": "female",
        "story": "Летняя свадьба: лёгкие ткани, пастельная палитра, элегантные аксессуары.",
        "items": [
            {"category": "dress", "name": "Шифоновое платье миди с цветочным принтом", "color": "lavender", "material": "chiffon"},
            {"category": "shoes", "name": "Босоножки на каблуке", "color": "gold", "material": "leather"},
            {"category": "bag", "name": "Сатиновый клатч", "color": "cream", "material": "satin"},
            {"category": "accessories", "name": "Жемчужное колье", "color": "cream", "material": "pearl"},
        ],
    },
    {
        "name": "Театральный вечер",
        "style": "formal", "season": "autumn", "gender": "female",
        "story": "Вечер в театре: тёмная палитра, благородные текстуры, утончённые детали.",
        "items": [
            {"category": "top", "name": "Шёлковая блузка с бантом", "color": "ivory", "material": "silk"},
            {"category": "bottom", "name": "Бархатные брюки палаццо", "color": "burgundy", "material": "velvet"},
            {"category": "outerwear", "name": "Чёрный жакет", "color": "black", "material": "gabardine"},
            {"category": "shoes", "name": "Атласные туфли", "color": "black", "material": "satin"},
            {"category": "bag", "name": "Мини-клатч", "color": "burgundy", "material": "velvet"},
        ],
    },
    {
        "name": "Путешествие комфорт",
        "style": "casual", "season": "spring", "gender": "unisex",
        "story": "Аэропорт + прогулки: максимум комфорта + минимум багажа.",
        "items": [
            {"category": "top", "name": "Мериносовый лонгслив", "color": "navy", "material": "merino"},
            {"category": "bottom", "name": "Удобные брюки-чиносы", "color": "khaki", "material": "cotton"},
            {"category": "outerwear", "name": "Лёгкий тренч", "color": "beige", "material": "gabardine"},
            {"category": "shoes", "name": "Удобные кожаные кеды", "color": "white", "material": "leather"},
            {"category": "bag", "name": "Рюкзак из натуральной кожи", "color": "brown", "material": "leather"},
        ],
    },
    {
        "name": "Собеседование женский",
        "style": "business", "season": "spring", "gender": "female",
        "story": "Первое впечатление: профессионализм и уверенность без чрезмерной строгости.",
        "items": [
            {"category": "top", "name": "Белая рубашка", "color": "white", "material": "cotton"},
            {"category": "bottom", "name": "Тёмно-синие брюки", "color": "navy", "material": "gabardine"},
            {"category": "outerwear", "name": "Пастельный блейзер", "color": "lavender", "material": "wool"},
            {"category": "shoes", "name": "Бежевые лодочки", "color": "beige", "material": "leather"},
            {"category": "bag", "name": "Кожаный тоут", "color": "navy", "material": "leather"},
        ],
    },
    {
        "name": "Кафе арт-район",
        "style": "bohemian", "season": "autumn", "gender": "female",
        "story": "Творческая атмосфера: текстуры, слои, земляные тона.",
        "items": [
            {"category": "top", "name": "Вязаный свитер оверсайз", "color": "cream", "material": "knit"},
            {"category": "bottom", "name": "Вельветовая юбка миди", "color": "rust", "material": "corduroy"},
            {"category": "shoes", "name": "Замшевые ботильоны", "color": "tan", "material": "suede"},
            {"category": "bag", "name": "Кожаная сумка-хобо", "color": "cognac", "material": "leather"},
            {"category": "accessories", "name": "Широкий шерстяной шарф", "color": "olive", "material": "wool"},
        ],
    },
    {
        "name": "Зимний гламур",
        "style": "formal", "season": "winter", "gender": "female",
        "story": "Новогодний вечер: блеск, глубокие цвета, праздничная роскошь.",
        "items": [
            {"category": "dress", "name": "Чёрное платье с пайетками", "color": "black", "material": "sequin"},
            {"category": "outerwear", "name": "Меховой палантин", "color": "cream", "material": "fur_faux"},
            {"category": "shoes", "name": "Золотые босоножки", "color": "gold", "material": "leather"},
            {"category": "bag", "name": "Серебряный мини-клатч", "color": "silver", "material": "metal"},
        ],
    },
    {
        "name": "Мужской streetwear лето",
        "style": "streetwear", "season": "summer", "gender": "male",
        "story": "Летний город: яркие акценты, свободные формы, кроссовки.",
        "items": [
            {"category": "top", "name": "Белая оверсайз-футболка", "color": "white", "material": "cotton"},
            {"category": "bottom", "name": "Широкие шорты", "color": "black", "material": "cotton"},
            {"category": "shoes", "name": "Яркие кроссовки", "color": "red", "material": "leather"},
            {"category": "accessories", "name": "Кепка", "color": "black", "material": "cotton"},
        ],
    },
    {
        "name": "Галерея opening night",
        "style": "avant_garde", "season": "autumn", "gender": "female",
        "story": "Искусство требует statement: монохром, деконструкция, архитектурные формы.",
        "items": [
            {"category": "top", "name": "Асимметричный топ", "color": "white", "material": "crepe"},
            {"category": "bottom", "name": "Широкие чёрные брюки", "color": "black", "material": "gabardine"},
            {"category": "outerwear", "name": "Деконструированный пиджак", "color": "charcoal", "material": "wool"},
            {"category": "shoes", "name": "Архитектурные мюли", "color": "black", "material": "leather"},
        ],
    },
    {
        "name": "Preppy мужской",
        "style": "preppy", "season": "spring", "gender": "male",
        "story": "Ivy League весна: поло, чиносы, лоферы — вечная классика.",
        "items": [
            {"category": "top", "name": "Синее поло", "color": "navy", "material": "cotton"},
            {"category": "bottom", "name": "Бежевые чиносы", "color": "beige", "material": "cotton"},
            {"category": "shoes", "name": "Коричневые лоферы", "color": "cognac", "material": "leather"},
            {"category": "outerwear", "name": "Белый кардиган", "color": "white", "material": "cotton"},
        ],
    },
]

NEGATIVE_OUTFITS = [
    {
        "name": "Формальный конфликт",
        "story": "Смешение несовместимых формальностей: вечернее платье + кроссовки + рюкзак.",
        "items": [
            {"category": "dress", "name": "Атласное вечернее платье", "color": "black", "material": "satin"},
            {"category": "shoes", "name": "Спортивные кроссовки", "color": "white", "material": "polyester"},
            {"category": "bag", "name": "Нейлоновый рюкзак", "color": "black", "material": "neoprene"},
        ],
        "why_bad": "Формальности несовместимы: вечерний + спортивный. Обувь и сумка обесценивают платье.",
    },
    {
        "name": "Сезонный хаос",
        "story": "Зимние и летние вещи в одном образе.",
        "items": [
            {"category": "top", "name": "Шерстяной свитер", "color": "burgundy", "material": "wool"},
            {"category": "bottom", "name": "Льняные шорты", "color": "cream", "material": "linen"},
            {"category": "shoes", "name": "Меховые ботинки", "color": "brown", "material": "fur_faux"},
        ],
        "why_bad": "Сезонная несовместимость: шерсть и мех + лёгкий лён и шорты. Температурный конфликт.",
    },
    {
        "name": "Цветовая катастрофа",
        "story": "Слишком много конкурирующих ярких цветов без нейтральной базы.",
        "items": [
            {"category": "top", "name": "Красный свитер", "color": "red", "material": "knit"},
            {"category": "bottom", "name": "Оранжевые брюки", "color": "orange", "material": "cotton"},
            {"category": "shoes", "name": "Фуксиевые туфли", "color": "fuchsia", "material": "leather"},
            {"category": "bag", "name": "Жёлтая сумка", "color": "yellow", "material": "leather"},
        ],
        "why_bad": "Четыре ярких тёплых цвета конкурируют. Нет нейтральной базы и правила 60-30-10.",
    },
    {
        "name": "Текстурный конфликт",
        "story": "Несовместимые текстуры и стили.",
        "items": [
            {"category": "top", "name": "Кружевная блузка", "color": "cream", "material": "lace"},
            {"category": "bottom", "name": "Неопреновые спортивные брюки", "color": "black", "material": "neoprene"},
            {"category": "shoes", "name": "Резиновые сапоги", "color": "yellow", "material": "polyester"},
        ],
        "why_bad": "Романтическое кружево + техно-неопрен + утилитарная резина — три конфликтующих стиля.",
    },
    {
        "name": "Пропорциональная ошибка",
        "story": "Всё оверсайз, потеря фигуры.",
        "items": [
            {"category": "top", "name": "Огромный свитер-платье", "color": "gray", "material": "knit"},
            {"category": "bottom", "name": "Широкие мешковатые брюки", "color": "gray", "material": "cotton"},
            {"category": "shoes", "name": "Массивные платформы", "color": "black", "material": "leather"},
        ],
        "why_bad": "Нет контраста объёмов: всё максимально oversized. Фигура теряется, образ выглядит неряшливо.",
    },
]


def generate_outfit_compositions() -> list[dict]:
    samples: list[dict] = []
    src = "outfit_composition"

    all_templates = OUTFIT_TEMPLATES + ADDITIONAL_OUTFIT_TEMPLATES
    for outfit in all_templates:
        colors = list({item["color"] for item in outfit["items"]})
        materials = list({item["material"] for item in outfit["items"]})
        categories = [item["category"] for item in outfit["items"]]

        for bt in BODY_TYPES:
            for occasion in OCCASIONS[:6]:
                samples.append(_sample(
                    src, "positive_outfit", _key(src, "pos", outfit["name"][:20], bt, occasion),
                    style=outfit["style"], season=outfit["season"], gender=outfit["gender"],
                    description=f"{outfit['name']}: {outfit['story']}",
                    colors=colors,
                    body_type_tags=[bt],
                    attribute_tags=[f"style:{outfit['style']}", f"occasion:{occasion}", "compatibility:positive"]
                        + [f"category:{c}" for c in categories]
                        + [f"material:{m}" for m in materials],
                    metadata={
                        "outfit_name": outfit["name"], "items": outfit["items"],
                        "compatibility_score": 0.92,
                    },
                    quality_score=0.90,
                ))

    for neg in NEGATIVE_OUTFITS:
        colors = list({item["color"] for item in neg["items"]})
        samples.append(_sample(
            src, "negative_outfit", _key(src, "neg", neg["name"][:20]),
            description=f"НЕГАТИВНЫЙ ПРИМЕР: {neg['name']}. {neg['story']} Почему плохо: {neg['why_bad']}",
            colors=colors,
            attribute_tags=["compatibility:negative", "type:anti_example"],
            metadata={
                "outfit_name": neg["name"], "items": neg["items"],
                "why_bad": neg["why_bad"], "compatibility_score": 0.15,
            },
            quality_score=0.88,
        ))

    for style_key, arch in STYLE_ARCHETYPES.items():
        for occasion in arch["occasions"]:
            for season in SEASONS:
                for gender in GENDERS:
                    for bt in BODY_TYPES:
                        items = []
                        style_caps = CAPSULE_FORMULAS.get(style_key)
                        if style_caps:
                            essentials = style_caps["essentials"]
                            for cat in ["top", "bottom", "outerwear", "shoes"]:
                                cat_items = [e for e in essentials if e["category"] == cat]
                                if cat_items:
                                    items.append(random.choice(cat_items))
                        if items:
                            colors = list({i["color"] for i in items})
                            samples.append(_sample(
                                src, "generated_outfit", _key(src, "gen", style_key, occasion, season, gender, bt),
                                style=style_key, season=season, gender=gender,
                                description=f"Образ '{arch['ru_name']}' для {occasion}, {season}: {' + '.join(i['name'] for i in items)}.",
                                colors=colors,
                                body_type_tags=[bt],
                                attribute_tags=[f"style:{style_key}", f"occasion:{occasion}", "type:generated"],
                                metadata={"items": items, "compatibility_score": 0.85},
                                quality_score=0.80,
                            ))

    logger.info("Outfit compositions: %d samples", len(samples))
    return samples


# =====================================================================
#  MAIN
# =====================================================================

DOMAIN_GENERATORS = {
    "color": ("color_theory_samples.jsonl", generate_color_theory),
    "material": ("material_compatibility_samples.jsonl", generate_material_compatibility),
    "capsule": ("capsule_wardrobe_samples.jsonl", generate_capsule_wardrobe),
    "style": ("style_archetype_samples.jsonl", generate_style_archetypes),
    "body": ("body_type_samples.jsonl", generate_body_type),
    "seasonal": ("seasonal_trend_samples.jsonl", generate_seasonal_trends),
    "outfits": ("fashion_outfit_samples.jsonl", generate_outfit_compositions),
}


def write_jsonl(filepath: Path, samples: list[dict]) -> None:
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        for s in samples:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")
    logger.info("Wrote %d samples to %s", len(samples), filepath)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate fashion knowledge JSONL")
    parser.add_argument("--output-dir", default="artifacts/knowledge", help="Output directory")
    parser.add_argument("--domain", default="all", help="Domain(s) to generate: " + "|".join(list(DOMAIN_GENERATORS.keys()) + ["all"]))
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    domains = list(DOMAIN_GENERATORS.keys()) if args.domain == "all" else [d.strip() for d in args.domain.split(",")]

    total = 0
    for domain in domains:
        if domain not in DOMAIN_GENERATORS:
            logger.warning("Unknown domain: %s", domain)
            continue
        filename, generator = DOMAIN_GENERATORS[domain]
        samples = generator()
        write_jsonl(output_dir / filename, samples)
        total += len(samples)

    logger.info("Total: %d samples across %d domains", total, len(domains))


if __name__ == "__main__":
    main()
