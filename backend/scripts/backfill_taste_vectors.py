"""
One-time backfill:
1. Embed all outfits into Qdrant (outfit_embeddings)
2. Compute UserTasteVector from existing swipe history
3. Upsert user taste vectors to Qdrant (user_taste)

Usage:
    docker compose exec app python3 scripts/backfill_taste_vectors.py
"""
import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s")

from shared.models.user import User, UserProfile  # noqa: E402, F401
from services.outfit_service.taste_engine import (  # noqa: E402
    backfill_taste_vectors,
    embed_all_outfits,
)


async def main():
    logging.info("Step 1: Embedding all outfits into Qdrant...")
    outfit_count = await embed_all_outfits()
    logging.info("Embedded %d outfits", outfit_count)

    logging.info("Step 2: Backfilling user taste vectors...")
    user_count = await backfill_taste_vectors()
    logging.info("Backfill complete: %d users processed", user_count)


if __name__ == "__main__":
    asyncio.run(main())
