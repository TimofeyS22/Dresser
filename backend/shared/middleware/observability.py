from __future__ import annotations

import ipaddress
import logging
import time
import uuid

import redis.asyncio as redis
from fastapi import Request
from fastapi.responses import JSONResponse

from shared.config.settings import settings
from shared.logging.json_logging import setup_json_logging

logger = logging.getLogger("dresser.api")

_TOKEN_BUCKET_SCRIPT = """
local key = KEYS[1]
local now = tonumber(ARGV[1])
local capacity = tonumber(ARGV[2])
local refill_rate = tonumber(ARGV[3])
local ttl_seconds = tonumber(ARGV[4])

local data = redis.call("HMGET", key, "tokens", "ts")
local tokens = tonumber(data[1])
local ts = tonumber(data[2])

if tokens == nil then
  tokens = capacity
  ts = now
end

local elapsed = math.max(0, now - ts)
local refilled = elapsed * refill_rate
tokens = math.min(capacity, tokens + refilled)

local allowed = 0
if tokens >= 1.0 then
  allowed = 1
  tokens = tokens - 1.0
end

redis.call("HMSET", key, "tokens", tokens, "ts", now)
redis.call("EXPIRE", key, ttl_seconds)

return {allowed, tokens}
"""


def _excluded_paths() -> set[str]:
    return {
        path.strip()
        for path in settings.RATE_LIMIT_EXCLUDE_PATHS.split(",")
        if path.strip()
    }


def _path_tier_rules() -> list[tuple[str, str]]:
    rules: list[tuple[str, str]] = []
    for item in settings.RATE_LIMIT_PATH_TIERS.split(","):
        part = item.strip()
        if not part or "=" not in part:
            continue
        prefix, tier = part.split("=", 1)
        prefix = prefix.strip()
        tier = tier.strip().lower()
        if prefix and tier:
            rules.append((prefix, tier))
    rules.sort(key=lambda row: len(row[0]), reverse=True)
    return rules


def _trusted_proxy_networks() -> list[ipaddress._BaseNetwork]:
    networks: list[ipaddress._BaseNetwork] = []
    for cidr in settings.TRUSTED_PROXY_CIDRS.split(","):
        value = cidr.strip()
        if not value:
            continue
        try:
            networks.append(ipaddress.ip_network(value, strict=False))
        except ValueError:
            continue
    return networks


def _parse_ip(value: str | None) -> ipaddress._BaseAddress | None:
    if not value:
        return None
    try:
        return ipaddress.ip_address(value.strip())
    except ValueError:
        return None


def _is_trusted_proxy(ip_value: str | None) -> bool:
    ip_obj = _parse_ip(ip_value)
    if ip_obj is None:
        return False
    for network in _trusted_proxy_networks():
        if ip_obj in network:
            return True
    return False


def _client_ip_from_forwarded_chain(remote_ip: str | None, forwarded_header: str | None) -> str:
    # Trust forwarded chain only when the immediate peer is trusted.
    if not _is_trusted_proxy(remote_ip):
        return remote_ip or "unknown"

    chain = [item.strip() for item in (forwarded_header or "").split(",") if item.strip()]
    chain.append(remote_ip or "")
    # Pick first non-trusted peer from right to left.
    for candidate in reversed(chain):
        if not _is_trusted_proxy(candidate):
            return candidate
    return chain[0] if chain else "unknown"


def _resolve_rate_limit_tier(path: str) -> str:
    for prefix, tier in _path_tier_rules():
        if path.startswith(prefix):
            return tier
    return "default"


def _tier_settings(tier: str) -> tuple[int, float]:
    normalized = (tier or "default").strip().lower()
    mapping: dict[str, tuple[int, float]] = {
        "default": (settings.RATE_LIMIT_TIER_DEFAULT_CAPACITY, settings.RATE_LIMIT_TIER_DEFAULT_REFILL),
        "auth": (settings.RATE_LIMIT_TIER_AUTH_CAPACITY, settings.RATE_LIMIT_TIER_AUTH_REFILL),
        "search": (settings.RATE_LIMIT_TIER_SEARCH_CAPACITY, settings.RATE_LIMIT_TIER_SEARCH_REFILL),
        "ai": (settings.RATE_LIMIT_TIER_AI_CAPACITY, settings.RATE_LIMIT_TIER_AI_REFILL),
        "ingestion": (settings.RATE_LIMIT_TIER_INGESTION_CAPACITY, settings.RATE_LIMIT_TIER_INGESTION_REFILL),
    }
    return mapping.get(normalized, mapping["default"])


def _abuse_path_patterns() -> list[str]:
    return [part.strip().lower() for part in settings.ABUSE_BLOCK_PATH_PATTERNS.split(",") if part.strip()]


def _abuse_user_agent_tokens() -> list[str]:
    return [part.strip().lower() for part in settings.ABUSE_BLOCKED_UA_SUBSTRINGS.split(",") if part.strip()]


def _detect_abuse_reason(request: Request) -> str | None:
    ua = (request.headers.get("user-agent") or "").lower()
    for token in _abuse_user_agent_tokens():
        if token and token in ua:
            return f"blocked_user_agent:{token}"
    path_and_query = f"{request.url.path}?{request.url.query}".lower()
    for pattern in _abuse_path_patterns():
        if pattern and pattern in path_and_query:
            return f"blocked_path_pattern:{pattern}"
    return None


def _request_identity(request: Request) -> str:
    remote_ip = request.client.host if request.client and request.client.host else None
    forwarded_header = request.headers.get(settings.REAL_IP_HEADER, "")
    return _client_ip_from_forwarded_chain(remote_ip, forwarded_header)


def setup_observability_logging() -> None:
    setup_json_logging("dresser.api")


async def observability_middleware(request: Request, call_next):
    request_id = request.headers.get("x-request-id") or str(uuid.uuid4())
    trace_id = request.headers.get("x-trace-id") or request_id
    started = time.perf_counter()

    request.state.request_id = request_id
    request.state.trace_id = trace_id

    extra = {"request_id": request_id, "trace_id": trace_id}
    logger.info(
        "request_started",
        extra={
            **extra,
            "event": "request_started",
            "method": request.method,
            "path": request.url.path,
        },
    )

    abuse_reason = _detect_abuse_reason(request)
    if abuse_reason:
        logger.warning(
            "abuse_blocked",
            extra={
                **extra,
                "event": "abuse_blocked",
                "reason": abuse_reason,
                "method": request.method,
                "path": request.url.path,
            },
        )
        response = JSONResponse(
            status_code=403,
            content={
                "detail": "Request blocked by abuse protection",
                "reason": abuse_reason,
                "request_id": request_id,
                "trace_id": trace_id,
            },
        )
        response.headers["X-Request-Id"] = request_id
        response.headers["X-Trace-Id"] = trace_id
        return response

    if settings.RATE_LIMIT_ENABLED and request.url.path not in _excluded_paths():
        redis_client = redis.from_url(settings.REDIS_URL)
        try:
            identity = _request_identity(request)
            tier = _resolve_rate_limit_tier(request.url.path)
            capacity, refill_rate = _tier_settings(tier)
            key = f"{settings.RATE_LIMIT_REDIS_PREFIX}:{tier}:{identity}"
            now = time.time()
            ttl = max(int(capacity / max(refill_rate, 0.01)) + 5, 5)
            allowed, tokens_left = await redis_client.eval(
                _TOKEN_BUCKET_SCRIPT,
                1,
                key,
                now,
                capacity,
                refill_rate,
                ttl,
            )
            if int(allowed) == 0:
                logger.warning(
                    "rate_limited",
                    extra={
                        **extra,
                        "event": "rate_limited",
                        "method": request.method,
                        "path": request.url.path,
                        "client_ip": identity,
                        "tier": tier,
                    },
                )
                response = JSONResponse(
                    status_code=429,
                    content={
                        "detail": "Rate limit exceeded",
                        "request_id": request_id,
                        "trace_id": trace_id,
                    },
                )
                response.headers["X-Request-Id"] = request_id
                response.headers["X-Trace-Id"] = trace_id
                response.headers["X-RateLimit-Tier"] = tier
                response.headers["X-RateLimit-Limit"] = str(capacity)
                response.headers["X-RateLimit-Remaining"] = str(int(float(tokens_left)))
                return response
            request.state.rate_limit_remaining = int(float(tokens_left))
            request.state.rate_limit_tier = tier
            request.state.rate_limit_limit = capacity
        finally:
            await redis_client.aclose()

    response = await call_next(request)
    duration_ms = int((time.perf_counter() - started) * 1000)

    logger.info(
        "request_finished",
        extra={
            **extra,
            "event": "request_finished",
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "duration_ms": duration_ms,
        },
    )
    response.headers["X-Request-Id"] = request_id
    response.headers["X-Trace-Id"] = trace_id
    response.headers["X-RateLimit-Tier"] = str(getattr(request.state, "rate_limit_tier", "default"))
    response.headers["X-RateLimit-Limit"] = str(
        getattr(request.state, "rate_limit_limit", settings.RATE_LIMIT_TIER_DEFAULT_CAPACITY)
    )
    response.headers["X-RateLimit-Remaining"] = str(
        getattr(request.state, "rate_limit_remaining", settings.RATE_LIMIT_TIER_DEFAULT_CAPACITY)
    )
    return response
