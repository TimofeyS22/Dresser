import asyncio
import uuid
from collections.abc import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from shared.models.database import Base, get_db
from shared.models.user import User, UserProfile
from shared.models.outfit import Outfit, OutfitItem
from shared.models.ingestion import IngestionEvent, IngestionRun  # noqa: F401
from shared.models.ai_eval import AiEvalRating  # noqa: F401
from shared.models.ai_ranking import AiRankingEvent  # noqa: F401
from shared.models.embedding_drift import EmbeddingDriftSnapshot  # noqa: F401

from main import app
from services.auth_service.main import _create_tokens

TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestingSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


async def _override_get_db() -> AsyncGenerator[AsyncSession, None]:
    async with TestingSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


app.dependency_overrides[get_db] = _override_get_db


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async with TestingSessionLocal() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def test_user(db_session: AsyncSession) -> User:
    user = User(
        id=uuid.uuid4(),
        email="testuser@example.com",
        password_hash=pwd_context.hash("TestPass123!"),
        name="Test User",
        subscription_plan="free",
    )
    db_session.add(user)
    await db_session.flush()

    profile = UserProfile(
        user_id=user.id,
        gender="male",
        age=25,
        height=180,
        weight=75,
        body_type="athletic",
        style_preferences=["casual", "streetwear"],
        budget_level="medium",
        city="Москва",
        marketplaces=["wildberries", "ozon"],
    )
    db_session.add(profile)
    await db_session.commit()
    return user


@pytest_asyncio.fixture
async def auth_headers(test_user: User) -> dict[str, str]:
    tokens = _create_tokens(str(test_user.id))
    return {"Authorization": f"Bearer {tokens.access_token}"}


@pytest_asyncio.fixture
async def sample_outfits(db_session: AsyncSession) -> list[Outfit]:
    outfits = []
    for i, (style, season, gender) in enumerate([
        ("casual", "summer", "unisex"),
        ("formal", "winter", "male"),
        ("streetwear", "autumn", "female"),
        ("minimalist", "spring", "unisex"),
    ]):
        outfit = Outfit(
            id=uuid.uuid4(),
            image_url=f"https://cdn.example.com/outfit_{i}.jpg",
            style=style,
            season=season,
            gender=gender,
            description=f"Test {style} outfit for {season}",
            colors=["black", "white"],
        )
        db_session.add(outfit)
        outfits.append(outfit)

    item = OutfitItem(
        id=uuid.uuid4(),
        outfit_id=outfits[0].id,
        category="top",
        name="White T-Shirt",
        image_url="https://cdn.example.com/tshirt.jpg",
    )
    db_session.add(item)
    await db_session.commit()
    return outfits
