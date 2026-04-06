from __future__ import annotations

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from shared.config.settings import settings
from shared.models.database import Base

# Register all models with Base.metadata for autogenerate.
import shared.models.ai_eval  # noqa: F401
import shared.models.ai_ranking  # noqa: F401
import shared.models.device_token  # noqa: F401
import shared.models.embedding_drift  # noqa: F401
import shared.models.gamification  # noqa: F401
import shared.models.impression  # noqa: F401
import shared.models.ingestion  # noqa: F401
import shared.models.outfit  # noqa: F401
import shared.models.outfit_knowledge  # noqa: F401
import shared.models.payment  # noqa: F401
import shared.models.product  # noqa: F401
import shared.models.subscription  # noqa: F401
import shared.models.swipe  # noqa: F401
import shared.models.taste_vector  # noqa: F401
import shared.models.user  # noqa: F401
import shared.models.wardrobe  # noqa: F401

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def get_url() -> str:
    return settings.DATABASE_URL


def run_migrations_offline() -> None:
    url = get_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    section = config.get_section(config.config_ini_section) or {}
    section["sqlalchemy.url"] = get_url()

    connectable = async_engine_from_config(
        section,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
