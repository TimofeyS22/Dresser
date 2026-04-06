import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_compliance_checklist_endpoint(client: AsyncClient):
    response = await client.get("/api/v1/compliance/checklist")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "checklist" in data
    assert "right_to_delete" in data["checklist"]


@pytest.mark.asyncio
async def test_compliance_retention_run_dry(client: AsyncClient):
    response = await client.post(
        "/api/v1/compliance/retention/run",
        params={"dry_run": "true", "retention_days": 30},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["dry_run"] is True
    assert data["retention_days"] == 30
    assert "affected_rows" in data
