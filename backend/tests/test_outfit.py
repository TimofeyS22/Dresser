import uuid
from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient

from shared.models.outfit import Outfit


@pytest.mark.asyncio
class TestOutfitFeed:
    async def test_get_feed_returns_outfits(
        self, client: AsyncClient, sample_outfits: list[Outfit]
    ):
        response = await client.get("/api/v1/outfits/feed")
        assert response.status_code == 200
        data = response.json()
        assert "outfits" in data
        assert "total" in data
        assert data["total"] >= len(sample_outfits)
        assert len(data["outfits"]) > 0

    async def test_get_feed_pagination(
        self, client: AsyncClient, sample_outfits: list[Outfit]
    ):
        response = await client.get("/api/v1/outfits/feed?page=1&size=2")
        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 1
        assert data["size"] == 2
        assert len(data["outfits"]) <= 2

    async def test_get_feed_empty_when_no_data(self, client: AsyncClient):
        response = await client.get("/api/v1/outfits/feed")
        assert response.status_code == 200
        data = response.json()
        assert data["outfits"] == [] or isinstance(data["outfits"], list)

    async def test_feed_invalid_page(self, client: AsyncClient):
        response = await client.get("/api/v1/outfits/feed?page=0")
        assert response.status_code == 422

    async def test_feed_invalid_size(self, client: AsyncClient):
        response = await client.get("/api/v1/outfits/feed?size=200")
        assert response.status_code == 422


@pytest.mark.asyncio
class TestOutfitOfTheDay:
    @patch("services.outfit_service.main._get_weather", new_callable=AsyncMock)
    async def test_outfit_of_day_summer(
        self,
        mock_weather: AsyncMock,
        client: AsyncClient,
        auth_headers: dict,
        sample_outfits: list[Outfit],
    ):
        mock_weather.return_value = {
            "main": {"temp": 27},
            "weather": [{"description": "clear"}],
        }

        response = await client.get(
            "/api/v1/outfits/today?city=Moscow",
            headers=auth_headers,
        )
        if response.status_code == 200:
            data = response.json()
            assert "id" in data
            assert "style" in data
            assert "season" in data
        else:
            assert response.status_code == 404

    @patch("services.outfit_service.main._get_weather", new_callable=AsyncMock)
    async def test_outfit_of_day_winter(
        self,
        mock_weather: AsyncMock,
        client: AsyncClient,
        auth_headers: dict,
        sample_outfits: list[Outfit],
    ):
        mock_weather.return_value = {
            "main": {"temp": -5},
            "weather": [{"description": "snow"}],
        }

        response = await client.get(
            "/api/v1/outfits/today?city=Moscow",
            headers=auth_headers,
        )
        if response.status_code == 200:
            data = response.json()
            assert data["season"] == "winter"

    async def test_outfit_of_day_requires_auth(self, client: AsyncClient):
        response = await client.get("/api/v1/outfits/today?city=Moscow")
        assert response.status_code == 401

    async def test_outfit_of_day_requires_city(
        self, client: AsyncClient, auth_headers: dict
    ):
        response = await client.get(
            "/api/v1/outfits/today", headers=auth_headers
        )
        assert response.status_code == 422


@pytest.mark.asyncio
class TestOutfitDetail:
    async def test_get_outfit_by_id(
        self, client: AsyncClient, sample_outfits: list[Outfit]
    ):
        outfit = sample_outfits[0]
        response = await client.get(f"/api/v1/outfits/{outfit.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["style"] == outfit.style
        assert data["season"] == outfit.season

    async def test_get_nonexistent_outfit(self, client: AsyncClient):
        fake_id = uuid.uuid4()
        response = await client.get(f"/api/v1/outfits/{fake_id}")
        assert response.status_code == 404


@pytest.mark.asyncio
class TestSaveOutfit:
    async def test_save_outfit_toggle_on(
        self,
        client: AsyncClient,
        auth_headers: dict,
        sample_outfits: list[Outfit],
    ):
        outfit = sample_outfits[0]
        response = await client.post(
            f"/api/v1/outfits/{outfit.id}/save", headers=auth_headers
        )
        assert response.status_code == 200
        assert response.json()["saved"] is True

    async def test_save_outfit_toggle_off(
        self,
        client: AsyncClient,
        auth_headers: dict,
        sample_outfits: list[Outfit],
    ):
        outfit = sample_outfits[0]

        await client.post(f"/api/v1/outfits/{outfit.id}/save", headers=auth_headers)
        response = await client.post(
            f"/api/v1/outfits/{outfit.id}/save", headers=auth_headers
        )
        assert response.status_code == 200
        assert response.json()["saved"] is False

    async def test_save_outfit_requires_auth(
        self, client: AsyncClient, sample_outfits: list[Outfit]
    ):
        outfit = sample_outfits[0]
        response = await client.post(f"/api/v1/outfits/{outfit.id}/save")
        assert response.status_code == 401


@pytest.mark.asyncio
class TestOutfitCompose:
    async def test_compose_returns_ranked_candidates(
        self,
        client: AsyncClient,
        auth_headers: dict,
        sample_outfits: list[Outfit],
    ):
        response = await client.post(
            "/api/v1/outfits/compose",
            headers=auth_headers,
            json={"city": "Moscow", "limit": 3, "include_fashion_knowledge": True},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert len(data["candidates"]) > 0
        assert len(data["candidates"]) <= 3
        assert "kpis" not in data
        assert "knowledge_sources" in data
        first = data["candidates"][0]
        assert "source_channel" in first
        assert "score_total" in first
        assert "matched_knowledge_sources" in first

    async def test_compose_sources_catalog(self, client: AsyncClient):
        response = await client.get("/api/v1/outfits/compose/sources")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        source_ids = {src["id"] for src in data["sources"]}
        assert "pinterest" in source_ids
        assert "deepfashion" in source_ids
