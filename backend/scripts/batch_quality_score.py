"""
Batch quality score assignment for unscored outfits.

Uses color harmony + metadata completeness to assign quality_score
and quality_grade without requiring AI analysis or OutfitItems.

Usage (inside Docker):
    python /app/scripts/batch_quality_score.py [--limit 5000]
"""
import asyncio
import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import func, select, update
from shared.models.database import async_session_factory
from shared.models.outfit import Outfit
from services.outfit_service.outfit_quality import score_color_harmony

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("batch_quality")


def compute_metadata_quality(outfit) -> dict:
    """Score outfit quality from available metadata (no AI/items needed)."""
    colors = outfit.colors or []
    color_score, color_reasons = score_color_harmony(colors)

    completeness = 0.0
    if outfit.style:
        completeness += 0.25
    if outfit.season:
        completeness += 0.15
    if outfit.gender and outfit.gender != "unisex":
        completeness += 0.15
    if colors and len(colors) >= 2:
        completeness += 0.25
    elif colors:
        completeness += 0.10
    if outfit.image_url and "pinimg.com" in (outfit.image_url or ""):
        completeness += 0.20

    image_bonus = 0.0
    img = outfit.image_url or ""
    if "originals" in img or "736x" in img:
        image_bonus = 0.1
    elif "564x" in img:
        image_bonus = 0.05

    total = (
        0.40 * color_score
        + 0.35 * completeness
        + 0.15 * 0.6  # default material/silhouette placeholder
        + 0.10 * image_bonus / 0.1 if image_bonus else 0.10 * 0.5
    )
    total = max(0.15, min(1.0, total))

    grade = (
        "S" if total >= 0.85
        else "A" if total >= 0.70
        else "B" if total >= 0.55
        else "C" if total >= 0.40
        else "D"
    )

    return {
        "total_score": round(total, 3),
        "grade": grade,
        "breakdown": {
            "color_harmony": round(color_score, 3),
            "metadata_completeness": round(completeness, 3),
            "image_quality_hint": round(image_bonus, 3),
        },
    }


async def main(limit: int):
    scored = 0
    grade_dist: dict[str, int] = {}

    async with async_session_factory() as db:
        total_unscored = await db.scalar(
            select(func.count()).select_from(Outfit).where(Outfit.quality_score.is_(None))
        )
        logger.info("Unscored outfits: %d (will process up to %d)", total_unscored, limit)

        batch_size = 200
        offset = 0

        while offset < limit:
            rows = (await db.execute(
                select(Outfit)
                .where(Outfit.quality_score.is_(None))
                .order_by(Outfit.created_at.desc())
                .limit(batch_size)
                .offset(0)
            )).scalars().all()

            if not rows:
                break

            for outfit in rows:
                result = compute_metadata_quality(outfit)
                outfit.quality_score = result["total_score"]
                outfit.quality_grade = result["grade"]
                outfit.quality_breakdown = result["breakdown"]
                scored += 1
                grade_dist[result["grade"]] = grade_dist.get(result["grade"], 0) + 1

            await db.commit()
            offset += len(rows)
            logger.info("Scored %d outfits so far (batch=%d)", scored, len(rows))

    logger.info("")
    logger.info("=== QUALITY SCORING COMPLETE ===")
    logger.info("Scored: %d outfits", scored)
    logger.info("Grade distribution: %s", grade_dist)

    async with async_session_factory() as db:
        avg_score = await db.scalar(
            select(func.avg(Outfit.quality_score)).where(Outfit.quality_score.isnot(None))
        )
        logger.info("Average quality score: %.3f", avg_score or 0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=5000)
    args = parser.parse_args()
    asyncio.run(main(args.limit))
