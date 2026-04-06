"""
Core outfit generation pipeline.

Anchor-based generation with persona-aware support scoring, whole-outfit
refinement, and user-specific preference memory that learns from past
confirmations and rejections. Memory can override persona defaults over
time. No LLM calls. No cartesian product.
"""

from __future__ import annotations

import logging
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Callable

from shared.models.wardrobe import WardrobeItem

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Slot constants
# ---------------------------------------------------------------------------

SLOT_TOP = "верх"
SLOT_BOTTOM = "низ"
SLOT_SHOES = "обувь"
SLOT_OUTER = "верхняя одежда"
SLOT_DRESS = "платье"

CATEGORY_TO_SLOT: dict[str, str] = {
    "верх": SLOT_TOP,
    "низ": SLOT_BOTTOM,
    "обувь": SLOT_SHOES,
    "верхняя одежда": SLOT_OUTER,
    "платье": SLOT_DRESS,
    "платье/верх": SLOT_DRESS,
}

# ---------------------------------------------------------------------------
# Color rules
# ---------------------------------------------------------------------------

COLOR_FAMILIES: dict[str, set[str]] = {
    "neutral": {
        "чёрный", "черный", "белый", "серый", "бежевый", "кремовый",
        "black", "white", "gray", "grey", "beige", "cream", "camel", "nude",
        "айвори", "ivory",
    },
    "warm": {
        "красный", "оранжевый", "бордовый", "горчичный", "коралловый",
        "терракотовый", "рыжий",
        "red", "orange", "burgundy", "mustard", "coral", "rust", "wine",
    },
    "cool": {
        "синий", "голубой", "фиолетовый", "лавандовый", "мятный",
        "blue", "navy", "teal", "purple", "lavender", "indigo", "cobalt",
        "mint", "violet",
    },
    "earth": {
        "коричневый", "хаки", "оливковый", "зелёный", "зеленый",
        "шоколадный",
        "brown", "khaki", "olive", "green", "chocolate", "sage", "tan",
        "forest", "emerald",
    },
    "pastel": {
        "розовый", "персиковый", "лиловый", "пудровый",
        "pink", "peach", "lilac", "blush", "powder", "mauve",
    },
}

NEUTRAL_COLORS = COLOR_FAMILIES["neutral"]

CLASHING_PAIRS: list[tuple[set[str], set[str]]] = [
    ({"red", "красный"}, {"pink", "розовый"}),
    ({"orange", "оранжевый"}, {"pink", "розовый"}),
    ({"red", "красный"}, {"orange", "оранжевый"}),
]

# ---------------------------------------------------------------------------
# Formality rules
# ---------------------------------------------------------------------------

FORMALITY: dict[str, int] = {
    "кроссовки": 1, "sneakers": 1, "худи": 1, "hoodie": 1,
    "свитшот": 1, "sweatshirt": 1, "спортивные штаны": 1,
    "леггинсы": 1, "leggings": 1, "шорты": 1, "shorts": 1,
    "футболка": 2, "t-shirt": 2, "джинсы": 2, "jeans": 2,
    "кеды": 2, "кардиган": 2, "cardigan": 2, "denim": 2,
    "рубашка": 3, "shirt": 3, "чинос": 3, "chinos": 3,
    "лоферы": 3, "loafers": 3, "пиджак": 3, "blazer": 3,
    "блейзер": 3, "тренч": 3, "trench": 3, "джемпер": 3,
    "водолазка": 3, "turtleneck": 3, "свитер": 3, "sweater": 3,
    "блузка": 3, "blouse": 3, "юбка": 3, "skirt": 3,
    "брюки": 3, "trousers": 3,
    "туфли": 4, "heels": 4, "каблуки": 4,
    "платье вечернее": 4, "шёлковая блузка": 4,
    "брюки классические": 4, "пальто": 3, "coat": 3,
}

STRUCTURED_KEYWORDS: set[str] = {
    "blazer", "пиджак", "блейзер", "tailored", "приталенный",
    "trousers", "брюки", "coat", "пальто", "тренч", "trench",
    "loafers", "лоферы", "heels", "каблуки", "туфли",
    "fitted", "облегающий", "structured", "структурированный",
    "рубашка", "shirt", "straight", "прямой",
}

# ---------------------------------------------------------------------------
# Silhouette / volume rules
# ---------------------------------------------------------------------------

VOLUME_KEYWORDS: dict[str, set[str]] = {
    "slim": {"skinny", "slim", "fitted", "облегающий", "приталенный", "узкий"},
    "regular": {"straight", "regular", "classic", "прямой", "классический"},
    "relaxed": {"loose", "wide", "wide-leg", "свободный", "широкий", "relaxed"},
    "oversized": {"oversize", "oversized", "оверсайз", "объёмный", "boxy"},
}

# ---------------------------------------------------------------------------
# Temperature rules
# ---------------------------------------------------------------------------

TEMP_RANGES: dict[str, tuple[float, float]] = {
    "пуховик": (-30, 5), "puffer": (-30, 5),
    "шуба": (-30, 5), "парка": (-30, 8), "parka": (-30, 8),
    "пальто": (-10, 15), "coat": (-10, 15),
    "куртка": (-5, 18), "jacket": (-5, 18),
    "тренч": (5, 22), "trench": (5, 22),
    "шорты": (20, 45), "shorts": (20, 45),
    "лён": (18, 45), "linen": (18, 45),
    "шерсть": (-15, 18), "wool": (-15, 18), "кашемир": (-15, 18),
}

# ---------------------------------------------------------------------------
# Persona scoring profiles
# ---------------------------------------------------------------------------

SupportScorer = Callable[["WardrobeItem", "WardrobeItem"], float]


@dataclass(frozen=True)
class ScoringProfile:
    max_non_neutral_families: int = 2
    monochrome_bonus: float = 0.0
    accent_piece_bonus: float = 0.0
    multi_color_penalty_mult: float = 1.0
    formality_spread_tolerance: int = 1
    formality_weight_mult: float = 1.0
    dual_oversized_penalty: float = 0.35
    dual_fitted_score: float = 0.65
    texture_variety_bonus: float = 0.0
    novelty_weight_mult: float = 1.0
    slot_fill_k: int = 3
    anchor_formality_min: int = 1
    anchor_formality_max: int = 4
    hero_anchor_mode: bool = False
    support_scorer_id: str = "balanced"
    refine_clear_center_w: float = 1.0
    refine_competing_ideas_w: float = 1.0
    refine_boring_safe_w: float = 1.0
    refine_tonal_consistency_w: float = 1.0
    refine_visual_noise_w: float = 1.0


# ---------------------------------------------------------------------------
# Support-piece scoring strategies
# ---------------------------------------------------------------------------


def _support_balanced(anchor: WardrobeItem, candidate: WardrobeItem) -> float:
    return 0.50 * _pair_color_compat(anchor, candidate) + 0.50 * _pair_formality_compat(anchor, candidate)


def _support_quiet(anchor: WardrobeItem, candidate: WardrobeItem) -> float:
    color = _pair_color_compat(anchor, candidate)
    formality = _pair_formality_compat(anchor, candidate)
    neutral_bonus = 0.20 if _is_neutral(candidate) else -0.05
    structure_bonus = 0.12 if _is_structured(candidate) else 0.0
    volume_penalty = -0.10 if _detect_volume(candidate) >= 4 else 0.0
    # A 1-step formality elevation (e.g. heels with polished pieces) is a
    # valid Quiet Power move — offset the pair_formality penalty slightly so
    # the higher-formality piece can compete with same-level alternatives.
    cand_f = _detect_formality(candidate)
    anchor_f = _detect_formality(anchor)
    if cand_f == anchor_f + 1 and _is_structured(candidate):
        formality += 0.10
    return 0.30 * color + 0.35 * formality + neutral_bonus + structure_bonus + volume_penalty


def _support_hero(anchor: WardrobeItem, candidate: WardrobeItem) -> float:
    color = _pair_color_compat(anchor, candidate)
    formality = _pair_formality_compat(anchor, candidate)
    if _is_bold_color(anchor) and _is_bold_color(candidate):
        same_fam = _color_family((anchor.color or "").lower()) == _color_family((candidate.color or "").lower())
        compete_penalty = -0.05 if same_fam else -0.30
    else:
        compete_penalty = 0.0
    neutral_bonus = 0.25 if _is_neutral(candidate) else 0.0
    cand_f = _detect_formality(candidate)
    anchor_f = _detect_formality(anchor)
    defer_bonus = 0.08 if cand_f <= anchor_f else -0.05
    return 0.30 * color + 0.25 * formality + neutral_bonus + compete_penalty + defer_bonus


def _support_freeform(anchor: WardrobeItem, candidate: WardrobeItem) -> float:
    color = _pair_color_compat(anchor, candidate)
    formality = _pair_formality_compat(anchor, candidate)
    a_mat = (anchor.material or "").strip().lower()
    c_mat = (candidate.material or "").strip().lower()
    texture_bonus = 0.15 if (a_mat and c_mat and a_mat != c_mat) else 0.0
    color_variety_bonus = 0.0
    if _is_bold_color(anchor) and _is_bold_color(candidate):
        if _color_family((anchor.color or "").lower()) != _color_family((candidate.color or "").lower()):
            color_variety_bonus = 0.08
    return 0.30 * color + 0.20 * formality + texture_bonus + color_variety_bonus


def _support_canvas(anchor: WardrobeItem, candidate: WardrobeItem) -> float:
    color = _pair_color_compat(anchor, candidate)
    formality = _pair_formality_compat(anchor, candidate)
    neutral_bonus = 0.15 if _is_neutral(candidate) else 0.0
    bold_penalty = -0.15 if _is_bold_color(candidate) else 0.0
    a_mat = (anchor.material or "").strip().lower()
    c_mat = (candidate.material or "").strip().lower()
    texture_bonus = 0.10 if (a_mat and c_mat and a_mat != c_mat) else 0.0
    formal_penalty = -0.10 if _detect_formality(candidate) >= 4 else 0.0
    return 0.30 * color + 0.25 * formality + neutral_bonus + bold_penalty + texture_bonus + formal_penalty


def _support_urban(anchor: WardrobeItem, candidate: WardrobeItem) -> float:
    color = _pair_color_compat(anchor, candidate)
    formality = _pair_formality_compat(anchor, candidate)
    anchor_f = _detect_formality(anchor)
    cand_f = _detect_formality(candidate)
    elevation_bonus = 0.12 if abs(anchor_f - cand_f) == 1 and min(anchor_f, cand_f) <= 2 else 0.0
    sneaker_text = _item_text(candidate)
    sneaker_ok = 0.08 if any(k in sneaker_text for k in ("кроссовки", "sneakers", "кеды")) else 0.0
    return 0.35 * color + 0.25 * formality + elevation_bonus + sneaker_ok


def _support_classic(anchor: WardrobeItem, candidate: WardrobeItem) -> float:
    color = _pair_color_compat(anchor, candidate)
    formality = _pair_formality_compat(anchor, candidate)
    cand_f = _detect_formality(candidate)
    sweet_spot = 0.10 if cand_f in (2, 3) else 0.0
    structure_bonus = 0.08 if _is_structured(candidate) else 0.0
    extreme_penalty = -0.06 if cand_f == 1 else (-0.04 if cand_f == 4 else 0.0)
    return 0.40 * color + 0.35 * formality + sweet_spot + structure_bonus + extreme_penalty


SUPPORT_SCORERS: dict[str, SupportScorer] = {
    "balanced": _support_balanced,
    "quiet": _support_quiet,
    "hero": _support_hero,
    "freeform": _support_freeform,
    "canvas": _support_canvas,
    "urban": _support_urban,
    "classic": _support_classic,
}

PERSONA_PROFILES: dict[str, ScoringProfile] = {
    "quiet_power": ScoringProfile(
        max_non_neutral_families=1, monochrome_bonus=0.08, accent_piece_bonus=0.0,
        multi_color_penalty_mult=1.5, formality_spread_tolerance=1, formality_weight_mult=1.3,
        dual_oversized_penalty=0.45, dual_fitted_score=0.80, texture_variety_bonus=0.0,
        novelty_weight_mult=0.7, slot_fill_k=2, anchor_formality_min=3, anchor_formality_max=4,
        hero_anchor_mode=False, support_scorer_id="quiet",
        refine_clear_center_w=0.8, refine_competing_ideas_w=1.5, refine_boring_safe_w=0.3,
        refine_tonal_consistency_w=1.4, refine_visual_noise_w=1.6,
    ),
    "clean_canvas": ScoringProfile(
        max_non_neutral_families=1, monochrome_bonus=0.05, accent_piece_bonus=0.0,
        multi_color_penalty_mult=1.3, formality_spread_tolerance=1, formality_weight_mult=0.7,
        dual_oversized_penalty=0.55, dual_fitted_score=0.60, texture_variety_bonus=0.06,
        novelty_weight_mult=1.0, slot_fill_k=3, anchor_formality_min=1, anchor_formality_max=3,
        hero_anchor_mode=False, support_scorer_id="canvas",
        refine_clear_center_w=0.6, refine_competing_ideas_w=1.3, refine_boring_safe_w=0.2,
        refine_tonal_consistency_w=1.5, refine_visual_noise_w=1.4,
    ),
    "bold_accent": ScoringProfile(
        max_non_neutral_families=2, monochrome_bonus=-0.03, accent_piece_bonus=0.10,
        multi_color_penalty_mult=1.0, formality_spread_tolerance=1, formality_weight_mult=1.2,
        dual_oversized_penalty=0.40, dual_fitted_score=0.75, texture_variety_bonus=0.03,
        novelty_weight_mult=1.0, slot_fill_k=3, anchor_formality_min=2, anchor_formality_max=4,
        hero_anchor_mode=True, support_scorer_id="hero",
        refine_clear_center_w=1.5, refine_competing_ideas_w=1.8, refine_boring_safe_w=1.2,
        refine_tonal_consistency_w=0.8, refine_visual_noise_w=1.3,
    ),
    "free_form": ScoringProfile(
        max_non_neutral_families=3, monochrome_bonus=-0.05, accent_piece_bonus=0.0,
        multi_color_penalty_mult=0.5, formality_spread_tolerance=2, formality_weight_mult=0.6,
        dual_oversized_penalty=0.50, dual_fitted_score=0.70, texture_variety_bonus=0.10,
        novelty_weight_mult=1.5, slot_fill_k=4, anchor_formality_min=1, anchor_formality_max=4,
        hero_anchor_mode=False, support_scorer_id="freeform",
        refine_clear_center_w=0.5, refine_competing_ideas_w=0.4, refine_boring_safe_w=1.5,
        refine_tonal_consistency_w=0.5, refine_visual_noise_w=0.3,
    ),
    "modern_classic": ScoringProfile(
        max_non_neutral_families=2, monochrome_bonus=0.0, accent_piece_bonus=0.0,
        multi_color_penalty_mult=1.0, formality_spread_tolerance=1, formality_weight_mult=1.0,
        dual_oversized_penalty=0.35, dual_fitted_score=0.65, texture_variety_bonus=0.0,
        novelty_weight_mult=1.0, slot_fill_k=3, anchor_formality_min=2, anchor_formality_max=4,
        hero_anchor_mode=False, support_scorer_id="classic",
        refine_clear_center_w=1.2, refine_competing_ideas_w=1.3, refine_boring_safe_w=0.8,
        refine_tonal_consistency_w=1.2, refine_visual_noise_w=1.2,
    ),
    "urban_ease": ScoringProfile(
        max_non_neutral_families=2, monochrome_bonus=0.0, accent_piece_bonus=0.0,
        multi_color_penalty_mult=0.8, formality_spread_tolerance=2, formality_weight_mult=0.7,
        dual_oversized_penalty=0.50, dual_fitted_score=0.60, texture_variety_bonus=0.04,
        novelty_weight_mult=1.3, slot_fill_k=4, anchor_formality_min=1, anchor_formality_max=3,
        hero_anchor_mode=False, support_scorer_id="urban",
        refine_clear_center_w=0.7, refine_competing_ideas_w=0.9, refine_boring_safe_w=1.3,
        refine_tonal_consistency_w=0.8, refine_visual_noise_w=0.7,
    ),
}

DEFAULT_PERSONA = "modern_classic"


def get_profile(persona_id: str | None) -> ScoringProfile:
    return PERSONA_PROFILES.get(persona_id or DEFAULT_PERSONA, PERSONA_PROFILES[DEFAULT_PERSONA])


def _get_support_scorer(profile: ScoringProfile) -> SupportScorer:
    return SUPPORT_SCORERS.get(profile.support_scorer_id, _support_balanced)


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------


@dataclass
class ScoredOutfit:
    items: list[WardrobeItem]
    score: float = 0.0
    explanation: str = ""
    confidence: float = 0.5
    improvement: str | None = None


@dataclass
class WearHistory:
    confirmed_item_ids: dict[str, datetime] = field(default_factory=dict)
    rejected_combo_hashes: set[str] = field(default_factory=set)
    rejected_item_ids: set[str] = field(default_factory=set)
    # Extended signals for user memory
    item_confirm_counts: dict[str, int] = field(default_factory=dict)
    item_reject_counts: dict[str, int] = field(default_factory=dict)
    item_reject_recency: dict[str, datetime] = field(default_factory=dict)
    confirmed_outfits: list[list[str]] = field(default_factory=list)


# ---------------------------------------------------------------------------
# User memory — learned preferences from past behavior
# ---------------------------------------------------------------------------


@dataclass
class UserMemory:
    """Distilled preferences computed from WearHistory.confirmed_outfits."""
    preferred_formality_spread: float = -1.0
    preferred_volume_contrast: float = -1.0
    preferred_non_neutral_count: float = -1.0
    preferred_anchor_slots: Counter = field(default_factory=Counter)
    item_affinity: dict[str, float] = field(default_factory=dict)
    signal_count: int = 0


def build_user_memory(
    history: WearHistory,
    wardrobe: list[WardrobeItem],
) -> UserMemory:
    """Compute learned preferences from confirmation/rejection history."""
    mem = UserMemory()

    item_map: dict[str, WardrobeItem] = {str(i.id): i for i in wardrobe}

    # Item-level affinity: confirms push positive, rejects push negative,
    # recent rejects weigh more than old ones.
    now = datetime.now(timezone.utc)
    for item_id, count in history.item_confirm_counts.items():
        mem.item_affinity[item_id] = mem.item_affinity.get(item_id, 0.0) + min(count * 0.05, 0.20)

    for item_id, count in history.item_reject_counts.items():
        recency = history.item_reject_recency.get(item_id)
        recency_mult = 1.0
        if recency is not None:
            days_ago = (now - recency).total_seconds() / 86400
            recency_mult = max(0.3, 1.0 - days_ago / 30.0)
        penalty = min(count * 0.08, 0.30) * recency_mult
        mem.item_affinity[item_id] = mem.item_affinity.get(item_id, 0.0) - penalty

    # Pattern-level memory from confirmed outfits
    if not history.confirmed_outfits:
        return mem

    formality_spreads: list[int] = []
    volume_contrasts: list[int] = []
    non_neutral_counts: list[int] = []
    anchor_slots: Counter = Counter()

    for outfit_ids in history.confirmed_outfits:
        items = [item_map[iid] for iid in outfit_ids if iid in item_map]
        if len(items) < 2:
            continue

        formalities = [_detect_formality(i) for i in items]
        formality_spreads.append(max(formalities) - min(formalities))

        top_vol = 2
        bot_vol = 2
        for it in items:
            s = _slot(it)
            v = _detect_volume(it)
            if s in (SLOT_TOP, SLOT_DRESS):
                top_vol = v
            elif s == SLOT_BOTTOM:
                bot_vol = v
        volume_contrasts.append(abs(top_vol - bot_vol))

        colors = [(i.color or "").strip().lower() for i in items if i.color]
        fams = {_color_family(c) for c in colors} - {None}
        non_neutral_counts.append(len(fams - {"neutral"}))

        best_f = -1
        best_item = None
        for it in items:
            f = _detect_formality(it)
            if f > best_f:
                best_f = f
                best_item = it
        if best_item:
            s = _slot(best_item)
            if s:
                anchor_slots[s] += 1

    n = len(formality_spreads)
    if n > 0:
        mem.preferred_formality_spread = sum(formality_spreads) / n
        mem.preferred_volume_contrast = sum(volume_contrasts) / n
        mem.preferred_non_neutral_count = sum(non_neutral_counts) / n
        mem.preferred_anchor_slots = anchor_slots
        mem.signal_count = n

    return mem


# ---------------------------------------------------------------------------
# Memory-based scoring delta
# ---------------------------------------------------------------------------


def _score_user_memory(
    items: list[WardrobeItem],
    memory: UserMemory,
) -> float:
    """Return a delta in [-0.12, +0.12] based on how well this outfit
    matches the user's revealed preferences. Returns 0 when no history."""
    if memory.signal_count < 3:
        return 0.0

    blend = min(memory.signal_count / 20.0, 1.0)

    delta = 0.0

    # --- Item affinity: average across outfit items ---
    affinities = [memory.item_affinity.get(str(i.id), 0.0) for i in items]
    if affinities:
        avg_aff = sum(affinities) / len(affinities)
        delta += avg_aff

    # --- Formality spread match ---
    if memory.preferred_formality_spread >= 0:
        formalities = [_detect_formality(i) for i in items]
        spread = max(formalities) - min(formalities) if len(formalities) >= 2 else 0
        diff = abs(spread - memory.preferred_formality_spread)
        if diff < 0.5:
            delta += 0.04
        elif diff > 1.5:
            delta -= 0.03

    # --- Volume contrast match ---
    if memory.preferred_volume_contrast >= 0:
        top_vol = 2
        bot_vol = 2
        for it in items:
            s = _slot(it)
            v = _detect_volume(it)
            if s in (SLOT_TOP, SLOT_DRESS):
                top_vol = v
            elif s == SLOT_BOTTOM:
                bot_vol = v
        contrast = abs(top_vol - bot_vol)
        diff = abs(contrast - memory.preferred_volume_contrast)
        if diff < 0.5:
            delta += 0.03
        elif diff > 1.5:
            delta -= 0.02

    # --- Color structure match ---
    if memory.preferred_non_neutral_count >= 0:
        colors = [(i.color or "").strip().lower() for i in items if i.color]
        fams = {_color_family(c) for c in colors} - {None}
        nn = len(fams - {"neutral"})
        diff = abs(nn - memory.preferred_non_neutral_count)
        if diff < 0.5:
            delta += 0.03
        elif diff > 1.5:
            delta -= 0.02

    # --- Anchor slot preference ---
    if memory.preferred_anchor_slots:
        most_common_slot = memory.preferred_anchor_slots.most_common(1)[0][0]
        has_preferred = any(_slot(i) == most_common_slot for i in items)
        if has_preferred:
            delta += 0.02

    return max(-0.12, min(0.12, delta * blend))


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _color_family(color: str | None) -> str | None:
    if not color:
        return None
    c = color.strip().lower()
    for fam, members in COLOR_FAMILIES.items():
        if c in members or any(m in c for m in members):
            return fam
    return None


def _is_neutral(item: WardrobeItem) -> bool:
    c = (item.color or "").strip().lower()
    return c in NEUTRAL_COLORS or _color_family(c) == "neutral"


def _is_bold_color(item: WardrobeItem) -> bool:
    return not _is_neutral(item) and bool((item.color or "").strip())


def _is_structured(item: WardrobeItem) -> bool:
    text = _item_text(item)
    return any(k in text for k in STRUCTURED_KEYWORDS)


def _combo_hash(items: list[WardrobeItem]) -> str:
    return ",".join(sorted(str(i.id) for i in items))


def _slot(item: WardrobeItem) -> str | None:
    cat = (item.category or "").strip().lower()
    return CATEGORY_TO_SLOT.get(cat)


def _item_text(item: WardrobeItem) -> str:
    return f"{(item.name or '')} {(item.subcategory or '')} {(item.material or '')}".lower()


def _detect_formality(item: WardrobeItem) -> int:
    text = _item_text(item)
    for keyword, level in FORMALITY.items():
        if keyword in text:
            return level
    return 2


def _detect_volume(item: WardrobeItem) -> int:
    text = _item_text(item)
    for label, keywords in VOLUME_KEYWORDS.items():
        if any(k in text for k in keywords):
            return {"slim": 1, "regular": 2, "relaxed": 3, "oversized": 4}[label]
    return 2


def _is_rejected(item: WardrobeItem, history: WearHistory) -> bool:
    return str(item.id) in history.rejected_item_ids


def _has_hero_piece(items: list[WardrobeItem]) -> bool:
    colors = [(i.color or "").strip().lower() for i in items if i.color]
    non_neutral = [c for c in colors if c and c not in NEUTRAL_COLORS and _color_family(c) != "neutral"]
    neutral = [c for c in colors if c in NEUTRAL_COLORS or _color_family(c) == "neutral"]
    return len(non_neutral) == 1 and len(neutral) >= 2


def _count_unique_materials(items: list[WardrobeItem]) -> int:
    return len({(i.material or "").strip().lower() for i in items if i.material} - {""})


# ---------------------------------------------------------------------------
# Pairwise compatibility
# ---------------------------------------------------------------------------


def _pair_color_compat(a: WardrobeItem, b: WardrobeItem) -> float:
    ca = _color_family((a.color or "").strip().lower())
    cb = _color_family((b.color or "").strip().lower())
    if ca is None or cb is None:
        return 0.6
    if ca == cb:
        return 0.9
    if "neutral" in (ca, cb):
        return 0.85
    for set_a, set_b in CLASHING_PAIRS:
        al = (a.color or "").strip().lower()
        bl = (b.color or "").strip().lower()
        if (al in set_a and bl in set_b) or (al in set_b and bl in set_a):
            return 0.1
    return 0.6


def _pair_formality_compat(a: WardrobeItem, b: WardrobeItem) -> float:
    spread = abs(_detect_formality(a) - _detect_formality(b))
    if spread == 0:
        return 1.0
    if spread == 1:
        return 0.85
    if spread == 2:
        return 0.45
    return 0.15


# ---------------------------------------------------------------------------
# Persona-aware slot filling
# ---------------------------------------------------------------------------


def _best_for_slot(
    anchor: WardrobeItem,
    candidates: list[WardrobeItem],
    history: WearHistory,
    scorer: SupportScorer,
    top_k: int = 3,
) -> list[WardrobeItem]:
    valid = [c for c in candidates if not _is_rejected(c, history)]
    if not valid:
        return []
    scored = sorted(valid, key=lambda c: scorer(anchor, c), reverse=True)
    top = scored[:top_k]

    if len(top) >= 2:
        top_formalities = {_detect_formality(i) for i in top}
        if len(top_formalities) == 1:
            for c in scored[top_k:]:
                if _detect_formality(c) not in top_formalities:
                    top[-1] = c
                    break

    return top


def _anchor_ok(item: WardrobeItem, profile: ScoringProfile, history: WearHistory) -> bool:
    if _is_rejected(item, history):
        return False
    f = _detect_formality(item)
    return profile.anchor_formality_min <= f <= profile.anchor_formality_max


# ---------------------------------------------------------------------------
# Candidate generation
# ---------------------------------------------------------------------------


def _generate_standard_candidates(
    by_slot: dict[str, list[WardrobeItem]], temp: float | None,
    history: WearHistory, profile: ScoringProfile, scorer: SupportScorer,
) -> list[list[WardrobeItem]]:
    tops = by_slot.get(SLOT_TOP, [])
    bottoms = by_slot.get(SLOT_BOTTOM, [])
    shoes = by_slot.get(SLOT_SHOES, [])
    outers = by_slot.get(SLOT_OUTER, [])
    dresses = by_slot.get(SLOT_DRESS, [])
    need_outer = temp is not None and temp < 15
    k = profile.slot_fill_k
    candidates: list[list[WardrobeItem]] = []

    for anchor in tops:
        if not _anchor_ok(anchor, profile, history):
            continue
        for bottom in _best_for_slot(anchor, bottoms, history, scorer, top_k=k):
            for shoe in _best_for_slot(anchor, shoes, history, scorer, top_k=max(k - 1, 1)):
                combo: list[WardrobeItem] = [anchor, bottom, shoe]
                if need_outer and outers:
                    bo = _best_for_slot(anchor, outers, history, scorer, top_k=1)
                    if bo:
                        combo.append(bo[0])
                candidates.append(combo)

    for anchor in dresses:
        if not _anchor_ok(anchor, profile, history):
            continue
        for shoe in _best_for_slot(anchor, shoes, history, scorer, top_k=max(k - 1, 1)):
            combo = [anchor, shoe]
            if need_outer and outers:
                bo = _best_for_slot(anchor, outers, history, scorer, top_k=1)
                if bo:
                    combo.append(bo[0])
            candidates.append(combo)

    if need_outer:
        for anchor in outers:
            if not _anchor_ok(anchor, profile, history):
                continue
            for top in _best_for_slot(anchor, tops, history, scorer, top_k=max(k - 1, 1)):
                for bottom in _best_for_slot(anchor, bottoms, history, scorer, top_k=max(k - 1, 1)):
                    for shoe in _best_for_slot(anchor, shoes, history, scorer, top_k=1):
                        candidates.append([top, bottom, shoe, anchor])

    return candidates


def _generate_hero_candidates(
    by_slot: dict[str, list[WardrobeItem]], temp: float | None,
    history: WearHistory, profile: ScoringProfile, scorer: SupportScorer,
) -> list[list[WardrobeItem]]:
    all_items = [item for items in by_slot.values() for item in items]
    bold_items = [i for i in all_items if _is_bold_color(i) and _anchor_ok(i, profile, history)]
    if not bold_items:
        return []

    tops = by_slot.get(SLOT_TOP, [])
    bottoms = by_slot.get(SLOT_BOTTOM, [])
    shoes = by_slot.get(SLOT_SHOES, [])
    outers = by_slot.get(SLOT_OUTER, [])
    need_outer = temp is not None and temp < 15
    k = profile.slot_fill_k
    candidates: list[list[WardrobeItem]] = []

    for hero in bold_items:
        hero_slot = _slot(hero)
        if hero_slot is None:
            continue

        if hero_slot == SLOT_DRESS:
            for shoe in _best_for_slot(hero, shoes, history, scorer, top_k=k):
                combo = [hero, shoe]
                if need_outer and outers:
                    fo = _best_for_slot(hero, outers, history, scorer, top_k=1)
                    if fo:
                        combo.append(fo[0])
                candidates.append(combo)
            continue

        slots_to_fill: dict[str, list[WardrobeItem]] = {}
        if hero_slot != SLOT_TOP:
            slots_to_fill[SLOT_TOP] = tops
        if hero_slot != SLOT_BOTTOM:
            slots_to_fill[SLOT_BOTTOM] = bottoms
        if hero_slot != SLOT_SHOES:
            slots_to_fill[SLOT_SHOES] = shoes

        filled = {sn: _best_for_slot(hero, pool, history, scorer, top_k=k) for sn, pool in slots_to_fill.items()}
        for ft in filled.get(SLOT_TOP, [None]):  # type: ignore[list-item]
            for fb in filled.get(SLOT_BOTTOM, [None]):  # type: ignore[list-item]
                for fs in filled.get(SLOT_SHOES, [None]):  # type: ignore[list-item]
                    combo = [hero]
                    for piece in (ft, fb, fs):
                        if piece is not None:
                            combo.append(piece)
                    if need_outer and outers and hero_slot != SLOT_OUTER:
                        fo = _best_for_slot(hero, outers, history, scorer, top_k=1)
                        if fo:
                            combo.append(fo[0])
                    if len(combo) >= 3:
                        candidates.append(combo)

    return candidates


def _generate_candidates(
    by_slot: dict[str, list[WardrobeItem]], temp: float | None,
    history: WearHistory, profile: ScoringProfile,
) -> list[list[WardrobeItem]]:
    scorer = _get_support_scorer(profile)
    candidates: list[list[WardrobeItem]] = []
    candidates.extend(_generate_standard_candidates(by_slot, temp, history, profile, scorer))
    if profile.hero_anchor_mode:
        candidates.extend(_generate_hero_candidates(by_slot, temp, history, profile, scorer))
    return candidates


# ---------------------------------------------------------------------------
# Scoring functions (raw)
# ---------------------------------------------------------------------------


def _score_color_harmony_raw(items: list[WardrobeItem]) -> tuple[float, int]:
    colors_lower = {(i.color or "").strip().lower() for i in items if i.color}
    families = {_color_family(c) for c in colors_lower} - {None}
    for set_a, set_b in CLASHING_PAIRS:
        if (colors_lower & set_a) and (colors_lower & set_b):
            return 0.15, len(families - {"neutral"})
    n = len(families - {"neutral"})
    if n == 0:
        return 0.80, 0
    if n == 1:
        return 1.0, 1
    if n == 2:
        return 0.65, 2
    return 0.35, n


def _score_weather(items: list[WardrobeItem], temp: float) -> float:
    has_outer = any(_slot(i) == SLOT_OUTER for i in items)
    if temp < 10 and not has_outer:
        return 0.2
    if temp > 25 and has_outer:
        return 0.25
    penalty = 0.0
    for item in items:
        text = _item_text(item)
        for keyword, (lo, hi) in TEMP_RANGES.items():
            if keyword in text and not (lo <= temp <= hi):
                penalty += 0.25
    return max(1.0 - penalty, 0.0)


def _score_novelty_raw(items: list[WardrobeItem], history: WearHistory) -> float:
    if not history.confirmed_item_ids:
        return 0.5
    now = datetime.now(timezone.utc)
    worst = 0.0
    for item in items:
        last_worn = history.confirmed_item_ids.get(str(item.id))
        if last_worn is None:
            continue
        days = (now - last_worn).total_seconds() / 86400
        if days < 2:
            worst = max(worst, 0.95)
        elif days < 4:
            worst = max(worst, 0.7)
        elif days < 7:
            worst = max(worst, 0.4)
        else:
            worst = max(worst, 0.1)
    return 1.0 - worst


def _score_style_coherence_raw(items: list[WardrobeItem]) -> tuple[float, float, int, int]:
    formalities = [_detect_formality(i) for i in items]
    if len(formalities) < 2:
        return 0.7, 0.7, 2, 2
    spread = max(formalities) - min(formalities)
    formality_score = {0: 1.0, 1: 0.9, 2: 0.5}.get(spread, 0.2)

    top_vol = 2
    bottom_vol = 2
    for item in items:
        s = _slot(item)
        v = _detect_volume(item)
        if s in (SLOT_TOP, SLOT_DRESS):
            top_vol = v
        elif s == SLOT_BOTTOM:
            bottom_vol = v
    contrast = abs(top_vol - bottom_vol)
    if contrast >= 2:
        silhouette_score = 1.0
    elif contrast == 1:
        silhouette_score = 0.85
    elif top_vol == bottom_vol == 2:
        silhouette_score = 0.7
    elif top_vol >= 3 and bottom_vol >= 3:
        silhouette_score = 0.35
    else:
        silhouette_score = 0.65
    return formality_score, silhouette_score, top_vol, bottom_vol


# ---------------------------------------------------------------------------
# Whole-outfit refinement
# ---------------------------------------------------------------------------


def _refine_outfit(items: list[WardrobeItem], profile: ScoringProfile) -> float:
    n = len(items)
    if n < 2:
        return 0.0

    non_neutral_items = [i for i in items if _is_bold_color(i)]
    neutral_items = [i for i in items if _is_neutral(i)]
    formalities = [_detect_formality(i) for i in items]
    volumes = [_detect_volume(i) for i in items]
    materials = {(i.material or "").strip().lower() for i in items if i.material} - {""}

    colors = [(i.color or "").strip().lower() for i in items if i.color]
    families_set = {_color_family(c) for c in colors} - {None}
    non_neutral_fams = families_set - {"neutral"}

    clear_center = 0.0
    if len(non_neutral_items) == 1 and len(neutral_items) >= 2:
        clear_center = 0.06
    elif n >= 3 and len(set(formalities)) >= 2:
        f_sorted = sorted(formalities, reverse=True)
        if f_sorted[0] - f_sorted[1] >= 1:
            clear_center = 0.03

    competing = 0.0
    bold_families = {_color_family((i.color or "").lower()) for i in non_neutral_items} - {None}
    if len(bold_families) >= 2:
        competing -= 0.06
    if len(formalities) >= 3 and (max(formalities) - min(formalities)) >= 3:
        competing -= 0.05
    if len(set(volumes)) >= 3:
        competing -= 0.03

    boring = 0.0
    if not non_neutral_items and len(set(formalities)) == 1 and len(set(volumes)) == 1:
        boring = -0.06
    elif not non_neutral_items and len(materials) <= 1:
        boring = -0.04

    tonal = 0.0
    warm_fams = non_neutral_fams & {"warm", "earth"}
    cool_fams = non_neutral_fams & {"cool", "pastel"}
    if non_neutral_fams:
        if non_neutral_fams == warm_fams or non_neutral_fams == cool_fams:
            tonal = 0.05
        elif warm_fams and cool_fams:
            tonal = -0.03

    signal_count = len(non_neutral_fams) + len(materials) + len(set(formalities))
    noise = 0.0
    if signal_count >= 8:
        noise = -0.08
    elif signal_count >= 6:
        noise = -0.04

    delta = (
        clear_center * profile.refine_clear_center_w
        + competing * profile.refine_competing_ideas_w
        + boring * profile.refine_boring_safe_w
        + tonal * profile.refine_tonal_consistency_w
        + noise * profile.refine_visual_noise_w
    )
    return max(-0.15, min(0.15, delta))


# ---------------------------------------------------------------------------
# Persona-aware score assembly + user memory
# ---------------------------------------------------------------------------


def _apply_persona_scoring(
    items: list[WardrobeItem],
    temp: float | None,
    history: WearHistory,
    profile: ScoringProfile,
    memory: UserMemory,
) -> float:
    color_raw, non_neutral_count = _score_color_harmony_raw(items)
    color = color_raw
    if non_neutral_count == 0:
        color += profile.monochrome_bonus
    if non_neutral_count > profile.max_non_neutral_families:
        excess_penalty = (1.0 - color_raw) * (profile.multi_color_penalty_mult - 1.0)
        color = max(color - excess_penalty, 0.0)
    if profile.accent_piece_bonus > 0.0 and _has_hero_piece(items):
        color = min(color + profile.accent_piece_bonus, 1.0)
    color = max(0.0, min(1.0, color))

    weather = _score_weather(items, temp) if temp is not None else 0.7
    novelty = _score_novelty_raw(items, history)

    formality_raw, silhouette_raw, top_vol, bottom_vol = _score_style_coherence_raw(items)
    formalities = [_detect_formality(i) for i in items]
    spread = max(formalities) - min(formalities) if len(formalities) >= 2 else 0
    if spread <= profile.formality_spread_tolerance:
        formality_adj = max(formality_raw, 0.85)
    else:
        formality_adj = formality_raw * profile.formality_weight_mult
    formality_adj = max(0.0, min(1.0, formality_adj))

    if top_vol >= 3 and bottom_vol >= 3:
        silhouette_adj = 1.0 - profile.dual_oversized_penalty
    elif top_vol <= 1 and bottom_vol <= 1:
        silhouette_adj = profile.dual_fitted_score
    else:
        silhouette_adj = silhouette_raw

    coherence = 0.6 * formality_adj + 0.4 * silhouette_adj
    if profile.texture_variety_bonus > 0.0 and _count_unique_materials(items) >= 3:
        coherence = min(coherence + profile.texture_variety_bonus, 1.0)

    nw = 0.20 * profile.novelty_weight_mult
    remaining = 1.0 - 0.30 - 0.25 - nw
    base = 0.30 * color + 0.25 * weather + nw * novelty + remaining * coherence

    refinement = _refine_outfit(items, profile)
    user_delta = _score_user_memory(items, memory)

    return max(0.0, min(1.0, base + refinement + user_delta))


# ---------------------------------------------------------------------------
# Explanation generation — multi-angle system
# ---------------------------------------------------------------------------


_FORMALITY_LABEL = {1: "sporty", 2: "casual", 3: "polished", 4: "dressy"}
_VOLUME_LABEL = {1: "slim", 2: "clean", 3: "relaxed", 4: "oversized"}


def _explain_color(items: list[WardrobeItem]) -> str | None:
    colors = [i.color for i in items if i.color]
    unique = list(dict.fromkeys(c.strip().lower() for c in colors))[:3]
    families = {_color_family(c) for c in unique} - {None}
    non_neutral = families - {"neutral"}

    if len(unique) >= 2:
        c1, c2 = unique[0].capitalize(), unique[1].capitalize()
        if len(non_neutral) == 0:
            return f"{c1} and {c2} — tonal and clean."
        if len(non_neutral) == 1 and "neutral" in families:
            accent = next(c for c in unique if _color_family(c) != "neutral")
            return f"{accent.capitalize()} pops against a neutral base."
        return f"{c1} and {c2}."
    if len(unique) == 1:
        return f"All {unique[0]}."
    return None


def _explain_anchor(items: list[WardrobeItem]) -> str | None:
    """Name the item that anchors the outfit — the one with highest formality
    or the sole bold color piece."""
    bold = [i for i in items if _is_bold_color(i)]
    if len(bold) == 1 and bold[0].name:
        return f"Built around the {bold[0].name.lower()}."

    best = max(items, key=_detect_formality)
    others = [i for i in items if i is not best]
    if best.name and others:
        return f"The {best.name.lower()} leads this combination."
    return None


def _explain_bottom(items: list[WardrobeItem]) -> str | None:
    bottoms = [i for i in items if _slot(i) == SLOT_BOTTOM]
    if not bottoms:
        return None
    b = bottoms[0]
    vol = _detect_volume(b)
    label = _VOLUME_LABEL.get(vol, "regular")
    if b.name:
        return f"{b.name} anchors the lower half — {label} line."
    return None


def _explain_shoes(items: list[WardrobeItem]) -> str | None:
    shoes = [i for i in items if _slot(i) == SLOT_SHOES]
    if not shoes:
        return None
    s = shoes[0]
    f = _detect_formality(s)
    formalities = [_detect_formality(i) for i in items if _slot(i) != SLOT_SHOES]
    avg_rest = sum(formalities) / max(len(formalities), 1) if formalities else 2.0

    if s.name:
        if f < avg_rest - 0.5:
            return f"The {s.name.lower()} relaxes the outfit."
        if f > avg_rest + 0.5:
            return f"The {s.name.lower()} sharpens the finish."
    return None


def _explain_silhouette(items: list[WardrobeItem]) -> str | None:
    top_items = [i for i in items if _slot(i) in (SLOT_TOP, SLOT_DRESS)]
    bottom_items = [i for i in items if _slot(i) == SLOT_BOTTOM]
    if not top_items or not bottom_items:
        return None
    tv = _detect_volume(top_items[0])
    bv = _detect_volume(bottom_items[0])
    if abs(tv - bv) >= 2:
        tl = _VOLUME_LABEL.get(tv, "regular")
        bl = _VOLUME_LABEL.get(bv, "regular")
        return f"{tl.capitalize()} top against {bl} bottom creates shape."
    if tv == bv and tv != 2:
        label = _VOLUME_LABEL.get(tv, "regular")
        return f"Uniform {label} silhouette top to bottom."
    return None


def _explain_formality(items: list[WardrobeItem]) -> str | None:
    formalities = [_detect_formality(i) for i in items]
    if len(formalities) < 2:
        return None
    spread = max(formalities) - min(formalities)
    avg = sum(formalities) / len(formalities)
    label = _FORMALITY_LABEL.get(round(avg), "casual")

    if spread == 0:
        return f"All pieces at the same {label} register."
    if spread >= 2:
        lo = _FORMALITY_LABEL.get(min(formalities), "casual")
        hi = _FORMALITY_LABEL.get(max(formalities), "polished")
        return f"Mixing {lo} and {hi} deliberately."
    return None


def _explain_weather(items: list[WardrobeItem], temp: float | None) -> str | None:
    if temp is None:
        return None
    has_outer = any(_slot(i) == SLOT_OUTER for i in items)
    if temp < 5:
        return f"Layered for {temp:.0f}°C."
    if temp > 28:
        return f"Light enough for {temp:.0f}°C."
    if has_outer:
        outer = next(i for i in items if _slot(i) == SLOT_OUTER)
        if outer.name:
            return f"{outer.name} handles {temp:.0f}°C."
        return f"The outer layer handles {temp:.0f}°C."
    return f"Dressed for {temp:.0f}°C."


def _explain_novelty(items: list[WardrobeItem], history: WearHistory) -> str | None:
    now = datetime.now(timezone.utc)
    for item in items:
        last = history.confirmed_item_ids.get(str(item.id))
        if last is not None:
            days = int((now - last).total_seconds() / 86400)
            if days >= 10 and item.name:
                return f"Haven't worn {item.name} in {days} days."
    return None


def _explain_material(items: list[WardrobeItem]) -> str | None:
    mats = [i.material for i in items if i.material]
    unique_mats = list(dict.fromkeys(m.strip().lower() for m in mats))
    if len(unique_mats) >= 3:
        return f"Three textures — {', '.join(unique_mats[:3])}."
    if len(unique_mats) == 2:
        return f"{unique_mats[0].capitalize()} meets {unique_mats[1]}."
    return None


def _generate_explanation(
    items: list[WardrobeItem],
    temp: float | None,
    history: WearHistory,
    exclude: set[str] | None = None,
) -> str:
    """Build an explanation from multiple candidate angles. Picks the best
    two that haven't been used yet (tracked via *exclude* set of angle names)."""
    if exclude is None:
        exclude = set()

    angles: list[tuple[str, str | None]] = [
        ("color", _explain_color(items)),
        ("anchor", _explain_anchor(items)),
        ("bottom", _explain_bottom(items)),
        ("shoes", _explain_shoes(items)),
        ("silhouette", _explain_silhouette(items)),
        ("formality", _explain_formality(items)),
        ("material", _explain_material(items)),
        ("novelty", _explain_novelty(items, history)),
        ("weather", _explain_weather(items, temp)),
    ]

    available = [(name, text) for name, text in angles if text and name not in exclude]

    if not available:
        available = [(name, text) for name, text in angles if text]

    if not available:
        return "A solid combination from your closet."

    picked: list[str] = []
    used_names: list[str] = []
    for name, text in available:
        if len(picked) >= 2:
            break
        picked.append(text)
        used_names.append(name)

    if temp is not None and not any(n == "weather" for n in used_names):
        weather = _explain_weather(items, temp)
        if weather:
            picked.append(weather)
            used_names.append("weather")

    exclude.update(used_names)

    return " ".join(picked)


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------


def generate_daily_outfits(
    wardrobe: list[WardrobeItem],
    temp: float | None,
    history: WearHistory,
    max_outfits: int = 3,
    persona_id: str | None = None,
) -> list[ScoredOutfit]:
    profile = get_profile(persona_id)
    memory = build_user_memory(history, wardrobe)

    by_slot: dict[str, list[WardrobeItem]] = {}
    for item in wardrobe:
        slot = _slot(item)
        if slot:
            by_slot.setdefault(slot, []).append(item)

    candidates = _generate_candidates(by_slot, temp, history, profile)
    if not candidates:
        return []

    candidates = [c for c in candidates if _combo_hash(c) not in history.rejected_combo_hashes]
    if not candidates:
        return []

    scored: list[ScoredOutfit] = []
    for combo in candidates:
        total = _apply_persona_scoring(combo, temp, history, profile, memory)
        scored.append(ScoredOutfit(
            items=combo,
            score=total,
            explanation="",
            confidence=round(min(total + 0.1, 1.0), 2),
        ))

    scored.sort(key=lambda s: s.score, reverse=True)
    scored = scored[:200]

    selected: list[ScoredOutfit] = []
    used_angles: set[str] = set()
    for candidate in scored:
        if len(selected) >= max_outfits:
            break
        c_ids = {str(i.id) for i in candidate.items}
        is_diverse = True
        for existing in selected:
            e_ids = {str(i.id) for i in existing.items}
            overlap = len(c_ids & e_ids) / max(len(c_ids | e_ids), 1)
            if overlap > 0.5:
                is_diverse = False
                break
        if is_diverse:
            candidate.explanation = _generate_explanation(
                candidate.items, temp, history, exclude=used_angles,
            )
            selected.append(candidate)

    return selected
