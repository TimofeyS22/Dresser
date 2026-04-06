#!/usr/bin/env python3
from __future__ import annotations

import argparse
import asyncio
import csv
import json
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from sqlalchemy import select

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.models.ai_eval import AiEvalRating
from shared.models.ai_ranking import AiRankingEvent
from shared.models.database import async_session_factory
from shared.models.outfit import Outfit
from shared.models.product import MarketplaceProduct


EVENT_WEIGHT = {"open": 1.0, "click": 2.0, "save": 3.0}


@dataclass
class RankingSample:
    entity_type: str
    entity_id: str
    marketplace: str | None
    brand: str | None
    category: str | None
    gender: str | None
    season: str | None
    source: str | None
    color_primary: str | None
    material_primary: str | None
    fit_primary: str | None
    pattern_primary: str | None
    sleeve: str | None
    length: str | None
    opens: int
    clicks: int
    saves: int
    events_total: int
    weighted_score: float
    unique_users: int
    window_days: int


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Export ranking/eval datasets for model training."
    )
    parser.add_argument("--days", type=int, default=30, help="Lookback window in days (default: 30).")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("artifacts/training"),
        help="Directory for generated dataset files.",
    )
    parser.add_argument(
        "--marketplace",
        type=str,
        default="wildberries",
        help="Marketplace filter for product samples (default: wildberries). Use 'all' to disable filter.",
    )
    return parser.parse_args()


def _pick_first(value: Any) -> str | None:
    if isinstance(value, list):
        if not value:
            return None
        item = value[0]
        return str(item) if item is not None else None
    if value is None:
        return None
    if isinstance(value, str):
        cleaned = value.strip()
        return cleaned or None
    return str(value)


async def _load_metadata() -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    async with async_session_factory() as db:
        products = (
            await db.execute(
                select(
                    MarketplaceProduct.id,
                    MarketplaceProduct.marketplace,
                    MarketplaceProduct.brand,
                    MarketplaceProduct.category,
                    MarketplaceProduct.gender,
                    MarketplaceProduct.season,
                    MarketplaceProduct.attributes,
                )
            )
        ).all()
        outfits = (
            await db.execute(
                select(
                    Outfit.id,
                    Outfit.style,
                    Outfit.gender,
                    Outfit.season,
                )
            )
        ).all()

    product_meta = {
        str(row.id): {
            "marketplace": row.marketplace,
            "brand": row.brand,
            "category": row.category,
            "gender": row.gender,
            "season": row.season,
            "attributes": row.attributes if isinstance(row.attributes, dict) else {},
        }
        for row in products
    }
    outfit_meta = {
        str(row.id): {
            "style": row.style,
            "gender": row.gender,
            "season": row.season,
        }
        for row in outfits
    }
    return product_meta, outfit_meta


async def _build_ranking_samples(
    days: int,
    marketplace: str | None = "wildberries",
) -> tuple[list[dict[str, Any]], list[RankingSample]]:
    since = datetime.now(timezone.utc) - timedelta(days=max(1, days))
    async with async_session_factory() as db:
        rows = (
            await db.execute(
                select(
                    AiRankingEvent.entity_type,
                    AiRankingEvent.entity_id,
                    AiRankingEvent.event_type,
                    AiRankingEvent.source,
                    AiRankingEvent.user_id,
                    AiRankingEvent.created_at,
                ).where(AiRankingEvent.created_at >= since)
            )
        ).all()

    raw_rows: list[dict[str, Any]] = []
    grouped: dict[tuple[str, str, str | None], dict[str, Any]] = {}
    for row in rows:
        entity_id = str(row.entity_id)
        event_type = (row.event_type or "").strip().lower()
        source = row.source
        user_id = str(row.user_id) if row.user_id else None
        created_at = row.created_at.isoformat() if row.created_at else None
        raw_rows.append(
            {
                "entity_type": row.entity_type,
                "entity_id": entity_id,
                "event_type": event_type,
                "source": source,
                "user_id": user_id,
                "created_at": created_at,
            }
        )
        key = (row.entity_type, entity_id, source)
        if key not in grouped:
            grouped[key] = {
                "opens": 0,
                "clicks": 0,
                "saves": 0,
                "events_total": 0,
                "weighted_score": 0.0,
                "users": set(),
            }
        bucket = grouped[key]
        if event_type == "open":
            bucket["opens"] += 1
        elif event_type == "click":
            bucket["clicks"] += 1
        elif event_type == "save":
            bucket["saves"] += 1
        bucket["events_total"] += 1
        bucket["weighted_score"] += EVENT_WEIGHT.get(event_type, 0.0)
        if user_id:
            bucket["users"].add(user_id)

    product_meta, outfit_meta = await _load_metadata()
    samples: list[RankingSample] = []
    for (entity_type, entity_id, source), bucket in grouped.items():
        if entity_type == "product":
            meta = product_meta.get(entity_id, {})
            meta_marketplace = meta.get("marketplace")
            if marketplace and marketplace != "all" and meta_marketplace != marketplace:
                continue
            attrs = meta.get("attributes") if isinstance(meta.get("attributes"), dict) else {}
            sample = RankingSample(
                entity_type=entity_type,
                entity_id=entity_id,
                marketplace=meta_marketplace,
                brand=meta.get("brand"),
                category=meta.get("category"),
                gender=meta.get("gender"),
                season=meta.get("season"),
                source=source,
                color_primary=_pick_first(attrs.get("colors")),
                material_primary=_pick_first(attrs.get("materials")),
                fit_primary=_pick_first(attrs.get("fit")),
                pattern_primary=_pick_first(attrs.get("pattern")),
                sleeve=_pick_first(attrs.get("sleeve")),
                length=_pick_first(attrs.get("length")),
                opens=int(bucket["opens"]),
                clicks=int(bucket["clicks"]),
                saves=int(bucket["saves"]),
                events_total=int(bucket["events_total"]),
                weighted_score=round(float(bucket["weighted_score"]), 4),
                unique_users=len(bucket["users"]),
                window_days=days,
            )
            samples.append(sample)
            continue

        if marketplace and marketplace != "all":
            continue
        meta = outfit_meta.get(entity_id, {})
        sample = RankingSample(
            entity_type=entity_type,
            entity_id=entity_id,
            marketplace=None,
            brand=None,
            category=meta.get("style"),
            gender=meta.get("gender"),
            season=meta.get("season"),
            source=source,
            color_primary=None,
            material_primary=None,
            fit_primary=None,
            pattern_primary=None,
            sleeve=None,
            length=None,
            opens=int(bucket["opens"]),
            clicks=int(bucket["clicks"]),
            saves=int(bucket["saves"]),
            events_total=int(bucket["events_total"]),
            weighted_score=round(float(bucket["weighted_score"]), 4),
            unique_users=len(bucket["users"]),
            window_days=days,
        )
        samples.append(sample)

    return raw_rows, samples


async def _load_eval_rows(days: int) -> list[dict[str, Any]]:
    since = datetime.now(timezone.utc) - timedelta(days=max(1, days))
    async with async_session_factory() as db:
        rows = (
            await db.execute(
                select(
                    AiEvalRating.id,
                    AiEvalRating.task,
                    AiEvalRating.prompt_version,
                    AiEvalRating.model_name,
                    AiEvalRating.rating_overall,
                    AiEvalRating.rating_style_match,
                    AiEvalRating.rating_weather_fit,
                    AiEvalRating.rating_practicality,
                    AiEvalRating.latency_ms,
                    AiEvalRating.rater_id,
                    AiEvalRating.created_at,
                ).where(AiEvalRating.created_at >= since)
            )
        ).all()
    return [
        {
            "id": str(row.id),
            "task": row.task,
            "prompt_version": row.prompt_version,
            "model_name": row.model_name,
            "rating_overall": row.rating_overall,
            "rating_style_match": row.rating_style_match,
            "rating_weather_fit": row.rating_weather_fit,
            "rating_practicality": row.rating_practicality,
            "latency_ms": row.latency_ms,
            "rater_id": row.rater_id,
            "created_at": row.created_at.isoformat() if row.created_at else None,
        }
        for row in rows
    ]


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


async def _main() -> None:
    args = _parse_args()
    days = max(1, args.days)
    marketplace = (args.marketplace or "wildberries").strip().lower()
    out_dir: Path = args.output_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    raw_events, ranking_samples = await _build_ranking_samples(days=days, marketplace=marketplace)
    eval_rows = await _load_eval_rows(days=days)

    ranking_rows = [asdict(item) for item in ranking_samples]
    raw_path = out_dir / "ranking_events_raw.jsonl"
    ranking_jsonl_path = out_dir / "ranking_training_dataset.jsonl"
    ranking_csv_path = out_dir / "ranking_training_dataset.csv"
    eval_jsonl_path = out_dir / "eval_ratings_dataset.jsonl"
    eval_csv_path = out_dir / "eval_ratings_dataset.csv"
    manifest_path = out_dir / "dataset_manifest.json"

    _write_jsonl(raw_path, raw_events)
    _write_jsonl(ranking_jsonl_path, ranking_rows)
    _write_csv(ranking_csv_path, ranking_rows)
    _write_jsonl(eval_jsonl_path, eval_rows)
    _write_csv(eval_csv_path, eval_rows)

    manifest = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "window_days": days,
        "marketplace_filter": marketplace,
        "files": {
            "ranking_events_raw_jsonl": str(raw_path),
            "ranking_training_jsonl": str(ranking_jsonl_path),
            "ranking_training_csv": str(ranking_csv_path),
            "eval_ratings_jsonl": str(eval_jsonl_path),
            "eval_ratings_csv": str(eval_csv_path),
        },
        "counts": {
            "ranking_events_raw": len(raw_events),
            "ranking_training_rows": len(ranking_rows),
            "eval_rows": len(eval_rows),
        },
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    asyncio.run(_main())
