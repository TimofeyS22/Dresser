#!/usr/bin/env python3
"""Unified import pipeline: load DeepFashion + Polyvore JSONL into outfit_knowledge_samples.

Usage:
    python -m scripts.import_knowledge [--dir artifacts/knowledge] [--batch-size 500]
"""
from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from shared.config.settings import settings  # noqa: E402
from shared.models.database import async_session_factory, engine  # noqa: E402
from shared.models.outfit_knowledge import OutfitKnowledgeSample  # noqa: E402

from sqlalchemy import select, text  # noqa: E402


async def import_jsonl_file(filepath: Path, batch_size: int = 500) -> dict:
    """Read a JSONL file and upsert samples into outfit_knowledge_samples."""
    if not filepath.exists():
        logger.warning("File not found: %s", filepath)
        return {"file": str(filepath), "status": "not_found", "imported": 0, "skipped": 0}

    batch_id = f"import_{filepath.stem}_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
    imported = 0
    skipped = 0
    errors = 0
    batch: list[OutfitKnowledgeSample] = []

    with open(filepath, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
            except json.JSONDecodeError:
                errors += 1
                continue

            source = data.get("source", "unknown")
            sample_key = data.get("sample_key", "")
            if not sample_key:
                skipped += 1
                continue

            sample = OutfitKnowledgeSample(
                id=uuid.uuid4(),
                source=source,
                dataset_name=data.get("dataset_name"),
                sample_key=sample_key,
                image_url=data.get("image_url"),
                style=data.get("style"),
                season=data.get("season"),
                gender=data.get("gender"),
                description=data.get("description"),
                colors=data.get("colors"),
                body_type_tags=data.get("body_type_tags"),
                attribute_tags=data.get("attribute_tags"),
                metadata_payload=data.get("metadata"),
                quality_score=float(data.get("quality_score", 0.0)),
                is_active=True,
                import_batch_id=batch_id,
            )
            batch.append(sample)

            if len(batch) >= batch_size:
                count = await _flush_batch(batch)
                imported += count
                skipped += len(batch) - count
                batch.clear()

    if batch:
        count = await _flush_batch(batch)
        imported += count
        skipped += len(batch) - count
        batch.clear()

    result = {
        "file": str(filepath),
        "status": "ok",
        "batch_id": batch_id,
        "imported": imported,
        "skipped": skipped,
        "errors": errors,
    }
    logger.info(
        "Imported %s: %d new, %d skipped, %d errors",
        filepath.name, imported, skipped, errors,
    )
    return result


async def _flush_batch(batch: list[OutfitKnowledgeSample]) -> int:
    """Insert batch, skip duplicates on (source, sample_key) conflict."""
    inserted = 0
    async with async_session_factory() as session:
        for sample in batch:
            existing = await session.execute(
                select(OutfitKnowledgeSample.id).where(
                    OutfitKnowledgeSample.source == sample.source,
                    OutfitKnowledgeSample.sample_key == sample.sample_key,
                ).limit(1)
            )
            if existing.scalar_one_or_none() is not None:
                continue
            session.add(sample)
            inserted += 1
        if inserted:
            await session.commit()
    return inserted


async def run_import(knowledge_dir: Path, batch_size: int) -> dict:
    """Import all JSONL files from the knowledge directory."""
    jsonl_files = sorted(knowledge_dir.glob("*.jsonl"))
    if not jsonl_files:
        logger.warning("No JSONL files found in %s", knowledge_dir)
        return {"status": "no_files", "results": []}

    logger.info("Found %d JSONL files in %s", len(jsonl_files), knowledge_dir)
    results = []
    total_imported = 0
    for filepath in jsonl_files:
        result = await import_jsonl_file(filepath, batch_size=batch_size)
        results.append(result)
        total_imported += result.get("imported", 0)

    logger.info("Total imported: %d samples from %d files", total_imported, len(jsonl_files))
    return {
        "status": "ok",
        "total_imported": total_imported,
        "files_processed": len(jsonl_files),
        "results": results,
    }


def main():
    parser = argparse.ArgumentParser(description="Import knowledge JSONL into DB")
    parser.add_argument("--dir", type=str, default="artifacts/knowledge",
                        help="Directory containing JSONL files")
    parser.add_argument("--batch-size", type=int, default=500)
    args = parser.parse_args()

    knowledge_dir = Path(args.dir)
    if not knowledge_dir.exists():
        logger.error("Directory not found: %s", knowledge_dir)
        sys.exit(1)

    result = asyncio.run(run_import(knowledge_dir, args.batch_size))
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
