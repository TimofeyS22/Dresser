# Dresser Production TODO

Цель: довести проект до реального production запуска (парсеры + OSS модели + backend).

## 0) Блокеры запуска (сейчас)

- [x] Формализовать automated iOS smoke-контур (integration test + ключевые UI anchors + команды запуска).
- [x] Прогнать ручной QA UI на iOS и закрыть critical баги.
- [ ] Довести mobile real-data parity: auth + wardrobe/products endpoints без fallback mock в приложении.
- [x] Включить стабильный запуск backend+celery через Docker profile без ручных шагов (`make up-prod-ready` + docker-compose services app/celery_worker/celery_beat).
- [x] Подготовить `.env.prod` шаблон с безопасными дефолтами.

## 1) Парсеры и ingestion reliability

- [x] Controlled ingestion profiles (`dev/stage/prod`) + лимиты.
- [x] Retry/backoff policy per marketplace.
- [x] Category-level error budget.
- [x] Quality/coverage summary и daily trends.
- [x] Dead-letter queue для failed категорий.
- [x] Replay endpoint для точечного перезапуска failed категорий.
- [x] Source-level circuit breaker (auto-pause при частых 403/5xx).
- [x] Circuit-breaker status/reset API.
- [x] Idempotency keys для задач ingestion (защита от дублей task-ов).
- [x] DLQ replay policy: batch size + offset для безопасного дозапуска.
- [x] Персистентный audit trail ingestion событий в БД.

## 2) Data quality и catalog readiness

- [x] Product quality gate (name/image/price/deep_link).
- [x] Расширить quality score (brand confidence, image availability, duplicates).
- [x] Нормализация брендов/категорий (aliases + category inference).
- [x] Dedupe strategy v2 (fuzzy matching + brand aliases).
- [x] Контроль freshness (SLA по обновлению цен и стока).

## 3) Backend production hardening

- [x] Readiness/health checks.
- [x] Task status API (single + bulk).
- [x] Rate limiting с реальным quota storage (Redis token bucket).
- [x] JWT rotation/blacklist + защита refresh flow.
- [x] Structured logging (JSON), trace-id, request-id (API + Celery tasks, с propagation через headers).
- [x] Метрики Prometheus + дашборд Grafana (docker-compose services + scrape config + provisioned starter dashboard).
- [x] Sentry/alerting integration (optional Sentry DSN + API/Celery hooks + Prometheus alerts).
- [x] Backup/restore runbook (Postgres/Redis/Qdrant/MinIO).
- [x] DB migrations CI check + rollback rehearsal (GitHub Actions job with Postgres service).
- [x] CI pipeline: lint + tests + smoke + image build (GitHub Actions + docker smoke stage).

## 4) OSS модели (stylist/ranking/embeddings)

- [x] Провайдер-агностичный AI client (`AI_PROVIDER`, `AI_MODEL`, `AI_API_URL`).
- [x] Поднять self-hosted inference gateway (vLLM/OpenAI-compatible).
- [x] Модельный роутинг: cheap/default/high-quality tiers.
- [x] Prompt/version registry для outfit generation и chat.
- [x] Offline evaluation set (human-rated outfits).
- [x] Ranking model v1 на событиях `save/click/open`.
- [x] Drift мониторинг эмбеддингов и retrain schedule.

## 5) Security/operations

- [x] Secrets management (поддержка `*_FILE`, не через plain `.env` на prod).
- [x] RBAC/guardrails для admin ingestion endpoints (token-gated mutating ingestion API).
- [x] Action allowlist для чувствительных endpoints (replay/reset/pipeline start защищены admin guard dependency).
- [x] API abuse protection (rate-limit tiers + trusted proxy strategy + Nginx/WAF draft + backend guards).
- [x] Compliance checklist (PII retention, right-to-delete).

## 6) Release readiness

- [x] “One command” bootstrap/runbook (`make up-prod-ready`).
- [x] Load test сценарии (read-heavy + ingestion-heavy).
- [x] SLO baseline + alerts rules + monitoring runbook (Prometheus alert rules and incident checklist).
- [x] Go-live checklist и rollback checklist.

---

## Старт работ (уже начато)

- Внедрен и проверен core reliability стек: profiles/retry/backoff/error budgets/quality gate.
- Реализованы dead-letter + replay + circuit breaker + task status.
- Включены базовые admin guardrails и rate limit на mutating ingestion endpoints.
- Поднят automated iOS smoke-контур для launch blocker (onboarding + main tabs).
- Закрыт iOS launch blocker: automated smoke стабильно проходит на iOS simulator.
- Следующий активный шаг: **Mobile real-data parity (закрыть 401/404 для wardrobe/products и убрать fallback-зависимость)**.
