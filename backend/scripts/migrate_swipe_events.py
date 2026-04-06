"""
One-time migration: create AiRankingEvent entries for existing SwipeReaction records.

Fixes the bug where swipes were stored with incorrect event_type values
(like→click, super_like→save, dislike→not stored at all).

Usage (inside Docker):
    docker compose exec app python3 scripts/migrate_swipe_events.py
"""
import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import func, select

from shared.models.ai_ranking import AiRankingEvent
from shared.models.database import async_session_factory
from shared.models.swipe import SwipeReaction

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("migrate_swipe_events")

BATCH_SIZE = 500


async def main():
    async with async_session_factory() as session:
        total_swipes = await session.scalar(
            select(func.count()).select_from(SwipeReaction)
        )
        logger.info("Total SwipeReaction records: %d", total_swipes or 0)

        existing_swipe_events = await session.scalar(
            select(func.count())
            .select_from(AiRankingEvent)
            .where(AiRankingEvent.event_type.in_([
                "swipe_like", "swipe_dislike", "swipe_super_like",
            ]))
        )
        logger.info("Existing swipe AiRankingEvents: %d", existing_swipe_events or 0)

        offset = 0
        created = 0
        skipped = 0

        while True:
            result = await session.execute(
                select(SwipeReaction)
                .order_by(SwipeReaction.created_at)
                .offset(offset)
                .limit(BATCH_SIZE)
            )
            batch = result.scalars().all()
            if not batch:
                break

            for swipe in batch:
                event_type = f"swipe_{swipe.reaction}"

                exists = await session.scalar(
                    select(func.count())
                    .select_from(AiRankingEvent)
                    .where(
                        AiRankingEvent.user_id == swipe.user_id,
                        AiRankingEvent.entity_id == swipe.outfit_id,
                        AiRankingEvent.event_type == event_type,
                    )
                )
                if exists:
                    skipped += 1
                    continue

                session.add(AiRankingEvent(
                    user_id=swipe.user_id,
                    entity_type="outfit",
                    entity_id=swipe.outfit_id,
                    event_type=event_type,
                    source="swipe_migration",
                    created_at=swipe.created_at,
                ))
                created += 1

            await session.commit()
            offset += BATCH_SIZE
            logger.info(
                "Progress: %d/%d processed, %d created, %d skipped",
                min(offset, total_swipes or 0), total_swipes or 0, created, skipped,
            )

    logger.info("Migration complete: %d events created, %d skipped", created, skipped)


if __name__ == "__main__":
    asyncio.run(main())
