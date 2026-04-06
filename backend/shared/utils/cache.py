"""Lightweight Redis cache helpers for API responses."""

from __future__ import annotations

import hashlib
import json
import logging
from functools import wraps
from typing import Any, Callable

import redis.asyncio as aioredis

from shared.config.settings import settings

logger = logging.getLogger(__name__)

_pool: aioredis.Redis | None = None


def _get_redis() -> aioredis.Redis:
    global _pool
    if _pool is None:
        _pool = aioredis.from_url(
            settings.REDIS_URL,
            decode_responses=True,
            socket_connect_timeout=2,
        )
    return _pool


def _make_key(prefix: str, *parts: Any) -> str:
    raw = ":".join(str(p) for p in parts)
    digest = hashlib.md5(raw.encode(), usedforsecurity=False).hexdigest()[:12]
    return f"cache:{prefix}:{digest}"


async def cache_get(key: str) -> dict | list | None:
    try:
        r = _get_redis()
        data = await r.get(key)
        if data is not None:
            return json.loads(data)
    except Exception:
        logger.debug("cache_get failed for %s", key, exc_info=True)
    return None


async def cache_set(key: str, value: Any, ttl: int = 300) -> None:
    try:
        r = _get_redis()
        await r.set(key, json.dumps(value, default=str), ex=ttl)
    except Exception:
        logger.debug("cache_set failed for %s", key, exc_info=True)


async def cache_delete_pattern(pattern: str) -> None:
    try:
        r = _get_redis()
        cursor = None
        while cursor != 0:
            cursor, keys = await r.scan(cursor=cursor or 0, match=pattern, count=100)
            if keys:
                await r.delete(*keys)
    except Exception:
        logger.debug("cache_delete_pattern failed for %s", pattern, exc_info=True)


async def invalidate_user_cache(user_id: str, prefixes: list[str] | None = None) -> None:
    prefs = prefixes or ["style_dna", "stats", "achievements", "streak", "wardrobe"]
    for p in prefs:
        user_key = _make_key(p, user_id)
        try:
            r = _get_redis()
            await r.delete(user_key)
        except Exception:
            logger.debug("invalidate_user_cache failed for %s/%s", p, user_id, exc_info=True)
