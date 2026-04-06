#!/usr/bin/env python3
"""
Internal evaluation + regression harness for the daily outfit engine.

Run:  python -m services.daily_service.eval_harness
Exit code 0 = all checks pass, 1 = at least one failure.

Each scenario produces outfits and then runs a set of assertions and
warning checks. Failures are hard stops (the engine is wrong). Warnings
are suspicious patterns worth investigating but not blockers.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from services.daily_service.daily_engine import (
    SLOT_OUTER,
    ScoredOutfit,
    UserMemory,
    WearHistory,
    _detect_formality,
    _detect_volume,
    _score_user_memory,
    _slot,
    build_user_memory,
    generate_daily_outfits,
)
from shared.models.wardrobe import WardrobeItem


# ---------------------------------------------------------------------------
# Item factory
# ---------------------------------------------------------------------------

_USER_ID = uuid.uuid4()
_ITEM_COUNTER = 0


def _item(
    category: str,
    name: str,
    color: str | None = None,
    material: str | None = None,
    subcategory: str | None = None,
) -> WardrobeItem:
    global _ITEM_COUNTER
    _ITEM_COUNTER += 1
    return WardrobeItem(
        id=uuid.uuid4(),
        user_id=_USER_ID,
        image_url=f"https://example.com/{_ITEM_COUNTER}.jpg",
        category=category,
        name=name,
        color=color,
        material=material,
        subcategory=subcategory,
    )


# ---------------------------------------------------------------------------
# Sample wardrobes
# ---------------------------------------------------------------------------


def _wardrobe_quiet_power() -> list[WardrobeItem]:
    return [
        _item("верх", "Чёрная водолазка", "чёрный", "кашемир", "водолазка"),
        _item("верх", "Белая рубашка fitted", "белый", "хлопок", "рубашка"),
        _item("верх", "Navy блузка", "navy", "шёлк", "блузка"),
        _item("низ", "Чёрные брюки straight", "чёрный", "шерсть", "брюки"),
        _item("низ", "Серые брюки классические", "серый", "шерсть", "брюки классические"),
        _item("низ", "Тёмно-синие джинсы slim", "navy", "деним", "джинсы"),
        _item("обувь", "Чёрные лоферы", "чёрный", "кожа", "лоферы"),
        _item("обувь", "Бежевые туфли", "бежевый", "кожа", "туфли"),
        _item("верхняя одежда", "Серое пальто", "серый", "шерсть", "пальто"),
        _item("верхняя одежда", "Navy тренч", "navy", "хлопок", "тренч"),
    ]


def _wardrobe_free_form() -> list[WardrobeItem]:
    return [
        _item("верх", "Горчичный свитер oversized", "горчичный", "шерсть", "свитер"),
        _item("верх", "Розовый худи", "розовый", "хлопок", "худи"),
        _item("верх", "Оливковая рубашка", "оливковый", "лён", "рубашка"),
        _item("верх", "Лавандовый кардиган", "лавандовый", "кашемир", "кардиган"),
        _item("низ", "Широкие джинсы wide-leg", "синий", "деним", "джинсы"),
        _item("низ", "Бордовые брюки relaxed", "бордовый", "вискоза", "брюки"),
        _item("низ", "Хаки шорты", "хаки", "хлопок", "шорты"),
        _item("обувь", "Белые кроссовки", "белый", "кожа", "кроссовки"),
        _item("обувь", "Коричневые ботинки", "коричневый", "кожа", "ботинки"),
        _item("платье", "Терракотовое платье", "терракотовый", "вискоза", "платье"),
        _item("верхняя одежда", "Деним куртка", "синий", "деним", "куртка"),
    ]


def _wardrobe_urban_ease() -> list[WardrobeItem]:
    return [
        _item("верх", "Серый худи", "серый", "хлопок", "худи"),
        _item("верх", "Чёрная футболка", "чёрный", "хлопок", "футболка"),
        _item("верх", "Белая футболка", "белый", "хлопок", "футболка"),
        _item("верх", "Navy блейзер", "navy", "шерсть", "блейзер"),
        _item("низ", "Чёрные джинсы slim", "чёрный", "деним", "джинсы"),
        _item("низ", "Серые спортивные штаны", "серый", "хлопок", "спортивные штаны"),
        _item("низ", "Бежевые чинос", "бежевый", "хлопок", "чинос"),
        _item("обувь", "Белые кроссовки", "белый", "кожа", "кроссовки"),
        _item("обувь", "Чёрные кеды", "чёрный", "текстиль", "кеды"),
        _item("верхняя одежда", "Чёрная кожаная куртка", "чёрный", "кожа", "куртка"),
    ]


def _wardrobe_affinity_test() -> list[WardrobeItem]:
    return [
        _item("верх", "Любимый свитер", "navy", "кашемир", "свитер"),
        _item("верх", "Нелюбимая блузка", "розовый", "шёлк", "блузка"),
        _item("верх", "Белая рубашка", "белый", "хлопок", "рубашка"),
        _item("низ", "Любимые джинсы", "синий", "деним", "джинсы"),
        _item("низ", "Нелюбимая юбка", "красный", "полиэстер", "юбка"),
        _item("низ", "Чёрные брюки", "чёрный", "шерсть", "брюки"),
        _item("обувь", "Любимые лоферы", "коричневый", "кожа", "лоферы"),
        _item("обувь", "Нелюбимые кроссовки", "белый", "кожа", "кроссовки"),
        _item("верхняя одежда", "Бежевый тренч", "бежевый", "хлопок", "тренч"),
    ]


# ---------------------------------------------------------------------------
# History builders
# ---------------------------------------------------------------------------


def _empty_history() -> WearHistory:
    return WearHistory()


def _history_with_affinity(wardrobe: list[WardrobeItem]) -> WearHistory:
    now = datetime.now(timezone.utc)
    h = WearHistory()
    loved_ids: list[str] = []

    for item in wardrobe:
        iid = str(item.id)
        name = (item.name or "").lower()
        if "любим" in name and "нелюбим" not in name:
            h.item_confirm_counts[iid] = 5
            h.confirmed_item_ids[iid] = now - timedelta(days=3)
            loved_ids.append(iid)
        elif "нелюбим" in name:
            h.item_reject_counts[iid] = 4
            h.item_reject_recency[iid] = now - timedelta(hours=12)

    for _ in range(5):
        h.confirmed_outfits.append(loved_ids + [str(wardrobe[-1].id)])

    return h


# ---------------------------------------------------------------------------
# Scenario runner
# ---------------------------------------------------------------------------


@dataclass
class EvalResult:
    scenario: str
    persona: str
    temp: float | None
    outfits: list[ScoredOutfit]
    memory: UserMemory
    memory_deltas: list[float]


def _run_scenario(
    name: str,
    persona: str,
    wardrobe: list[WardrobeItem],
    history: WearHistory,
    temp: float | None,
) -> EvalResult:
    outfits = generate_daily_outfits(wardrobe, temp, history, max_outfits=3, persona_id=persona)
    memory = build_user_memory(history, wardrobe)
    deltas = [round(_score_user_memory(o.items, memory), 4) for o in outfits]
    return EvalResult(scenario=name, persona=persona, temp=temp,
                      outfits=outfits, memory=memory, memory_deltas=deltas)


# ---------------------------------------------------------------------------
# Checks: assertions (hard fail) and warnings (soft)
# ---------------------------------------------------------------------------


@dataclass
class CheckResult:
    name: str
    passed: bool
    detail: str


def _has_outerwear(outfit: ScoredOutfit) -> bool:
    return any(_slot(i) == SLOT_OUTER for i in outfit.items)


def _outfit_item_ids(outfit: ScoredOutfit) -> set[str]:
    return {str(i.id) for i in outfit.items}


def _check_produces_outfits(r: EvalResult) -> CheckResult:
    ok = len(r.outfits) > 0
    return CheckResult("produces_outfits", ok,
                       f"{len(r.outfits)} outfits" if ok else "ZERO outfits")


def _check_scores_in_range(r: EvalResult) -> CheckResult:
    bad = [o for o in r.outfits if not (0.0 <= o.score <= 1.0)]
    ok = len(bad) == 0
    return CheckResult("scores_in_range", ok,
                       "all in [0,1]" if ok else f"{len(bad)} scores out of range")


def _check_descending_scores(r: EvalResult) -> CheckResult:
    scores = [o.score for o in r.outfits]
    ok = all(scores[i] >= scores[i + 1] - 0.001 for i in range(len(scores) - 1))
    return CheckResult("descending_scores", ok,
                       "sorted" if ok else f"not sorted: {scores}")


def _check_outerwear_cold(r: EvalResult) -> CheckResult:
    """At temp < 10, every outfit should include outerwear."""
    if r.temp is None or r.temp >= 10:
        return CheckResult("outerwear_cold", True, "n/a (temp >= 10)")
    missing = [i for i, o in enumerate(r.outfits) if not _has_outerwear(o)]
    ok = len(missing) == 0
    return CheckResult("outerwear_cold", ok,
                       "all have outerwear" if ok else f"outfit(s) {missing} missing outerwear at {r.temp}°C")


def _check_no_outerwear_warm(r: EvalResult) -> CheckResult:
    """At temp > 25, no outfit should include outerwear."""
    if r.temp is None or r.temp <= 25:
        return CheckResult("no_outerwear_warm", True, "n/a (temp <= 25)")
    with_outer = [i for i, o in enumerate(r.outfits) if _has_outerwear(o)]
    ok = len(with_outer) == 0
    return CheckResult("no_outerwear_warm", ok,
                       "none have outerwear" if ok else f"outfit(s) {with_outer} have outerwear at {r.temp}°C")


def _check_diversity(r: EvalResult) -> CheckResult:
    """No two outfits in the top 3 should share > 50% items."""
    if len(r.outfits) < 2:
        return CheckResult("diversity", True, "< 2 outfits")
    violations: list[str] = []
    for i in range(len(r.outfits)):
        for j in range(i + 1, len(r.outfits)):
            a = _outfit_item_ids(r.outfits[i])
            b = _outfit_item_ids(r.outfits[j])
            overlap = len(a & b) / max(len(a | b), 1)
            if overlap > 0.5:
                violations.append(f"#{i + 1} vs #{j + 1}: {overlap:.0%}")
    ok = len(violations) == 0
    return CheckResult("diversity", ok,
                       "all diverse" if ok else f"overlap: {', '.join(violations)}")


def _check_explanations_nonempty(r: EvalResult) -> CheckResult:
    empty = [i for i, o in enumerate(r.outfits) if not o.explanation.strip()]
    ok = len(empty) == 0
    return CheckResult("explanations_nonempty", ok,
                       "all have explanations" if ok else f"outfit(s) {empty} have empty explanation")


def _check_explanations_varied(r: EvalResult) -> CheckResult:
    """At least 2 distinct explanations across the top 3."""
    if len(r.outfits) < 2:
        return CheckResult("explanations_varied", True, "< 2 outfits")
    unique = len({o.explanation for o in r.outfits})
    ok = unique >= 2
    return CheckResult("explanations_varied", ok,
                       f"{unique} unique" if ok else "all identical explanations")


def _check_min_items(r: EvalResult) -> CheckResult:
    """Every outfit should have at least 2 items."""
    short = [i for i, o in enumerate(r.outfits) if len(o.items) < 2]
    ok = len(short) == 0
    return CheckResult("min_items", ok,
                       "all >= 2 items" if ok else f"outfit(s) {short} have < 2 items")


# Warnings (non-fatal)

def _warn_all_same_score(r: EvalResult) -> CheckResult | None:
    if len(r.outfits) < 2:
        return None
    scores = {round(o.score, 3) for o in r.outfits}
    if len(scores) == 1:
        return CheckResult("warn_same_score", False,
                           f"all outfits scored identically: {scores.pop()}")
    return None


def _warn_very_low_scores(r: EvalResult) -> CheckResult | None:
    low = [o for o in r.outfits if o.score < 0.4]
    if low:
        return CheckResult("warn_low_scores", False,
                           f"{len(low)} outfit(s) scored below 0.4")
    return None


def _warn_memory_no_effect(r: EvalResult) -> CheckResult | None:
    """If memory has signals, at least one delta should be non-zero."""
    if r.memory.signal_count < 3:
        return None
    if all(d == 0.0 for d in r.memory_deltas):
        return CheckResult("warn_memory_no_effect", False,
                           f"memory has {r.memory.signal_count} signals but all deltas are 0")
    return None


def _warn_no_formality_variety(r: EvalResult) -> CheckResult | None:
    """If all outfits have identical formality profiles, the persona may be too narrow."""
    if len(r.outfits) < 2:
        return None
    profiles = set()
    for o in r.outfits:
        fs = tuple(sorted(_detect_formality(i) for i in o.items))
        profiles.add(fs)
    if len(profiles) == 1:
        return CheckResult("warn_formality_uniform", False,
                           "all outfits have identical formality profile")
    return None


# ---------------------------------------------------------------------------
# Cross-scenario checks
# ---------------------------------------------------------------------------


def _cross_persona_differentiation(results: list[EvalResult]) -> list[CheckResult]:
    """Scenarios with the same wardrobe but different personas should produce
    different top-1 outfits (different item sets or different scores)."""
    checks: list[CheckResult] = []
    by_wardrobe: dict[str, list[EvalResult]] = {}
    for r in results:
        wkey = ",".join(sorted(str(i.id) for o in r.outfits for i in o.items))[:64]
        by_wardrobe.setdefault(r.persona + "|" + wkey[:32], []).append(r)

    cross_groups: list[list[EvalResult]] = []
    seen = set()
    for r1 in results:
        for r2 in results:
            if r1 is r2 or r1.persona == r2.persona:
                continue
            if r1.temp != r2.temp:
                continue
            key = frozenset([r1.scenario, r2.scenario])
            if key in seen:
                continue
            if "Urban Ease wardrobe" in r1.scenario and "Urban Ease wardrobe" in r2.scenario:
                seen.add(key)
                cross_groups.append([r1, r2])

    for group in cross_groups:
        r1, r2 = group[0], group[1]
        if not r1.outfits or not r2.outfits:
            checks.append(CheckResult(
                f"persona_diff:{r1.persona}_vs_{r2.persona}", True,
                "one or both empty — trivially different"))
            continue

        ids1 = _outfit_item_ids(r1.outfits[0])
        ids2 = _outfit_item_ids(r2.outfits[0])
        scores_differ = abs(r1.outfits[0].score - r2.outfits[0].score) > 0.01
        items_differ = ids1 != ids2
        count_differ = len(r1.outfits) != len(r2.outfits)
        different = scores_differ or items_differ or count_differ

        checks.append(CheckResult(
            f"persona_diff:{r1.persona}_vs_{r2.persona}",
            different,
            f"items_differ={items_differ} scores_differ={scores_differ} count_differ={count_differ}"
        ))

    return checks


def _cross_memory_influence(results: list[EvalResult]) -> list[CheckResult]:
    """Scenarios #7 and #8 share a wardrobe; #7 has history. The top scores
    or item sets should differ."""
    checks: list[CheckResult] = []
    with_hist = [r for r in results if "strong item affinity" in r.scenario]
    without_hist = [r for r in results if "NO history" in r.scenario and "same wardrobe" in r.scenario]

    if not with_hist or not without_hist:
        return checks

    rh = with_hist[0]
    rn = without_hist[0]
    if not rh.outfits or not rn.outfits:
        checks.append(CheckResult("memory_influence", False, "one scenario has no outfits"))
        return checks

    score_diff = abs(rh.outfits[0].score - rn.outfits[0].score)
    items_h = _outfit_item_ids(rh.outfits[0])
    items_n = _outfit_item_ids(rn.outfits[0])
    different = score_diff > 0.005 or items_h != items_n

    checks.append(CheckResult(
        "memory_influence", different,
        f"score_diff={score_diff:.4f} items_same={items_h == items_n}"
    ))

    has_positive_delta = any(d > 0 for d in rh.memory_deltas)
    checks.append(CheckResult(
        "memory_positive_delta", has_positive_delta,
        f"deltas={rh.memory_deltas}"
    ))

    return checks


def _cross_outerwear_consistency(results: list[EvalResult]) -> list[CheckResult]:
    """Cold scenarios should have outerwear; warm should not."""
    checks: list[CheckResult] = []
    cold = [r for r in results if r.temp is not None and r.temp < 10 and r.outfits]
    warm = [r for r in results if r.temp is not None and r.temp > 25 and r.outfits]

    cold_without = sum(1 for r in cold for o in r.outfits if not _has_outerwear(o))
    warm_with = sum(1 for r in warm for o in r.outfits if _has_outerwear(o))

    checks.append(CheckResult(
        "global_outerwear_cold", cold_without == 0,
        f"{cold_without} cold outfits missing outerwear" if cold_without else "all cold outfits layered"
    ))
    checks.append(CheckResult(
        "global_outerwear_warm", warm_with == 0,
        f"{warm_with} warm outfits have outerwear" if warm_with else "no warm outfits over-layered"
    ))

    return checks


# ---------------------------------------------------------------------------
# Scenario definitions
# ---------------------------------------------------------------------------


def run_eval() -> list[EvalResult]:
    results: list[EvalResult] = []

    wqp = _wardrobe_quiet_power()
    results.append(_run_scenario("Quiet Power — 5°C, no history",
                                 "quiet_power", wqp, _empty_history(), 5.0))
    results.append(_run_scenario("Quiet Power — 22°C, no history",
                                 "quiet_power", wqp, _empty_history(), 22.0))

    wff = _wardrobe_free_form()
    results.append(_run_scenario("Free Form — 16°C, no history",
                                 "free_form", wff, _empty_history(), 16.0))
    results.append(_run_scenario("Free Form — 28°C, no history",
                                 "free_form", wff, _empty_history(), 28.0))

    wue = _wardrobe_urban_ease()
    results.append(_run_scenario("Urban Ease — 8°C, no history",
                                 "urban_ease", wue, _empty_history(), 8.0))
    results.append(_run_scenario("Urban Ease — 20°C, no history",
                                 "urban_ease", wue, _empty_history(), 20.0))

    waff = _wardrobe_affinity_test()
    haff = _history_with_affinity(waff)
    results.append(_run_scenario("Modern Classic — strong item affinity, 14°C",
                                 "modern_classic", waff, haff, 14.0))
    results.append(_run_scenario("Modern Classic — same wardrobe, NO history, 14°C",
                                 "modern_classic", waff, _empty_history(), 14.0))

    wue2 = _wardrobe_urban_ease()
    results.append(_run_scenario("Quiet Power lens on Urban Ease wardrobe — 12°C",
                                 "quiet_power", wue2, _empty_history(), 12.0))
    results.append(_run_scenario("Free Form lens on Urban Ease wardrobe — 12°C",
                                 "free_form", wue2, _empty_history(), 12.0))

    return results


# ---------------------------------------------------------------------------
# Per-scenario check runner
# ---------------------------------------------------------------------------

PER_SCENARIO_CHECKS = [
    _check_produces_outfits,
    _check_scores_in_range,
    _check_descending_scores,
    _check_outerwear_cold,
    _check_no_outerwear_warm,
    _check_diversity,
    _check_explanations_nonempty,
    _check_explanations_varied,
    _check_min_items,
]

PER_SCENARIO_WARNINGS = [
    _warn_all_same_score,
    _warn_very_low_scores,
    _warn_memory_no_effect,
    _warn_no_formality_variety,
]


# ---------------------------------------------------------------------------
# Output formatting
# ---------------------------------------------------------------------------

_GREEN = "\033[92m"
_RED = "\033[91m"
_YELLOW = "\033[93m"
_DIM = "\033[2m"
_RESET = "\033[0m"


def _format_outfit_brief(outfit: ScoredOutfit, mem_delta: float) -> str:
    items = " · ".join(
        f"{(i.name or '?')}" for i in outfit.items
    )
    return (f"  score={outfit.score:.3f} mem={mem_delta:+.4f}  {items}\n"
            f"    → {outfit.explanation}")


def _format_check(c: CheckResult, is_warning: bool = False) -> str:
    if c.passed:
        return f"    {_GREEN}PASS{_RESET}  {c.name}: {c.detail}"
    if is_warning:
        return f"    {_YELLOW}WARN{_RESET}  {c.name}: {c.detail}"
    return f"    {_RED}FAIL{_RESET}  {c.name}: {c.detail}"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    import sys
    import os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

    results = run_eval()

    all_checks: list[CheckResult] = []
    all_warnings: list[CheckResult] = []

    for r in results:
        print(f"\n{'─' * 72}")
        print(f"  {r.scenario}  [{r.persona}]  {r.temp}°C  →  {len(r.outfits)} outfits")
        if r.memory.signal_count > 0:
            print(f"  {_DIM}memory: {r.memory.signal_count} signals{_RESET}")

        for i, o in enumerate(r.outfits):
            md = r.memory_deltas[i] if i < len(r.memory_deltas) else 0.0
            print(f"\n{_format_outfit_brief(o, md)}")

        print()

        for check_fn in PER_SCENARIO_CHECKS:
            c = check_fn(r)
            all_checks.append(c)
            print(_format_check(c))

        for warn_fn in PER_SCENARIO_WARNINGS:
            w = warn_fn(r)
            if w is not None:
                all_warnings.append(w)
                print(_format_check(w, is_warning=True))

    # Cross-scenario checks
    print(f"\n{'─' * 72}")
    print("  CROSS-SCENARIO CHECKS")
    print(f"{'─' * 72}")

    for c in _cross_persona_differentiation(results):
        all_checks.append(c)
        print(_format_check(c))

    for c in _cross_memory_influence(results):
        all_checks.append(c)
        print(_format_check(c))

    for c in _cross_outerwear_consistency(results):
        all_checks.append(c)
        print(_format_check(c))

    # Summary
    passed = sum(1 for c in all_checks if c.passed)
    failed = sum(1 for c in all_checks if not c.passed)
    warned = len(all_warnings)
    total_outfits = sum(len(r.outfits) for r in results)

    print(f"\n{'=' * 72}")
    print(f"  {len(results)} scenarios  |  {total_outfits} outfits  |  "
          f"{passed + failed} checks: {_GREEN}{passed} passed{_RESET}", end="")
    if failed:
        print(f"  {_RED}{failed} FAILED{_RESET}", end="")
    if warned:
        print(f"  {_YELLOW}{warned} warnings{_RESET}", end="")
    print()
    print(f"{'=' * 72}")

    if failed:
        print(f"\n  {_RED}FAILED CHECKS:{_RESET}")
        for c in all_checks:
            if not c.passed:
                print(f"    {_RED}✗{_RESET} {c.name}: {c.detail}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
