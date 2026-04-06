"""
Simple backend smoke checks for local/dev environments.

Usage:
  python scripts/smoke_api.py --base-url http://127.0.0.1:8000
"""

from __future__ import annotations

import argparse
import sys
import time
import uuid

import httpx


def _expect(status: int, allowed: set[int], endpoint: str) -> None:
    if status not in allowed:
        raise RuntimeError(f"{endpoint} returned {status}, expected one of {sorted(allowed)}")


def run_smoke(base_url: str, admin_token: str | None = None) -> None:
    email = f"smoke_{uuid.uuid4().hex[:8]}@example.com"
    password = "SmokePass123!"

    with httpx.Client(base_url=base_url, timeout=30) as client:
        admin_headers = (
            {"X-Ingestion-Admin-Token": admin_token}
            if admin_token and admin_token.strip()
            else {}
        )

        # Health checks
        r = client.get("/health")
        _expect(r.status_code, {200}, "/health")
        print("[ok] /health")

        r = client.get("/health/ready")
        _expect(r.status_code, {200, 503}, "/health/ready")
        print(f"[ok] /health/ready ({r.status_code})")

        # Auth flow
        r = client.post(
            "/api/v1/auth/register",
            json={"email": email, "password": password, "name": "Smoke User"},
        )
        _expect(r.status_code, {201, 409}, "/api/v1/auth/register")
        print(f"[ok] register ({r.status_code})")

        r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
        _expect(r.status_code, {200}, "/api/v1/auth/login")
        access_token = r.json()["access_token"]
        refresh_token = r.json()["refresh_token"]
        headers = {"Authorization": f"Bearer {access_token}"}
        print("[ok] login")

        r = client.post("/api/v1/auth/logout", json={"refresh_token": refresh_token})
        _expect(r.status_code, {200}, "/api/v1/auth/logout")
        print("[ok] logout")

        r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
        _expect(r.status_code, {200}, "/api/v1/auth/login")
        access_token = r.json()["access_token"]
        headers = {"Authorization": f"Bearer {access_token}"}

        r = client.post("/api/v1/auth/logout-all", headers=headers)
        _expect(r.status_code, {200}, "/api/v1/auth/logout-all")
        print("[ok] logout-all")

        r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
        _expect(r.status_code, {200}, "/api/v1/auth/login")
        access_token = r.json()["access_token"]
        headers = {"Authorization": f"Bearer {access_token}"}

        r = client.get("/api/v1/auth/me", headers=headers)
        _expect(r.status_code, {200}, "/api/v1/auth/me")
        print("[ok] me")

        # Outfit/search endpoints
        r = client.get("/api/v1/outfits/feed?page=1&size=5")
        _expect(r.status_code, {200}, "/api/v1/outfits/feed")
        print("[ok] outfit feed")

        r = client.get("/api/v1/outfits/today", params={"city": "Moscow"}, headers=headers)
        _expect(r.status_code, {200, 404, 502}, "/api/v1/outfits/today")
        print(f"[ok] outfit today ({r.status_code})")

        r = client.get("/api/v1/marketplace/search", params={"q": "куртка", "page": 1, "size": 5})
        _expect(r.status_code, {200}, "/api/v1/marketplace/search")
        print("[ok] marketplace search")

        feed = client.get("/api/v1/outfits/feed?page=1&size=1").json()
        outfits = feed.get("outfits", [])
        if outfits:
            outfit_id = outfits[0]["id"]
            r = client.get(f"/api/v1/marketplace/match-outfit/{outfit_id}", params={"limit": 5})
            _expect(r.status_code, {200, 404}, "/api/v1/marketplace/match-outfit/{id}")
            print(f"[ok] match outfit ({r.status_code})")

        r = client.get("/api/v1/ai/models")
        _expect(r.status_code, {200}, "/api/v1/ai/models")
        print("[ok] ai model catalog")

        # Ingestion API readiness
        r = client.get("/api/v1/ingestion/status")
        _expect(r.status_code, {200}, "/api/v1/ingestion/status")
        print("[ok] ingestion status")

        r = client.get("/api/v1/ingestion/metrics")
        _expect(r.status_code, {200}, "/api/v1/ingestion/metrics")
        print("[ok] ingestion metrics")

        r = client.get("/api/v1/ingestion/runs")
        _expect(r.status_code, {200}, "/api/v1/ingestion/runs")
        print("[ok] ingestion runs")

        r = client.get("/api/v1/ingestion/profiles")
        _expect(r.status_code, {200}, "/api/v1/ingestion/profiles")
        print("[ok] ingestion profiles")

        r = client.get("/api/v1/ingestion/quality-summary")
        _expect(r.status_code, {200}, "/api/v1/ingestion/quality-summary")
        print("[ok] ingestion quality summary")

        r = client.get("/api/v1/ingestion/trends/daily", params={"days": 14})
        _expect(r.status_code, {200}, "/api/v1/ingestion/trends/daily")
        print("[ok] ingestion daily trends")

        r = client.get("/api/v1/ingestion/mvp/recommendations")
        _expect(r.status_code, {200}, "/api/v1/ingestion/mvp/recommendations")
        print("[ok] ingestion mvp recommendations")

        r = client.get("/api/v1/ingestion/runs/db", params={"days": 30, "limit": 50})
        _expect(r.status_code, {200}, "/api/v1/ingestion/runs/db")
        print("[ok] ingestion db runs")

        r = client.get("/api/v1/ingestion/coverage-gaps", params={"days": 14, "min_coverage_ratio": 0.2})
        _expect(r.status_code, {200}, "/api/v1/ingestion/coverage-gaps")
        print("[ok] ingestion coverage gaps")

        r = client.get("/api/v1/ingestion/events/db", params={"days": 14, "limit": 50})
        _expect(r.status_code, {200}, "/api/v1/ingestion/events/db")
        print("[ok] ingestion db events")

        r = client.get("/api/v1/ingestion/retry-policies")
        _expect(r.status_code, {200}, "/api/v1/ingestion/retry-policies")
        print("[ok] ingestion retry policies")

        r = client.get("/api/v1/ingestion/alerts", params={"days": 14})
        _expect(r.status_code, {200}, "/api/v1/ingestion/alerts")
        print("[ok] ingestion alerts")

        r = client.get("/api/v1/ingestion/charts/config")
        _expect(r.status_code, {200}, "/api/v1/ingestion/charts/config")
        print("[ok] ingestion charts config")

        r = client.get("/api/v1/ingestion/phase1/config")
        _expect(r.status_code, {200}, "/api/v1/ingestion/phase1/config")
        print("[ok] ingestion phase1 config")

        r = client.get("/api/v1/ingestion/dead-letter", params={"limit": 50})
        _expect(r.status_code, {200}, "/api/v1/ingestion/dead-letter")
        print("[ok] ingestion dead-letter")

        r = client.get("/api/v1/ingestion/circuit-breaker/status")
        _expect(r.status_code, {200}, "/api/v1/ingestion/circuit-breaker/status")
        print("[ok] ingestion circuit-breaker status")

        # Queue lightweight tasks (if celery/redis are up, should return task IDs)
        r = client.post(
            "/api/v1/ingestion/price-update/start",
            params={"async_mode": True},
            headers=admin_headers,
        )
        _expect(r.status_code, {200, 503, 401}, "/api/v1/ingestion/price-update/start")
        print(f"[ok] ingestion price-update enqueue ({r.status_code})")
        if r.status_code == 401 and not admin_headers:
            print("[warn] protected ingestion endpoint requires X-Ingestion-Admin-Token")
        if r.status_code == 200:
            task_id = (r.json().get("task_ids") or [None])[0]
            if task_id:
                r_single = client.get("/api/v1/ingestion/tasks/status", params={"task_id": task_id})
                _expect(r_single.status_code, {200}, "/api/v1/ingestion/tasks/status")
                print("[ok] ingestion task status single")

                r_bulk = client.post("/api/v1/ingestion/tasks/status/bulk", json=[task_id])
                _expect(r_bulk.status_code, {200}, "/api/v1/ingestion/tasks/status/bulk")
                print("[ok] ingestion task status bulk")

        # Short pause to avoid immediate teardown after queueing in local testing
        time.sleep(0.2)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--admin-token", default="")
    args = parser.parse_args()

    try:
        run_smoke(args.base_url.rstrip("/"), admin_token=args.admin_token)
    except Exception as exc:
        print(f"[fail] smoke test failed: {exc}")
        return 1

    print("[ok] smoke test passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
