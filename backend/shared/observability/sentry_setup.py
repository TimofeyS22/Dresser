from __future__ import annotations

import logging

from shared.config.settings import settings

logger = logging.getLogger("dresser.sentry")


def init_sentry(service_name: str) -> bool:
    """Initialize Sentry if SDK and DSN are available."""
    if not settings.SENTRY_DSN.strip():
        return False

    try:
        import sentry_sdk
        from sentry_sdk.integrations.celery import CeleryIntegration
        from sentry_sdk.integrations.fastapi import FastApiIntegration
    except Exception as exc:  # pragma: no cover - environment dependent
        logger.warning("sentry_sdk_unavailable service=%s error=%s", service_name, exc)
        return False

    sentry_sdk.init(
        dsn=settings.SENTRY_DSN,
        environment=settings.SENTRY_ENVIRONMENT,
        traces_sample_rate=float(settings.SENTRY_TRACES_SAMPLE_RATE),
        integrations=[FastApiIntegration(), CeleryIntegration()],
        release="dresser-backend@1.0.0",
    )
    logger.info("sentry_enabled service=%s environment=%s", service_name, settings.SENTRY_ENVIRONMENT)
    return True
