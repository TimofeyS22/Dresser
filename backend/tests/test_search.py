import uuid
from types import SimpleNamespace

import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from shared.models.product import MarketplaceProduct, PriceHistory


@pytest_asyncio.fixture
async def sample_product(db_session: AsyncSession) -> MarketplaceProduct:
    product = MarketplaceProduct(
        id=uuid.uuid4(),
        marketplace="wildberries",
        external_id=f"wb-{uuid.uuid4().hex[:8]}",
        name="Куртка демо",
        image_url="https://example.com/jacket.jpg",
        price=4990.0,
        original_price=6990.0,
        rating=4.5,
        review_count=123,
        brand="DemoBrand",
        deep_link="https://example.com/product",
    )
    db_session.add(product)
    await db_session.flush()

    db_session.add(PriceHistory(product_id=product.id, price=4990.0))
    db_session.add(PriceHistory(product_id=product.id, price=4790.0))
    await db_session.commit()
    return product


@pytest.mark.asyncio
class TestSearchEndpoints:
    async def test_marketplace_search_returns_results(
        self, client: AsyncClient, sample_product: MarketplaceProduct
    ):
        response = await client.get("/api/v1/marketplace/search", params={"q": "Куртка"})
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert any(item["id"] == str(sample_product.id) for item in data)

    async def test_price_history_returns_rows(
        self, client: AsyncClient, sample_product: MarketplaceProduct
    ):
        response = await client.get(f"/api/v1/products/{sample_product.id}/price-history")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        assert "price" in data[0]
        assert "recorded_at" in data[0]

    async def test_similar_products_by_embedding(
        self,
        client: AsyncClient,
        sample_product: MarketplaceProduct,
        monkeypatch: pytest.MonkeyPatch,
    ):
        from services.search_service import main as search_main

        fake_hits = [SimpleNamespace(payload={"product_id": str(sample_product.id)})]

        async def fake_search(*args, **kwargs):  # noqa: ANN002, ANN003
            return fake_hits

        monkeypatch.setattr(search_main.qdrant, "search", fake_search, raising=False)

        response = await client.post(
            "/api/v1/marketplace/similar",
            json={"embedding": [0.1] * 8, "limit": 5},
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    async def test_similar_products_requires_input(self, client: AsyncClient):
        response = await client.post("/api/v1/marketplace/similar", json={"limit": 3})
        assert response.status_code == 400

    async def test_similar_products_by_image_url(
        self,
        client: AsyncClient,
        sample_product: MarketplaceProduct,
        monkeypatch: pytest.MonkeyPatch,
    ):
        from services.search_service import main as search_main

        fake_hits = [SimpleNamespace(payload={"product_id": str(sample_product.id)})]

        async def fake_encode_image(_image_url: str):
            return [0.2] * 8

        async def fake_search(*args, **kwargs):  # noqa: ANN002, ANN003
            return fake_hits

        monkeypatch.setattr(
            search_main,
            "_encode_image_via_embedding_gateway",
            fake_encode_image,
            raising=False,
        )
        monkeypatch.setattr(search_main.qdrant, "search", fake_search, raising=False)

        response = await client.post(
            "/api/v1/marketplace/similar",
            json={"image_url": "https://example.com/item.jpg", "limit": 3},
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    async def test_match_outfit_products(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
        sample_product: MarketplaceProduct,
        sample_outfits: list,
        monkeypatch: pytest.MonkeyPatch,
    ):
        from services.search_service import main as search_main

        outfit = sample_outfits[0]
        outfit.embedding_id = str(outfit.id)
        db_session.add(outfit)
        await db_session.commit()

        fake_retrieve = [SimpleNamespace(vector=[0.1] * 8)]
        fake_search_hits = [
            SimpleNamespace(
                payload={"product_id": str(sample_product.id)},
                score=0.87,
            )
        ]

        async def fake_qdrant_retrieve(*args, **kwargs):  # noqa: ANN002, ANN003
            return fake_retrieve

        async def fake_qdrant_search(*args, **kwargs):  # noqa: ANN002, ANN003
            return fake_search_hits

        monkeypatch.setattr(search_main.qdrant, "retrieve", fake_qdrant_retrieve, raising=False)
        monkeypatch.setattr(search_main.qdrant, "search", fake_qdrant_search, raising=False)

        response = await client.get(f"/api/v1/marketplace/match-outfit/{outfit.id}")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 1
        assert data[0]["id"] == str(sample_product.id)
        assert data[0]["similarity_score"] == pytest.approx(0.87)


def test_product_matcher_normalizes_category_aliases():
    from services.search_service.product_matcher import ProductMatcher

    filters = ProductMatcher._build_filters("Верх", None, "wildberries")
    assert filters["category"] == "shirt"
    assert filters["marketplace"] == "wildberries"

    filters_with_prefixed_key = ProductMatcher._build_filters("women_dress", None, None)
    assert filters_with_prefixed_key["category"] == "dress"
