from types import SimpleNamespace

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
class TestIngestionEndpoints:
    async def test_ingestion_status(self, client: AsyncClient):
        response = await client.get("/api/v1/ingestion/status")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "pipelines" in data

    async def test_ingestion_metrics(self, client: AsyncClient):
        response = await client.get("/api/v1/ingestion/metrics")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "generated_at" in data
        assert "storage" in data
        assert "source_totals" in data

    async def test_ingestion_runs(self, client: AsyncClient):
        response = await client.get("/api/v1/ingestion/runs")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "runs" in data

    async def test_ingestion_profiles(self, client: AsyncClient):
        response = await client.get("/api/v1/ingestion/profiles")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "profiles" in data
        assert "dev" in data["profiles"]
        assert "popular_brands" in data

    async def test_ingestion_quality_summary(self, client: AsyncClient):
        response = await client.get("/api/v1/ingestion/quality-summary")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "generated_at" in data
        assert "marketplaces" in data

    async def test_ingestion_freshness(self, client: AsyncClient):
        response = await client.get("/api/v1/ingestion/freshness", params={"sla_hours": 48})
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["sla_hours"] == 48
        assert "marketplaces" in data

    async def test_ingestion_daily_trends(self, client: AsyncClient):
        response = await client.get("/api/v1/ingestion/trends/daily", params={"days": 7})
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["days"] == 7
        assert "trends" in data

    async def test_ingestion_mvp_recommendations(self, client: AsyncClient):
        response = await client.get("/api/v1/ingestion/mvp/recommendations")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "recommendations" in data

    async def test_ingestion_retry_policies(self, client: AsyncClient):
        response = await client.get("/api/v1/ingestion/retry-policies")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "policies" in data

    async def test_ingestion_alerts(self, client: AsyncClient):
        response = await client.get("/api/v1/ingestion/alerts", params={"days": 14})
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "alerts" in data

    async def test_ingestion_charts_config(self, client: AsyncClient):
        response = await client.get("/api/v1/ingestion/charts/config")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "config" in data
        assert "series" in data["config"]
        assert "thresholds" in data["config"]

    async def test_ingestion_phase1_config(self, client: AsyncClient):
        response = await client.get("/api/v1/ingestion/phase1/config")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "config" in data
        assert "profiles" in data["config"]

    async def test_ingestion_dead_letter(self, client: AsyncClient):
        response = await client.get("/api/v1/ingestion/dead-letter", params={"limit": 20})
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "dead_letters" in data

    async def test_circuit_breaker_status(self, client: AsyncClient):
        response = await client.get("/api/v1/ingestion/circuit-breaker/status")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "breakers" in data

    async def test_ingestion_runs_db(self, client: AsyncClient):
        response = await client.get("/api/v1/ingestion/runs/db", params={"days": 14, "limit": 20})
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["days"] == 14
        assert "runs" in data

    async def test_ingestion_coverage_gaps(self, client: AsyncClient):
        response = await client.get(
            "/api/v1/ingestion/coverage-gaps",
            params={"days": 14, "min_coverage_ratio": 0.2},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "gaps" in data

    async def test_ingestion_events_db(self, client: AsyncClient):
        response = await client.get("/api/v1/ingestion/events/db", params={"days": 14, "limit": 20})
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["days"] == 14
        assert "events" in data

    async def test_start_price_update_async(
        self, client: AsyncClient, monkeypatch: pytest.MonkeyPatch
    ):
        from services.scraper_service import main as ingestion_main

        monkeypatch.setattr(
            ingestion_main.update_prices_task,
            "apply_async",
            lambda *args, **kwargs: SimpleNamespace(id="task-1"),
        )

        response = await client.post(
            "/api/v1/ingestion/price-update/start",
            params={"async_mode": "true"},
        )
        assert response.status_code == 200
        body = response.json()
        assert body["queued"] is True
        assert body["task_ids"] == ["task-1"]

    async def test_start_marketplace_sync(
        self, client: AsyncClient, monkeypatch: pytest.MonkeyPatch
    ):
        from services.scraper_service import main as ingestion_main

        async def fake_run_marketplace_pipeline(*args, **kwargs):  # noqa: ANN002, ANN003
            await ingestion_main.manager.mark_run_for_test(
                source="wildberries",
                new_objects=4,
                errors=0,
                sources={"wildberries": {"men_tshirt": 4}},
            )
            return {"men_tshirt": 4}

        monkeypatch.setattr(
            ingestion_main.manager,
            "run_marketplace_pipeline",
            fake_run_marketplace_pipeline,
        )

        response = await client.post(
            "/api/v1/ingestion/marketplace/start",
            json={"marketplace": "wildberries", "async_mode": False},
        )
        assert response.status_code == 200
        body = response.json()
        assert body["queued"] is False
        assert "stats" in body["details"]

        status_response = await client.get("/api/v1/ingestion/status")
        assert status_response.status_code == 200
        status_data = status_response.json()
        wildberries_status = status_data["pipelines"].get("wildberries")
        assert wildberries_status is not None
        assert "last_duration_seconds" in wildberries_status

    async def test_start_marketplace_mvp_sync(
        self, client: AsyncClient, monkeypatch: pytest.MonkeyPatch
    ):
        from services.scraper_service import main as ingestion_main

        async def fake_run_marketplace_pipeline(*args, **kwargs):  # noqa: ANN002, ANN003
            return {"men_tshirt": 2}

        monkeypatch.setattr(
            ingestion_main.manager,
            "run_marketplace_pipeline",
            fake_run_marketplace_pipeline,
        )

        response = await client.post(
            "/api/v1/ingestion/marketplace/mvp/start",
            json={
                "marketplace": "wildberries",
                "profile": "dev",
                "async_mode": False,
            },
        )
        assert response.status_code == 200
        body = response.json()
        assert body["queued"] is False
        assert body["details"]["preset"] == "mvp_popular_brands"

    async def test_start_marketplace_mvp_auto_sync(
        self, client: AsyncClient, monkeypatch: pytest.MonkeyPatch
    ):
        from services.scraper_service import main as ingestion_main

        async def fake_get_recommendations():
            return {
                "status": "ok",
                "generated_at": "2026-03-11T00:00:00+00:00",
                "recommendations": {
                    "wildberries": {
                        "recommended_profile": "dev",
                        "recommended_only_popular_brands": True,
                    }
                },
            }

        async def fake_run_marketplace_pipeline(*args, **kwargs):  # noqa: ANN002, ANN003
            return {"men_tshirt": 1}

        monkeypatch.setattr(
            ingestion_main.manager,
            "get_mvp_control_recommendations",
            fake_get_recommendations,
        )
        monkeypatch.setattr(
            ingestion_main.manager,
            "run_marketplace_pipeline",
            fake_run_marketplace_pipeline,
        )

        response = await client.post(
            "/api/v1/ingestion/marketplace/mvp/auto-start",
            params={"marketplace": "wildberries", "async_mode": "false"},
        )
        assert response.status_code == 200
        body = response.json()
        assert body["queued"] is False
        assert body["details"]["preset"] == "mvp_auto"

    async def test_task_status_single(self, client: AsyncClient, monkeypatch: pytest.MonkeyPatch):
        from services.scraper_service import main as ingestion_main

        class FakeResult:
            state = "PENDING"

            def ready(self):
                return False

        monkeypatch.setattr(ingestion_main, "AsyncResult", lambda *args, **kwargs: FakeResult())
        response = await client.get("/api/v1/ingestion/tasks/status", params={"task_id": "task-x"})
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["task_state"] == "PENDING"
        assert data["ready"] is False

    async def test_task_status_bulk(self, client: AsyncClient, monkeypatch: pytest.MonkeyPatch):
        from services.scraper_service import main as ingestion_main

        class FakeResult:
            state = "SUCCESS"

            def ready(self):
                return True

            def successful(self):
                return True

            @property
            def result(self):
                return {"done": True}

        monkeypatch.setattr(ingestion_main, "AsyncResult", lambda *args, **kwargs: FakeResult())
        response = await client.post(
            "/api/v1/ingestion/tasks/status/bulk",
            json=["task-a", "task-b"],
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert len(data["tasks"]) == 2
        assert data["tasks"][0]["task_state"] == "SUCCESS"

    async def test_dead_letter_replay_sync(self, client: AsyncClient, monkeypatch: pytest.MonkeyPatch):
        from services.scraper_service import main as ingestion_main

        async def fake_replay_failed_categories(*args, **kwargs):  # noqa: ANN002, ANN003
            return {
                "status": "ok",
                "marketplace": "wildberries",
                "replayed_categories": ["men_tshirt"],
                "stats": {"men_tshirt": 0},
                "cleared": 1,
            }

        monkeypatch.setattr(
            ingestion_main.manager,
            "replay_failed_categories",
            fake_replay_failed_categories,
        )
        response = await client.post(
            "/api/v1/ingestion/dead-letter/replay",
            json={
                "marketplace": "wildberries",
                "profile": "dev",
                "async_mode": False,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["marketplace"] == "wildberries"
