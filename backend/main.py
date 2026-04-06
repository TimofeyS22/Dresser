import asyncio
import logging

import boto3
import redis.asyncio as redis
from contextlib import asynccontextmanager
from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from qdrant_client import AsyncQdrantClient
from qdrant_client.http.models import Distance, VectorParams
from sqlalchemy import text
from starlette.middleware.trustedhost import TrustedHostMiddleware

from services.auth_service.main import router as auth_router
from services.daily_service.main import router as daily_router
from services.notification_service.main import router as notification_router
from services.weather_service.main import router as weather_router
from services.wardrobe_service.main import router as wardrobe_router
from shared.config.settings import settings
from shared.middleware.observability import (
    observability_middleware,
    setup_observability_logging,
)
from shared.middleware.metrics import metrics_middleware, prometheus_metrics
from shared.models.database import engine
from shared.observability.sentry_setup import init_sentry

logger = logging.getLogger(__name__)


async def _ensure_qdrant_collections() -> None:
    dim = settings.EMBEDDING_DIM
    client = AsyncQdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)
    try:
        for name in [
            settings.QDRANT_PRODUCT_COLLECTION,
            "user_taste",
        ]:
            if not await client.collection_exists(name):
                await client.create_collection(
                    collection_name=name,
                    vectors_config=VectorParams(size=dim, distance=Distance.COSINE),
                )
                logger.info("Created Qdrant collection: %s (dim=%d)", name, dim)
    except Exception:
        logger.warning("Qdrant collection init skipped (service may be starting)", exc_info=True)
    finally:
        await client.close()


async def _ensure_db_tables() -> None:
    from shared.models.daily_signal import DailyOutfitSignal  # noqa: F401
    from shared.models.outfit import Outfit, OutfitItem  # noqa: F401
    from shared.models.wardrobe import WardrobeItem  # noqa: F401
    from shared.models.device_token import DeviceToken  # noqa: F401
    from shared.models.database import Base

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("DB tables ensured")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await _ensure_db_tables()
    await _ensure_qdrant_collections()
    yield


app = FastAPI(
    title="Dresser API",
    version="2.0.0",
    description="Daily Outfit Decision Engine backend",
    lifespan=lifespan,
)
setup_observability_logging()
init_sentry("api")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://drssr.ru", "https://www.drssr.ru", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=[host.strip() for host in settings.ALLOWED_HOSTS.split(",") if host.strip()],
)


app.middleware("http")(observability_middleware)
app.middleware("http")(metrics_middleware)


@app.get("/health")
async def health_check():
    return JSONResponse({"status": "ok"})


@app.get("/metrics")
async def metrics():
    return await prometheus_metrics()


@app.get("/health/ready")
async def readiness_check():
    checks: dict[str, dict[str, str | bool]] = {
        "database": {"ok": False, "detail": "unknown"},
        "redis": {"ok": False, "detail": "unknown"},
        "qdrant": {"ok": False, "detail": "unknown"},
        "s3": {"ok": False, "detail": "unknown"},
    }

    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        checks["database"] = {"ok": True, "detail": "connected"}
    except Exception as exc:
        checks["database"] = {"ok": False, "detail": str(exc)}

    redis_client = redis.from_url(settings.REDIS_URL)
    try:
        await redis_client.ping()
        checks["redis"] = {"ok": True, "detail": "connected"}
    except Exception as exc:
        checks["redis"] = {"ok": False, "detail": str(exc)}
    finally:
        await redis_client.aclose()

    qdrant_client = AsyncQdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)
    try:
        await qdrant_client.get_collections()
        checks["qdrant"] = {"ok": True, "detail": "connected"}
    except Exception as exc:
        checks["qdrant"] = {"ok": False, "detail": str(exc)}
    finally:
        await qdrant_client.close()

    s3_client = boto3.client(
        "s3",
        endpoint_url=settings.S3_ENDPOINT,
        aws_access_key_id=settings.S3_ACCESS_KEY,
        aws_secret_access_key=settings.S3_SECRET_KEY,
    )
    try:
        await asyncio.to_thread(s3_client.list_buckets)
        checks["s3"] = {"ok": True, "detail": "connected"}
    except Exception as exc:
        checks["s3"] = {"ok": False, "detail": str(exc)}

    all_ok = all(service["ok"] for service in checks.values())
    response_status = status.HTTP_200_OK if all_ok else status.HTTP_503_SERVICE_UNAVAILABLE
    return JSONResponse(
        {"status": "ready" if all_ok else "degraded", "checks": checks},
        status_code=response_status,
    )


app.include_router(auth_router, prefix="/api/v1")
app.include_router(daily_router, prefix="/api/v1")
app.include_router(weather_router, prefix="/api/v1")
app.include_router(wardrobe_router, prefix="/api/v1")
app.include_router(notification_router, prefix="/api/v1")
