# Dresser Monitoring Runbook

## SLO Baseline

- Availability SLO: `>= 99.5%` monthly for public API.
- Latency SLO: average API latency `< 1.0s` (5m window).
- Error budget: 5xx ratio `< 5%` (5m window).
- Ingestion activity: at least one ingestion API call every 24h.

## Alerts (Prometheus)

Defined in `monitoring/prometheus/alerts.yml`:

- `DresserApiHigh5xxRate` (critical)
- `DresserApiHighLatency` (warning)
- `DresserApiNoTraffic` (warning)
- `DresserIngestionNoActivity24h` (warning)

## First Response Checklist

1. Check API and dependencies:
   - `curl http://127.0.0.1:8000/health`
   - `curl http://127.0.0.1:8000/health/ready`
2. Check service states:
   - `docker compose ps`
3. Check logs:
   - `docker compose logs --tail=200 app`
   - `docker compose logs --tail=200 celery_worker`
   - `docker compose logs --tail=200 prometheus`
4. Verify metrics endpoint:
   - `python3 scripts/metrics_check.py --url http://127.0.0.1:8000/metrics`
5. Confirm dashboard data in Grafana:
   - `http://localhost:3000` → folder `Dresser` → `Dresser Backend Overview`.

## Common Recovery Actions

- Restart API only:
  - `docker compose restart app`
- Restart workers:
  - `make restart-workers`
- Restart monitoring:
  - `make up-monitoring`
- Reload Prometheus rules after config update:
  - `make monitoring-reload`

## Escalation

- If issue persists > 30 minutes:
  - freeze ingestion mutating operations,
  - capture logs and current alert states,
  - create incident note with timeline + impacted endpoints.
