"""
Re-create Qdrant collections with new embedding dimensions for FashionSigLIP (768-dim).
Run this after switching from Fashion-CLIP (512-dim) to Marqo-FashionSigLIP.

Usage: python -m scripts.migrate_embeddings
"""
import asyncio
import logging

from qdrant_client import AsyncQdrantClient
from qdrant_client.http.models import Distance, VectorParams

from shared.config.settings import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

NEW_DIM = 768

async def migrate():
    client = AsyncQdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)

    for collection_name in [settings.QDRANT_PRODUCT_COLLECTION, settings.QDRANT_OUTFIT_COLLECTION]:
        exists = await client.collection_exists(collection_name)
        if exists:
            logger.info("Deleting old collection: %s", collection_name)
            await client.delete_collection(collection_name)

        logger.info("Creating collection %s with dim=%d", collection_name, NEW_DIM)
        await client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=NEW_DIM, distance=Distance.COSINE),
        )
        logger.info("Collection %s created successfully", collection_name)

    # Also create fashion_knowledge collection for RAG
    knowledge_collection = "fashion_knowledge"
    if await client.collection_exists(knowledge_collection):
        await client.delete_collection(knowledge_collection)
    await client.create_collection(
        collection_name=knowledge_collection,
        vectors_config=VectorParams(size=NEW_DIM, distance=Distance.COSINE),
    )
    logger.info("Collection %s created for RAG", knowledge_collection)

    await client.close()
    logger.info("Migration complete. Re-run scrapers to populate embeddings.")

if __name__ == "__main__":
    asyncio.run(migrate())
