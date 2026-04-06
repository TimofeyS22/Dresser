"""
Batch-analyze all unanalyzed outfits via LLM.

For each outfit without analysis (is_analyzed=false or no items),
sends it to the LLM outfit analyzer which:
1. Decomposes the outfit into individual clothing items
2. Identifies colors, materials, fit for each item
3. Determines occasion, body type suitability, weather conditions
4. Matches items to real marketplace products

Usage (inside Docker):
    python /app/scripts/analyze_outfits_batch.py [--limit 200] [--source pinterest]
"""
import asyncio
import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import func, select, text
from shared.config.ai_client import get_llm_client
from shared.models.database import async_session_factory
from shared.models.outfit import Outfit, OutfitItem
from services.outfit_service.outfit_analyzer import analyze_and_enrich_outfit

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("batch_analyze")


async def ensure_columns():
    """Add new columns if they don't exist yet."""
    async with async_session_factory() as session:
        for col_def in [
            "ALTER TABLE outfits ADD COLUMN IF NOT EXISTS is_analyzed BOOLEAN DEFAULT false",
            "ALTER TABLE outfits ADD COLUMN IF NOT EXISTS analyzed_at TIMESTAMPTZ",
            "ALTER TABLE outfits ADD COLUMN IF NOT EXISTS occasion VARCHAR(100)",
            "ALTER TABLE outfits ADD COLUMN IF NOT EXISTS body_type_tags JSON",
            "ALTER TABLE outfits ADD COLUMN IF NOT EXISTS weather_conditions JSON",
            "ALTER TABLE outfits ADD COLUMN IF NOT EXISTS materials JSON",
            "ALTER TABLE outfits ADD COLUMN IF NOT EXISTS ai_description TEXT",
            "ALTER TABLE outfits ADD COLUMN IF NOT EXISTS source VARCHAR(30)",
            "ALTER TABLE outfit_items ADD COLUMN IF NOT EXISTS color VARCHAR(50)",
            "ALTER TABLE outfit_items ADD COLUMN IF NOT EXISTS material VARCHAR(100)",
            "ALTER TABLE outfit_items ADD COLUMN IF NOT EXISTS layer_position INTEGER",
        ]:
            try:
                await session.execute(text(col_def))
            except Exception:
                pass
        await session.commit()
        logger.info("Schema columns ensured")


async def log_stats():
    async with async_session_factory() as session:
        total = await session.scalar(select(func.count()).select_from(Outfit))
        analyzed = await session.scalar(
            select(func.count()).select_from(Outfit).where(Outfit.is_analyzed.is_(True))
        )
        unanalyzed = await session.scalar(
            select(func.count()).select_from(Outfit).where(
                Outfit.is_analyzed.is_(False) | Outfit.is_analyzed.is_(None)
            )
        )
        items = await session.scalar(select(func.count()).select_from(OutfitItem))
        logger.info(
            "DB stats: total=%d analyzed=%d unanalyzed=%d items=%d",
            total or 0, analyzed or 0, unanalyzed or 0, items or 0,
        )


async def _analyze_one(session, outfit, llm_client, semaphore, max_retries: int = 2) -> str:
    """Analyze a single outfit with concurrency control and rate-limit backoff."""
    async with semaphore:
        for attempt in range(1, max_retries + 1):
            try:
                result = await analyze_and_enrich_outfit(session, outfit, llm_client=llm_client)
                if result.get("status") == "ok":
                    mode = result.get("analysis_mode", "?")
                    conf = result.get("confidence", "?")
                    grade = "?"
                    async with async_session_factory() as check_session:
                        from sqlalchemy import select as sel
                        row = (await check_session.execute(
                            sel(Outfit.quality_score, Outfit.quality_grade).where(Outfit.id == outfit.id)
                        )).first()
                        if row:
                            grade = row.quality_grade or "?"
                    logger.info(
                        "  OK [%s] conf=%.2f grade=%s: %s — %d items, occasion=%s",
                        mode, float(conf) if conf != "?" else 0, grade,
                        outfit.id, result.get("items_count", 0),
                        result.get("occasion"),
                    )
                    return "ok"
                else:
                    logger.warning("  FAILED: %s — %s", outfit.id, result.get("status"))
                    return "failed"
            except Exception as exc:
                exc_str = str(exc).lower()
                if "429" in exc_str or "rate" in exc_str or "too many" in exc_str:
                    backoff = 2 ** attempt
                    logger.warning("  Rate limited on %s, backing off %ds", outfit.id, backoff)
                    await asyncio.sleep(backoff)
                    continue
                logger.exception("  ERROR analyzing outfit %s (attempt %d)", outfit.id, attempt)
                if attempt == max_retries:
                    return "error"
                await asyncio.sleep(1)
        return "error"


async def main(limit: int, source_filter: str | None, delay: float, concurrency: int):
    await ensure_columns()
    await log_stats()

    llm_client = get_llm_client()
    processed = 0
    succeeded = 0
    failed = 0
    semaphore = asyncio.Semaphore(concurrency)

    while processed < limit:
        batch_size = min(25, limit - processed)

        async with async_session_factory() as session:
            query = (
                select(Outfit)
                .where(Outfit.is_analyzed.is_(False) | Outfit.is_analyzed.is_(None))
            )
            if source_filter:
                query = query.where(Outfit.source == source_filter)

            query = query.order_by(Outfit.created_at.desc()).limit(batch_size)
            rows = (await session.execute(query)).scalars().all()

            if not rows:
                logger.info("No more unanalyzed outfits found")
                break

            logger.info("Processing batch of %d outfits (total so far: %d)", len(rows), processed)

            tasks = [
                _analyze_one(session, outfit, llm_client, semaphore)
                for outfit in rows
            ]
            results = await asyncio.gather(*tasks, return_exceptions=True)

            for r in results:
                processed += 1
                if r == "ok":
                    succeeded += 1
                elif isinstance(r, Exception):
                    failed += 1
                    logger.error("Batch task exception: %s", r)
                else:
                    failed += 1

            if delay > 0:
                await asyncio.sleep(delay)

    logger.info("")
    logger.info("=== BATCH ANALYSIS COMPLETE ===")
    logger.info("Processed: %d | Succeeded: %d | Failed: %d | Success rate: %.1f%%",
                processed, succeeded, failed,
                (succeeded / max(processed, 1)) * 100)
    await log_stats()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=500, help="Max outfits to analyze")
    parser.add_argument("--source", type=str, default="", help="Filter by source (e.g. pinterest)")
    parser.add_argument("--delay", type=float, default=0.5, help="Delay between batches (seconds)")
    parser.add_argument("--concurrency", type=int, default=3, help="Concurrent LLM calls per batch")
    args = parser.parse_args()

    asyncio.run(main(args.limit, args.source or None, args.delay, args.concurrency))
