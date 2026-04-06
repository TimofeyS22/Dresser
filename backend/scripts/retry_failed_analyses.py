"""
Retry failed Pinterest outfit analyses + analyze non-Pinterest outfits via text mode.

Two modes:
1. --retry-pinterest: Re-analyze outfits that have source='pinterest' (or Pinterest
   image URLs) but is_analyzed=false. Uses vision when available, text fallback.
2. --text-only: Analyze non-Pinterest outfits that lack vision-compatible images
   using text-only mode (forced).

Usage (inside Docker):
    python /app/scripts/retry_failed_analyses.py --retry-pinterest --limit 200
    python /app/scripts/retry_failed_analyses.py --text-only --limit 200
    python /app/scripts/retry_failed_analyses.py --retry-pinterest --text-only --limit 400
"""
import asyncio
import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import func, or_, select, text
from shared.config.ai_client import get_llm_client
from shared.models.database import async_session_factory
from shared.models.outfit import Outfit, OutfitItem
from services.outfit_service.outfit_analyzer import analyze_and_enrich_outfit

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("retry_analyses")


async def ensure_columns():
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
        ]:
            try:
                await session.execute(text(col_def))
            except Exception:
                pass
        await session.commit()


async def log_stats():
    async with async_session_factory() as session:
        total = await session.scalar(select(func.count()).select_from(Outfit))
        analyzed = await session.scalar(
            select(func.count()).select_from(Outfit).where(Outfit.is_analyzed.is_(True))
        )
        pinterest = await session.scalar(
            select(func.count()).select_from(Outfit).where(
                or_(
                    Outfit.source == "pinterest",
                    Outfit.image_url.ilike("%pinimg.com%"),
                    Outfit.image_url.ilike("%pinterest%"),
                )
            )
        )
        pinterest_unanalyzed = await session.scalar(
            select(func.count()).select_from(Outfit).where(
                or_(
                    Outfit.source == "pinterest",
                    Outfit.image_url.ilike("%pinimg.com%"),
                    Outfit.image_url.ilike("%pinterest%"),
                ),
                Outfit.is_analyzed.is_(False) | Outfit.is_analyzed.is_(None),
            )
        )
        non_pinterest_unanalyzed = await session.scalar(
            select(func.count()).select_from(Outfit).where(
                ~Outfit.image_url.ilike("%pinimg.com%"),
                ~Outfit.image_url.ilike("%pinterest%"),
                Outfit.is_analyzed.is_(False) | Outfit.is_analyzed.is_(None),
            )
        )
        items = await session.scalar(select(func.count()).select_from(OutfitItem))
        logger.info(
            "DB: total=%d analyzed=%d pinterest=%d pinterest_unanalyzed=%d "
            "non_pinterest_unanalyzed=%d items=%d",
            total or 0, analyzed or 0, pinterest or 0, pinterest_unanalyzed or 0,
            non_pinterest_unanalyzed or 0, items or 0,
        )


def _is_pinterest_outfit(outfit: Outfit) -> bool:
    url = (outfit.image_url or "").lower()
    src = (outfit.source or "").lower()
    return src == "pinterest" or "pinimg.com" in url or "pinterest.com" in url


async def run_retry_pinterest(limit: int, delay: float, max_retries: int):
    """Re-analyze Pinterest outfits that previously failed analysis."""
    logger.info("=== RETRYING FAILED PINTEREST ANALYSES (limit=%d) ===", limit)

    llm_client = get_llm_client()
    processed = 0
    succeeded = 0
    failed = 0

    while processed < limit:
        batch_size = min(10, limit - processed)
        async with async_session_factory() as session:
            query = (
                select(Outfit)
                .where(
                    or_(
                        Outfit.source == "pinterest",
                        Outfit.image_url.ilike("%pinimg.com%"),
                        Outfit.image_url.ilike("%pinterest%"),
                    ),
                    Outfit.is_analyzed.is_(False) | Outfit.is_analyzed.is_(None),
                )
                .order_by(Outfit.created_at.desc())
                .limit(batch_size)
            )
            rows = (await session.execute(query)).scalars().all()
            if not rows:
                logger.info("No more unanalyzed Pinterest outfits")
                break

            for outfit in rows:
                processed += 1
                logger.info(
                    "[%d/%d] Retrying Pinterest outfit %s (style=%s)",
                    processed, limit, outfit.id, outfit.style,
                )

                attempt_ok = False
                for attempt in range(1, max_retries + 1):
                    try:
                        result = await analyze_and_enrich_outfit(
                            session, outfit, llm_client=llm_client
                        )
                        if result.get("status") == "ok":
                            succeeded += 1
                            logger.info(
                                "  -> OK [%s] attempt=%d: items=%d occasion=%s",
                                result.get("analysis_mode"),
                                attempt,
                                result.get("items_count", 0),
                                result.get("occasion"),
                            )
                            attempt_ok = True
                            break
                        else:
                            logger.warning(
                                "  -> attempt %d/%d failed: %s",
                                attempt, max_retries, result.get("status"),
                            )
                    except Exception:
                        logger.exception(
                            "  -> attempt %d/%d error for %s",
                            attempt, max_retries, outfit.id,
                        )
                        await session.rollback()

                    if attempt < max_retries:
                        wait = min(attempt * 2.0, 10.0)
                        logger.info("  -> waiting %.1fs before retry...", wait)
                        await asyncio.sleep(wait)

                if not attempt_ok:
                    failed += 1

                if delay > 0:
                    await asyncio.sleep(delay)

    logger.info(
        "Pinterest retry: processed=%d succeeded=%d failed=%d",
        processed, succeeded, failed,
    )
    return processed, succeeded, failed


async def run_text_only(limit: int, delay: float):
    """Analyze non-Pinterest outfits using text-only mode."""
    logger.info("=== ANALYZING NON-PINTEREST OUTFITS (TEXT MODE, limit=%d) ===", limit)

    llm_client = get_llm_client()
    processed = 0
    succeeded = 0
    failed = 0

    while processed < limit:
        batch_size = min(10, limit - processed)
        async with async_session_factory() as session:
            query = (
                select(Outfit)
                .where(
                    ~Outfit.image_url.ilike("%pinimg.com%"),
                    ~Outfit.image_url.ilike("%pinterest%"),
                    Outfit.is_analyzed.is_(False) | Outfit.is_analyzed.is_(None),
                )
                .order_by(Outfit.created_at.desc())
                .limit(batch_size)
            )
            rows = (await session.execute(query)).scalars().all()
            if not rows:
                logger.info("No more unanalyzed non-Pinterest outfits")
                break

            for outfit in rows:
                processed += 1
                logger.info(
                    "[%d/%d] Text-mode analyze %s (style=%s, source=%s)",
                    processed, limit, outfit.id, outfit.style,
                    outfit.source or "unknown",
                )

                try:
                    result = await analyze_and_enrich_outfit(
                        session, outfit, llm_client=llm_client, force_text=True,
                    )
                    if result.get("status") == "ok":
                        succeeded += 1
                        logger.info(
                            "  -> OK [text]: items=%d occasion=%s body=%s",
                            result.get("items_count", 0),
                            result.get("occasion"),
                            result.get("body_type_tags"),
                        )
                    else:
                        failed += 1
                        logger.warning("  -> FAILED: %s", result.get("status"))
                except Exception:
                    failed += 1
                    logger.exception("  -> ERROR analyzing %s", outfit.id)
                    await session.rollback()

                if delay > 0:
                    await asyncio.sleep(delay)

    logger.info(
        "Text-only: processed=%d succeeded=%d failed=%d",
        processed, succeeded, failed,
    )
    return processed, succeeded, failed


async def main(args):
    await ensure_columns()
    logger.info("=== STARTING RETRY / TEXT-ONLY ANALYSIS ===")
    await log_stats()

    total_processed = 0
    total_succeeded = 0
    total_failed = 0

    if args.retry_pinterest:
        p, s, f = await run_retry_pinterest(args.limit, args.delay, args.max_retries)
        total_processed += p
        total_succeeded += s
        total_failed += f

    if args.text_only:
        p, s, f = await run_text_only(args.limit, args.delay)
        total_processed += p
        total_succeeded += s
        total_failed += f

    if not args.retry_pinterest and not args.text_only:
        logger.warning("No mode selected. Use --retry-pinterest and/or --text-only")
        return

    logger.info("")
    logger.info("=== GRAND TOTAL ===")
    logger.info(
        "Processed: %d | Succeeded: %d | Failed: %d",
        total_processed, total_succeeded, total_failed,
    )
    await log_stats()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Retry failed Pinterest analyses + text-mode for non-Pinterest outfits"
    )
    parser.add_argument("--retry-pinterest", action="store_true",
                        help="Retry failed Pinterest outfit analyses (with retries + backoff)")
    parser.add_argument("--text-only", action="store_true",
                        help="Analyze non-Pinterest outfits via text-only LLM mode")
    parser.add_argument("--limit", type=int, default=200,
                        help="Max outfits to process per mode")
    parser.add_argument("--delay", type=float, default=1.0,
                        help="Delay between LLM calls (seconds)")
    parser.add_argument("--max-retries", type=int, default=3,
                        help="Max retries per Pinterest outfit")
    args = parser.parse_args()
    asyncio.run(main(args))
