import uuid

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from shared.config.settings import settings
from shared.models.product import MarketplaceProduct
from shared.models.user import User
from shared.models.wardrobe import Capsule, SavedProduct, WardrobeItem


@pytest.fixture(autouse=True)
def _disable_rate_limit_for_test():
    original = settings.RATE_LIMIT_ENABLED
    settings.RATE_LIMIT_ENABLED = False
    try:
        yield
    finally:
        settings.RATE_LIMIT_ENABLED = original


@pytest.mark.asyncio
async def test_wardrobe_items_endpoint(
    client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
    auth_headers: dict[str, str],
):
    db_session.add(
        WardrobeItem(
            user_id=test_user.id,
            image_url="https://cdn.example.com/item.jpg",
            category="top",
            color="#111111",
        )
    )
    await db_session.commit()

    response = await client.get("/api/v1/wardrobe", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["category"] == "top"
    assert data[0]["image_url"] == "https://cdn.example.com/item.jpg"


@pytest.mark.asyncio
async def test_wardrobe_capsules_endpoint(
    client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
    auth_headers: dict[str, str],
):
    db_session.add(
        Capsule(
            user_id=test_user.id,
            name="Spring Capsule",
            season="spring",
            items=[
                {"id": "1", "image_url": "https://cdn.example.com/1.jpg"},
                {"id": "2", "image_url": "https://cdn.example.com/2.jpg"},
            ],
        )
    )
    await db_session.commit()

    response = await client.get("/api/v1/wardrobe/capsules", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Spring Capsule"
    assert data[0]["item_count"] == 2
    assert len(data[0]["thumbnails"]) == 2


@pytest.mark.asyncio
async def test_saved_products_endpoint(
    client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
    auth_headers: dict[str, str],
):
    product = MarketplaceProduct(
        id=uuid.uuid4(),
        marketplace="wildberries",
        external_id="wb-1",
        name="Test product",
        image_url="https://cdn.example.com/product.jpg",
        price=1999.0,
        original_price=2499.0,
        rating=4.5,
        review_count=42,
        brand="Test Brand",
        in_stock=True,
        deep_link="https://example.com/product",
    )
    db_session.add(product)
    db_session.add(
        SavedProduct(
            user_id=test_user.id,
            product_id=product.id,
            price_at_save=product.price,
        )
    )
    await db_session.commit()

    response = await client.get("/api/v1/products/saved", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["external_id"] == "wb-1"
    assert data[0]["is_saved"] is True
