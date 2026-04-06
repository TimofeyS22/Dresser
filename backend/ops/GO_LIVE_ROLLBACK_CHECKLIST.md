# Go-live and Rollback Checklist

Цель: безопасный релиз backend в production с контролируемым откатом.

---

## Go-live Checklist

- [ ] **Config freeze**
  - [ ] Подготовлен production `.env` (или secrets manager), без plain secrets.
  - [ ] Проверены `ALLOWED_HOSTS`, `TRUSTED_PROXY_CIDRS`, `RATE_LIMIT_*`, `SENTRY_*`.
  - [ ] Включены `INGESTION_ADMIN_TOKEN` и `COMPLIANCE_ADMIN_TOKEN`.
- [ ] **Data and migrations**
  - [ ] Выполнен `alembic upgrade head` на production.
  - [ ] Проверена backward-совместимость API для мобильного клиента.
  - [ ] Проверены индексы на основных таблицах (`ingestion_runs`, `ingestion_events`, `ai_*`).
- [ ] **Services and health**
  - [ ] `make up-prod-ready` (или production аналог) выполнен без ошибок.
  - [ ] `/health` -> `200`, `/health/ready` -> `200` (или ожидаемый degraded с documented причиной).
  - [ ] Celery worker/beat активны, задачи ingestion создаются и завершаются.
- [ ] **Observability**
  - [ ] Prometheus scrape активен (`/metrics` доступен).
  - [ ] Grafana dashboard загружен и показывает трафик/латентность/ошибки.
  - [ ] Sentry получает тестовую ошибку из API/Celery.
  - [ ] Alert rules загружены и не в `error` state.
- [ ] **Reliability and security**
  - [ ] Smoke API (`make smoke` / `make smoke-docker`) зеленый.
  - [ ] Load test (`make loadtest-report`) зеленый по threshold-ам.
  - [ ] Проверены rate-limit tiers и блокировки abuse паттернов.
  - [ ] Проверены `logout`, `logout-all`, refresh-rotation сценарии.
- [ ] **Data safety**
  - [ ] Выполнен свежий backup PostgreSQL/Redis/Qdrant/MinIO.
  - [ ] Проверен restore на staging по `BACKUP_RESTORE_RUNBOOK.md`.
- [ ] **Final release gate**
  - [ ] Назначен on-call на окно релиза.
  - [ ] Подготовлен rollback план (см. ниже).
  - [ ] Зафиксирован релизный тег и changelog.

---

## Rollback Checklist

- [ ] **Trigger conditions** (любой пункт):
  - [ ] 5xx spike выше SLO > 10 минут.
  - [ ] Ошибки авторизации/refresh flow > baseline в 2x+.
  - [ ] Критичные ingestion regressions (массовый fail задач/данных).
- [ ] **Immediate mitigation**
  - [ ] Включить degraded mode: остановить mutating ingestion endpoints (операционно).
  - [ ] Снизить входящий трафик (edge rules/rate limits).
  - [ ] Уведомить on-call и зафиксировать incident timestamp.
- [ ] **App rollback**
  - [ ] Переключить deployment на предыдущий стабильный image tag.
  - [ ] Перезапустить API + workers.
  - [ ] Проверить `/health`, `/health/ready`, smoke endpoints.
- [ ] **DB rollback policy**
  - [ ] Если миграции backward-compatible: оставить схему, откатить только код.
  - [ ] Если несовместимость критична: выполнить `alembic downgrade -1` только по утверждённому плану.
  - [ ] Проверить корректность данных после отката.
- [ ] **Validation after rollback**
  - [ ] `make smoke-docker` успешен.
  - [ ] Alert storm остановлен, latency/error-rate вернулись к baseline.
  - [ ] Проверены ключевые сценарии auth/outfits/search/ingestion status.
- [ ] **Post-incident**
  - [ ] Собрать timeline (что, когда, почему).
  - [ ] Создать action items с владельцами и сроками.
  - [ ] Обновить runbook/checklist на основе инцидента.
