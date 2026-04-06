"""
Smart Scraping Orchestrator for Dresser Production Server.

Strategy:
  Phase 1 — Pinterest outfits (content for swipe feed) + Brand products (shop-the-look)
             Run in parallel via Celery. Pinterest categories are priority-ordered:
             spring > all_season > summer > autumn > winter (current season = spring 2026).
             Female categories first (primary audience), then male, then unisex.
  Phase 2 — Product deduplication after brand scraping completes.
  Phase 3 — Embedding generation for both products and outfits.
  Phase 4 — Outfit knowledge ingestion for RAG stylist.

Usage:
    docker compose exec app python3 scripts/smart_scrape_orchestrator.py
"""

import asyncio
import logging
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("orchestrator")

SEASON_PRIORITY = {"spring": 0, "all_season": 1, "summer": 2, "autumn": 3, "winter": 4}
GENDER_PRIORITY = {"female": 0, "male": 1, "unisex": 2}

BRANDS = ["befree", "zarina", "lime", "gloria_jeans", "12storeez", "oodji", "mango", "sela"]


def _sort_categories(categories: dict) -> list[tuple[str, dict]]:
    """Sort Pinterest categories: spring first, female first, then alphabetically."""
    def sort_key(item):
        name, meta = item
        season = meta.get("season", "all_season")
        gender = meta.get("gender", "unisex")
        return (
            SEASON_PRIORITY.get(season, 5),
            GENDER_PRIORITY.get(gender, 3),
            name,
        )
    return sorted(categories.items(), key=sort_key)


async def phase_1_pinterest():
    """Launch Pinterest categories in smart priority order (spring > all_season, female first)."""
    import random
    from services.scraper_service.pinterest_scraper import CATEGORIES, PinterestScraper

    sorted_cats = _sort_categories(CATEGORIES)
    total = len(sorted_cats)
    log.info("=" * 60)
    log.info("PHASE 1A: Pinterest — %d categories (priority-sorted)", total)
    log.info("=" * 60)

    log.info("Category order (first 15):")
    for i, (name, meta) in enumerate(sorted_cats[:15], 1):
        log.info("  %2d. %s (%s, %s, %s)", i, name, meta["style"], meta["gender"], meta["season"])
    log.info("  ... and %d more", max(0, total - 15))

    scraper = PinterestScraper()
    stats = {}
    total_saved = 0
    total_scraped = 0
    total_errors = 0

    for idx, (cat_key, cat_meta) in enumerate(sorted_cats, 1):
        if scraper._consecutive_errors >= scraper._max_consecutive_errors:
            log.warning("Stopping Pinterest — too many consecutive errors (%d)", scraper._consecutive_errors)
            break

        log.info("[%d/%d] %s (style=%s, gender=%s, season=%s)",
                 idx, total, cat_key, cat_meta["style"], cat_meta["gender"], cat_meta["season"])

        scraped = 0
        saved = 0
        errors = 0

        try:
            raw_pins = await scraper.scrape_via_bing(
                cat_meta["query"], max_pins=80,
            )
            scraped = len(raw_pins)

            if scraped < 5:
                log.info("  Bing gave %d results, trying HTML fallback", scraped)
                extra = await scraper.scrape_category_html_fallback(
                    cat_meta["query"], max_pins=80,
                )
                raw_pins.extend(extra)
                scraped = len(raw_pins)

            for pin in raw_pins:
                try:
                    outfit_id = await scraper.save_outfit(pin, cat_meta)
                    if outfit_id:
                        saved += 1
                except Exception:
                    errors += 1

        except Exception as e:
            log.error("  -> ERROR: %s", e)
            errors += 1

        total_scraped += scraped
        total_saved += saved
        total_errors += errors
        stats[cat_key] = {"scraped": scraped, "saved": saved, "errors": errors}
        log.info("  -> scraped=%d, saved=%d, errors=%d | total: %d outfits",
                 scraped, saved, errors, total_saved)

        pause = random.uniform(5.0, 12.0)
        await asyncio.sleep(pause)

        if idx % 10 == 0:
            log.info("--- Progress: %d/%d done, %d outfits total ---", idx, total, total_saved)

    log.info("=" * 60)
    log.info(
        "PHASE 1A COMPLETE: scraped=%d, saved=%d outfits from %d categories (%d errors)",
        total_scraped, total_saved, len(stats), total_errors,
    )
    log.info("=" * 60)
    return {"total_saved": total_saved, "total_scraped": total_scraped, "total_errors": total_errors, "categories": len(stats)}


async def phase_1_brands():
    """Run all brand scrapers sequentially."""
    from services.scraper_service.scraper_manager import ScraperManager

    log.info("=" * 60)
    log.info("PHASE 1B: Brand Scrapers — %d brands", len(BRANDS))
    log.info("=" * 60)

    manager = ScraperManager()
    results = {}
    total_products = 0

    for idx, brand in enumerate(BRANDS, 1):
        log.info("[%d/%d] Scraping brand: %s", idx, len(BRANDS), brand)
        start = time.time()
        try:
            stats = await manager.run_marketplace_pipeline(
                marketplace=brand,
                profile="production",
                quality_threshold=0.5,
            )
            elapsed = time.time() - start
            new_count = sum(max(int(v), 0) for v in stats.values() if isinstance(v, (int, float)))
            total_products += new_count
            results[brand] = {"new": new_count, "elapsed_s": round(elapsed, 1)}
            log.info(
                "  -> %s: +%d products in %.1fs | running total: %d",
                brand, new_count, elapsed, total_products,
            )
        except Exception as e:
            elapsed = time.time() - start
            log.error("  -> %s FAILED after %.1fs: %s", brand, elapsed, e)
            results[brand] = {"error": str(e), "elapsed_s": round(elapsed, 1)}

    log.info("=" * 60)
    log.info("PHASE 1B COMPLETE: %d new products from %d brands", total_products, len(BRANDS))
    log.info("=" * 60)
    return {"total_products": total_products, "brands": results}


async def phase_2_dedup():
    """Deduplicate products after all scrapers finish."""
    from services.scraper_service.scraper_manager import ScraperManager

    log.info("=" * 60)
    log.info("PHASE 2: Product Deduplication")
    log.info("=" * 60)

    manager = ScraperManager()
    start = time.time()
    result = await manager.deduplicate_products()
    elapsed = time.time() - start
    log.info("Deduplication complete in %.1fs: %s", elapsed, result)
    return result


async def phase_3_embeddings():
    """Generate embeddings for all products and outfits."""
    from qdrant_client import AsyncQdrantClient
    from qdrant_client.http.models import PointStruct
    from sqlalchemy import select, func

    from shared.config.settings import settings
    from shared.models.database import async_session_factory
    from shared.models.outfit import Outfit
    from shared.models.product import MarketplaceProduct

    import httpx

    log.info("=" * 60)
    log.info("PHASE 3: Embedding Generation")
    log.info("=" * 60)

    qdrant = AsyncQdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)
    gateway_url = settings.EMBEDDING_GATEWAY_URL

    # --- 3A: Product embeddings ---
    log.info("--- 3A: Product Embeddings ---")
    async with async_session_factory() as db:
        products = (await db.execute(
            select(MarketplaceProduct.id, MarketplaceProduct.image_url, MarketplaceProduct.name,
                   MarketplaceProduct.brand, MarketplaceProduct.price, MarketplaceProduct.marketplace)
            .where(MarketplaceProduct.image_url.isnot(None))
            .where(MarketplaceProduct.image_url != "")
            .where(MarketplaceProduct.in_stock.is_(True))
        )).all()

    existing_product_ids: set[str] = set()
    try:
        scroll_result = await qdrant.scroll(
            collection_name="product_embeddings", limit=10000,
            with_payload=False, with_vectors=False,
        )
        existing_product_ids = {str(p.id) for p in scroll_result[0]}
    except Exception:
        pass

    products_to_embed = [(p.id, p.image_url, p.name, p.brand, p.price, p.marketplace)
                         for p in products if str(p.id) not in existing_product_ids]
    log.info("Products: %d total, %d already embedded, %d to embed",
             len(products), len(existing_product_ids), len(products_to_embed))

    product_ok = 0
    product_fail = 0
    for idx, (pid, img_url, name, brand, price, mp) in enumerate(products_to_embed, 1):
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                resp = await client.post(f"{gateway_url}/embed/url", json={"url": img_url})
                resp.raise_for_status()
                embedding = resp.json().get("embedding")
            if embedding:
                point = PointStruct(
                    id=str(pid), vector=embedding,
                    payload={"product_id": str(pid), "marketplace": mp,
                             "name": name or "", "brand": brand or "", "price": price},
                )
                await qdrant.upsert(collection_name="product_embeddings", points=[point])
                product_ok += 1
        except Exception as e:
            product_fail += 1
            if product_fail <= 5:
                log.warning("Product embedding failed %s: %s", pid, e)

        if idx % 50 == 0:
            log.info("  Products: %d/%d embedded (%d failed)", product_ok, len(products_to_embed), product_fail)

    log.info("Product embeddings: %d OK, %d failed", product_ok, product_fail)

    # --- 3B: Outfit embeddings ---
    log.info("--- 3B: Outfit Embeddings ---")
    async with async_session_factory() as db:
        outfits = (await db.execute(
            select(Outfit.id, Outfit.image_url)
            .where(Outfit.image_url.isnot(None))
            .where(Outfit.image_url != "")
        )).all()

    existing_outfit_ids: set[str] = set()
    try:
        scroll_result = await qdrant.scroll(
            collection_name="outfit_embeddings", limit=20000,
            with_payload=False, with_vectors=False,
        )
        existing_outfit_ids = {str(p.id) for p in scroll_result[0]}
    except Exception:
        pass

    outfits_to_embed = [(o.id, o.image_url) for o in outfits if str(o.id) not in existing_outfit_ids]
    log.info("Outfits: %d total, %d already embedded, %d to embed",
             len(outfits), len(existing_outfit_ids), len(outfits_to_embed))

    outfit_ok = 0
    outfit_fail = 0
    for idx, (oid, img_url) in enumerate(outfits_to_embed, 1):
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                resp = await client.post(f"{gateway_url}/embed/url", json={"url": img_url})
                resp.raise_for_status()
                embedding = resp.json().get("embedding")
            if embedding:
                point = PointStruct(
                    id=str(oid), vector=embedding,
                    payload={"outfit_id": str(oid)},
                )
                await qdrant.upsert(collection_name="outfit_embeddings", points=[point])
                outfit_ok += 1
        except Exception as e:
            outfit_fail += 1
            if outfit_fail <= 5:
                log.warning("Outfit embedding failed %s: %s", oid, e)

        if idx % 100 == 0:
            log.info("  Outfits: %d/%d embedded (%d failed)", outfit_ok, len(outfits_to_embed), outfit_fail)

    log.info("Outfit embeddings: %d OK, %d failed", outfit_ok, outfit_fail)

    await qdrant.close()
    return {
        "products": {"ok": product_ok, "failed": product_fail},
        "outfits": {"ok": outfit_ok, "failed": outfit_fail},
    }


async def phase_4_knowledge():
    """Ingest outfit knowledge for RAG stylist."""
    log.info("=" * 60)
    log.info("PHASE 4: Outfit Knowledge Ingestion")
    log.info("=" * 60)

    from services.scraper_service.tasks import _run_outfit_knowledge_ingest
    result = await _run_outfit_knowledge_ingest(
        curated_file="",
        include_pinterest=True,
        include_curated=False,
    )
    log.info("Knowledge ingestion complete: %s", result)
    return result


async def final_report():
    """Print final database/Qdrant state."""
    from sqlalchemy import select, func
    from shared.models.database import async_session_factory
    from shared.models.product import MarketplaceProduct
    from shared.models.outfit import Outfit
    from shared.config.settings import settings
    from qdrant_client import AsyncQdrantClient

    async with async_session_factory() as db:
        product_count = (await db.execute(
            select(func.count()).select_from(MarketplaceProduct)
        )).scalar() or 0
        product_in_stock = (await db.execute(
            select(func.count()).select_from(MarketplaceProduct)
            .where(MarketplaceProduct.in_stock.is_(True))
        )).scalar() or 0
        outfit_count = (await db.execute(
            select(func.count()).select_from(Outfit)
        )).scalar() or 0
        by_marketplace = (await db.execute(
            select(MarketplaceProduct.marketplace, func.count())
            .group_by(MarketplaceProduct.marketplace)
        )).all()

    qdrant = AsyncQdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)
    qdrant_stats = {}
    for col in (await qdrant.get_collections()).collections:
        info = await qdrant.get_collection(col.name)
        qdrant_stats[col.name] = info.points_count
    await qdrant.close()

    log.info("=" * 60)
    log.info("FINAL REPORT")
    log.info("=" * 60)
    log.info("Products: %d total (%d in stock)", product_count, product_in_stock)
    for mp, cnt in sorted(by_marketplace, key=lambda x: -x[1]):
        log.info("  %s: %d", mp, cnt)
    log.info("Outfits: %d", outfit_count)
    log.info("Qdrant collections:")
    for name, count in sorted(qdrant_stats.items()):
        log.info("  %s: %d points", name, count)
    log.info("=" * 60)


async def main():
    t0 = time.time()

    log.info("=" * 60)
    log.info("DRESSER SMART SCRAPING ORCHESTRATOR")
    log.info("=" * 60)
    log.info("Strategy: seasonal priority (spring > all_season > summer)")
    log.info("          gender priority (female > male > unisex)")
    log.info("          8 brand scrapers + 73 Pinterest categories")
    log.info("=" * 60)

    # Phase 1: Pinterest + Brands (run concurrently)
    log.info("\n>>> Starting Phase 1: Pinterest + Brands (concurrent)")
    pinterest_task = asyncio.create_task(phase_1_pinterest())
    brands_task = asyncio.create_task(phase_1_brands())

    pinterest_result = await pinterest_task
    brands_result = await brands_task

    t1 = time.time()
    log.info("Phase 1 done in %.0f seconds", t1 - t0)

    # Phase 2: Deduplication
    log.info("\n>>> Starting Phase 2: Deduplication")
    dedup_result = await phase_2_dedup()
    t2 = time.time()
    log.info("Phase 2 done in %.0f seconds", t2 - t1)

    # Phase 3: Embeddings
    log.info("\n>>> Starting Phase 3: Embedding Generation")
    embed_result = await phase_3_embeddings()
    t3 = time.time()
    log.info("Phase 3 done in %.0f seconds", t3 - t2)

    # Phase 4: Knowledge
    log.info("\n>>> Starting Phase 4: Outfit Knowledge")
    try:
        knowledge_result = await phase_4_knowledge()
    except Exception as e:
        log.warning("Phase 4 failed (non-critical): %s", e)
        knowledge_result = {"error": str(e)}
    t4 = time.time()
    log.info("Phase 4 done in %.0f seconds", t4 - t3)

    # Final report
    await final_report()

    total_elapsed = time.time() - t0
    hours = int(total_elapsed // 3600)
    minutes = int((total_elapsed % 3600) // 60)
    log.info("TOTAL TIME: %dh %dm", hours, minutes)


if __name__ == "__main__":
    asyncio.run(main())
