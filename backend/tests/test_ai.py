import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_ai_model_catalog_endpoint(client: AsyncClient):
    response = await client.get("/api/v1/ai/models")
    assert response.status_code == 200
    data = response.json()
    assert "provider" in data
    assert "active_model" in data
    assert "routing" in data
    assert isinstance(data.get("chat_models"), list)


@pytest.mark.asyncio
async def test_ai_model_routing_resolve_endpoint(client: AsyncClient):
    response = await client.get("/api/v1/ai/routing/resolve", params={"task": "stylist_chat"})
    assert response.status_code == 200
    data = response.json()
    assert data["task"] == "stylist_chat"
    assert "model" in data


@pytest.mark.asyncio
async def test_ai_prompt_registry_endpoint(client: AsyncClient):
    response = await client.get("/api/v1/ai/prompts")
    assert response.status_code == 200
    data = response.json()
    assert "active_versions" in data
    assert "available_versions" in data
    assert "outfit_generation" in data["available_versions"]


@pytest.mark.asyncio
async def test_ai_prompt_resolve_endpoint(client: AsyncClient):
    response = await client.get("/api/v1/ai/prompts/resolve", params={"task": "stylist_chat"})
    assert response.status_code == 200
    data = response.json()
    assert data["task"] == "stylist_chat"
    assert data["version"] in {"v1", "v2"}
    assert isinstance(data.get("template"), str)
    assert len(data["template"]) > 20


@pytest.mark.asyncio
async def test_ai_prompt_resolve_invalid_task(client: AsyncClient):
    response = await client.get("/api/v1/ai/prompts/resolve", params={"task": "unknown_task"})
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_ai_eval_rating_create_and_metrics(client: AsyncClient):
    payload = {
        "task": "outfit_generation",
        "prompt_version": "v1",
        "model_name": "qwen2.5:7b",
        "rating_overall": 5,
        "rating_style_match": 4,
        "rating_weather_fit": 5,
        "rating_practicality": 4,
        "rater_id": "qa-1",
        "notes": "Good outfit quality",
        "latency_ms": 820.5,
    }
    create_response = await client.post("/api/v1/ai/eval/ratings", json=payload)
    assert create_response.status_code == 200
    create_data = create_response.json()
    assert create_data["status"] == "ok"
    assert "rating_id" in create_data

    metrics_response = await client.get(
        "/api/v1/ai/eval/metrics",
        params={"days": 30, "task": "outfit_generation"},
    )
    assert metrics_response.status_code == 200
    metrics_data = metrics_response.json()
    assert metrics_data["status"] == "ok"
    assert metrics_data["days"] == 30
    assert len(metrics_data["metrics"]) >= 1
    assert metrics_data["metrics"][0]["task"] == "outfit_generation"


@pytest.mark.asyncio
async def test_ai_eval_rating_rejects_invalid_scale(client: AsyncClient):
    response = await client.post(
        "/api/v1/ai/eval/ratings",
        json={
            "task": "stylist_chat",
            "prompt_version": "v1",
            "model_name": "qwen2.5:7b",
            "rating_overall": 7,
        },
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_ai_ranking_event_and_top(client: AsyncClient, sample_outfits: list):
    outfit_id = str(sample_outfits[0].id)
    event_create = await client.post(
        "/api/v1/ai/ranking/events",
        json={
            "entity_type": "outfit",
            "entity_id": outfit_id,
            "event_type": "open",
            "source": "test",
        },
    )
    assert event_create.status_code == 200
    created = event_create.json()
    assert created["status"] == "ok"
    assert "event_id" in created

    top_response = await client.get(
        "/api/v1/ai/ranking/top",
        params={"entity_type": "outfit", "days": 30, "limit": 10},
    )
    assert top_response.status_code == 200
    top_data = top_response.json()
    assert top_data["status"] == "ok"
    assert top_data["entity_type"] == "outfit"
    assert isinstance(top_data["top"], list)
    assert any(item["entity_id"] == outfit_id for item in top_data["top"])


@pytest.mark.asyncio
async def test_ai_ranking_event_invalid_payload(client: AsyncClient):
    response = await client.post(
        "/api/v1/ai/ranking/events",
        json={
            "entity_type": "invalid_type",
            "entity_id": "not-uuid",
            "event_type": "unknown",
        },
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_embedding_drift_snapshot_and_status(client: AsyncClient, monkeypatch: pytest.MonkeyPatch):
    from services.ai_service import main as ai_main

    async def fake_collect_vectors(collection_name: str, sample_limit: int):  # noqa: ANN001
        _ = (collection_name, sample_limit)
        return [
            [1.0, 0.0, 0.0],
            [0.9, 0.1, 0.0],
            [0.8, 0.2, 0.0],
        ]

    monkeypatch.setattr(ai_main, "_collect_collection_vectors", fake_collect_vectors)

    create_first = await client.post(
        "/api/v1/ai/embeddings/drift/snapshot",
        params={"collection": "product", "sample_limit": 3, "tag": "baseline"},
    )
    assert create_first.status_code == 200

    async def fake_collect_vectors_shifted(collection_name: str, sample_limit: int):  # noqa: ANN001
        _ = (collection_name, sample_limit)
        return [
            [2.0, 0.0, 0.0],
            [1.9, 0.1, 0.0],
            [1.8, 0.2, 0.0],
        ]

    monkeypatch.setattr(ai_main, "_collect_collection_vectors", fake_collect_vectors_shifted)
    create_second = await client.post(
        "/api/v1/ai/embeddings/drift/snapshot",
        params={"collection": "product", "sample_limit": 3, "tag": "candidate"},
    )
    assert create_second.status_code == 200

    status_response = await client.get(
        "/api/v1/ai/embeddings/drift/status",
        params={"collection": "product", "baseline_days": 30},
    )
    assert status_response.status_code == 200
    status_data = status_response.json()
    assert status_data["status"] == "ok"
    assert status_data["collection"] == "product"
    assert status_data["latest_snapshot"] is not None
    assert "mean_norm_delta_pct" in status_data["deltas"]
    assert isinstance(status_data["alerts"], list)


@pytest.mark.asyncio
async def test_embedding_drift_status_invalid_collection(client: AsyncClient):
    response = await client.get(
        "/api/v1/ai/embeddings/drift/status",
        params={"collection": "unknown"},
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_embedding_drift_snapshot_qdrant_error_returns_503(
    client: AsyncClient, monkeypatch: pytest.MonkeyPatch
):
    from services.ai_service import main as ai_main

    async def fake_collect_vectors_fail(collection_name: str, sample_limit: int):  # noqa: ANN001
        _ = (collection_name, sample_limit)
        raise RuntimeError("collection not found")

    monkeypatch.setattr(ai_main, "_collect_collection_vectors", fake_collect_vectors_fail)
    response = await client.post(
        "/api/v1/ai/embeddings/drift/snapshot",
        params={"collection": "product", "sample_limit": 10},
    )
    assert response.status_code == 503
    assert "Failed to read vectors from Qdrant collection" in response.json()["detail"]
