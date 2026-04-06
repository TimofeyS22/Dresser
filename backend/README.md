# Dresser Backend

Backend API для мобильного приложения Dresser — AI-стилист и поиск на маркетплейсах.

---

## Локальный запуск

### 1. Зависимости

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Переменные окружения

```bash
cp .env.example .env
# Отредактируйте .env
```

### 3. Запуск без Docker

Убедитесь, что PostgreSQL, Redis, Qdrant и MinIO запущены локально (или через Docker):

```bash
docker-compose up -d postgres redis qdrant minio
```

Затем:

```bash
alembic upgrade head
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

API: [http://localhost:8000](http://localhost:8000)

---

## Docker

### Полный стек

```bash
docker-compose up -d
```

Поднимает: PostgreSQL 16, Redis 7, Qdrant, MinIO, API, Celery worker, Celery beat.

Мониторинг (в этом же compose):
- Prometheus: [http://localhost:9090](http://localhost:9090)
- Grafana: [http://localhost:3000](http://localhost:3000) (`admin` / `admin`)

### Только инфраструктура

```bash
docker-compose up -d postgres redis qdrant minio
```

### One-command bootstrap (рекомендуется)

```bash
make up-prod-ready
```

Эта команда поднимает весь стек и автоматически применяет миграции.

### Environment doctor (быстрая диагностика)

```bash
make doctor
```

Проверяет доступность Docker daemon, состояние `docker compose` сервисов и API health.
Если увидите `Cannot connect to the Docker daemon`, запустите Docker Desktop:

```bash
open -a Docker
```

Если периодически нет DNS/интернета до Docker Hub, перезапускайте workers без rebuild:

```bash
make restart-workers
```

А rebuild делайте отдельно только когда нужен:

```bash
make rebuild-workers
```

Важно: `make restart-workers` поднимает только Celery worker/beat.  
Для API используйте:

```bash
make up-app
# или полный стек:
make up-prod-ready
```

Для мониторинга:

```bash
make up-monitoring
make monitoring-doctor
make monitoring-reload
make logs-prom
make logs-grafana
```

Для self-hosted LLM gateway (OpenAI-compatible, Ollama CPU-friendly):

```bash
make up-ai
make ai-pull-model MODEL=qwen2.5:7b
make logs-ai
```

По умолчанию gateway поднимается как docker compose profile `ai` на `http://localhost:8001/v1`.

Для edge gateway (Nginx + WAF draft):

```bash
make up-edge
make logs-edge
```

Nginx слушает `http://localhost:8080` и проксирует в `app:8000`.

`make monitoring-reload` выполняет retry, чтобы не падать на кратковременном startup race Prometheus.

Файлы мониторинга:
- Prometheus scrape config: `monitoring/prometheus/prometheus.yml`
- Prometheus alerts: `monitoring/prometheus/alerts.yml`
- Grafana dashboard: `monitoring/grafana/dashboards/dresser-overview.json`
- Incident runbook: `monitoring/RUNBOOK.md`
- Go-live/rollback checklist: `ops/GO_LIVE_ROLLBACK_CHECKLIST.md`

`celery_worker`/`celery_beat` intentionally run without Docker healthcheck (disabled), because app-style `/health` check is not applicable to Celery processes.

---

## Миграции (Alembic)

```bash
# Применить миграции
alembic upgrade head

# Создать новую миграцию
alembic revision --autogenerate -m "описание"

# Откатить одну миграцию
alembic downgrade -1
```

---

## Тесты

```bash
pytest
# или
pytest -v
pytest tests/ -k "test_auth"
```

Локальные CI-этапы (как в GitHub Actions):

```bash
make ci-lint
make ci-test
# миграции:
alembic upgrade head
alembic downgrade -1
alembic upgrade head
# smoke в docker:
make up-prod-ready
make smoke-docker
# короткий loadtest smoke с SLO asserts:
make ci-loadtest-smoke
# сборка image:
make ci-image-build
```

`make ci-lint` / `make ci-test` автоматически используют локальный virtualenv `.venv-ci` (совместимо с macOS PEP668).

Экспорт датасета для ranking/model training:

```bash
make build-training-dataset
# или с параметрами:
DAYS=60 OUT_DIR=artifacts/training/v2 make build-training-dataset
```

Скрипт сохранит:
- `ranking_events_raw.jsonl` (сырые event-логи),
- `ranking_training_dataset.{jsonl,csv}` (агрегированные признаки + target score),
- `eval_ratings_dataset.{jsonl,csv}` (offline human ratings),
- `dataset_manifest.json` (сводка и counts).

Smoke API (быстрая проверка интеграции):

```bash
python scripts/smoke_api.py --base-url http://127.0.0.1:8000
# если включен INGESTION_ADMIN_TOKEN:
python scripts/smoke_api.py --base-url http://127.0.0.1:8000 --admin-token "<your-token>"
# через Makefile:
make smoke
```

Проверка метрик без `rg`:

```bash
make metrics-check
# или напрямую:
python3 scripts/metrics_check.py --url http://127.0.0.1:8000/metrics
```

`metrics_mode=FULL` означает, что Prometheus client активен и business metrics экспортируются.  
`metrics_mode=FALLBACK` означает, что API жив, но контейнер запущен без `prometheus_client` (нужен rebuild app image при доступной сети).

Нагрузочные профили `k6` (SLO asserts):

```bash
# read-heavy профиль
make loadtest-read

# ingestion-heavy профиль
make loadtest-ingestion

# one-shot: оба профиля подряд
make loadtest-all

# one-shot + consolidated PASS/FAIL report
make loadtest-report
```

Переменные, которые можно переопределить:

```bash
BASE_URL=http://127.0.0.1:8000 READ_VUS=6 READ_DURATION=3m READ_SLEEP_SECONDS=0.7 make loadtest-read
BASE_URL=http://127.0.0.1:8000 INGESTION_VUS=2 INGESTION_DURATION=3m INGESTION_SLEEP_SECONDS=2.0 make loadtest-ingestion
```

Скрипты: `loadtest/k6/read_heavy.js`, `loadtest/k6/ingestion_heavy.js`.
Артефакты:
- `loadtest/results/read_summary.json`
- `loadtest/results/ingestion_summary.json`
- `loadtest/results/report.md` (human-readable summary)
- `loadtest/results/report.json` (machine-readable summary)

По умолчанию профили настроены в **quota-safe** режим, чтобы SLO-порог проходил при включенном backend rate-limit.

Если включен `TrustedHostMiddleware`, используйте `HOST_HEADER` (по умолчанию уже `localhost`):

```bash
BASE_URL=http://host.docker.internal:8000 HOST_HEADER=localhost make loadtest-all
```

---

## Observability и rate limiting

- Глобальный Redis token-bucket rate limit включается через:
  - `RATE_LIMIT_ENABLED=true`
  - `RATE_LIMIT_TIER_*` (tier-based quotas)
  - `RATE_LIMIT_PATH_TIERS` (path prefix -> tier mapping)
  - `RATE_LIMIT_REDIS_PREFIX`
  - `RATE_LIMIT_EXCLUDE_PATHS`
- Trusted proxy strategy:
  - `TRUSTED_PROXY_CIDRS`
  - `REAL_IP_HEADER` (обычно `x-forwarded-for`)
- Abuse guards:
  - `ABUSE_BLOCKED_UA_SUBSTRINGS`
  - `ABUSE_BLOCK_PATH_PATTERNS`
- На каждый ответ добавляются заголовки:
  - `X-Request-Id`
  - `X-Trace-Id`
  - `X-RateLimit-Limit`
  - `X-RateLimit-Remaining`
  - `X-RateLimit-Tier`
- В логах API пишутся события `request_started`, `request_finished`, `rate_limited` с `request_id/trace_id`.
- `request_id/trace_id` автоматически прокидываются в Celery headers для ingestion задач.
- Для Prometheus scrape добавлен endpoint `GET /metrics`.
- Sentry integration (API + Celery) включается через `SENTRY_DSN`.
- Scrape config: `monitoring/prometheus/prometheus.yml`.
- Grafana provisioning:
  - datasource: `monitoring/grafana/provisioning/datasources/prometheus.yml`
  - dashboards provider: `monitoring/grafana/provisioning/dashboards/dashboards.yml`
  - стартовый dashboard: `monitoring/grafana/dashboards/dresser-overview.json`

Проверка в терминале:

```bash
# 1) Поднять backend и worker
docker compose up -d app redis celery_worker

# 2) Сгенерировать request/trace id и сделать вызов
RID="req-$(date +%s)"
TID="trace-$(date +%s)"
curl -i http://127.0.0.1:8000/health -H "X-Request-Id: $RID" -H "X-Trace-Id: $TID"

# 3) Запустить ingestion task с теми же id
curl -i -X POST "http://127.0.0.1:8000/api/v1/ingestion/marketplace/start" \
  -H "Content-Type: application/json" \
  -H "X-Request-Id: $RID" \
  -H "X-Trace-Id: $TID" \
  -H "X-Ingestion-Admin-Token: <your-admin-token>" \
  -d '{"marketplace":"wildberries","profile":"dev","categories":["dresses"],"async_mode":true}'

# 4) Убедиться в worker логах, что есть тот же request_id/trace_id
```

---

## API Endpoints

| Метод | Endpoint | Описание |
|-------|----------|----------|
| GET | `/health` | Базовая проверка API |
| GET | `/health/ready` | Проверка зависимостей (DB/Redis/Qdrant/S3) |
| **Auth** | | |
| POST | `/api/v1/auth/register` | Регистрация |
| POST | `/api/v1/auth/login` | Вход |
| POST | `/api/v1/auth/refresh` | Обновление токена |
| POST | `/api/v1/auth/logout` | Logout текущего refresh-токена (revocation) |
| POST | `/api/v1/auth/logout-all` | Инвалидация всех refresh-сессий пользователя |
| GET | `/api/v1/auth/me` | Текущий пользователь |
| DELETE | `/api/v1/auth/me` | Right-to-delete: удалить аккаунт и пользовательские данные |
| **Outfits** | | |
| GET | `/api/v1/outfits/today` | Образ на сегодня |
| GET | `/api/v1/outfits/feed` | Лента образов |
| GET | `/api/v1/outfits/{id}` | Детали образа |
| POST | `/api/v1/outfits/{id}/save` | Сохранить образ |
| POST | `/api/v1/outfits/generate` | Сгенерировать образ |
| GET | `/api/v1/outfits/compose/sources` | Каталог источников для сборки образов (Pinterest + fashion knowledge datasets) |
| POST | `/api/v1/outfits/compose` | Гибридная сборка образа: ranking candidates по user/weather/body-type + knowledge priors |
| **Weather** | | |
| GET | `/api/v1/weather` | Погода по координатам |
| **Marketplace** | | |
| POST | `/api/v1/marketplace/similar` | Поиск похожих товаров |
| GET | `/api/v1/marketplace/search` | Поиск по тексту |
| GET | `/api/v1/marketplace/match-outfit/{id}` | Матчинг товаров под конкретный образ |
| GET | `/api/v1/products/{id}/price-history` | История цен |
| **Ingestion / Scrapers** | | |
| GET | `/api/v1/ingestion/status` | Статус ingestion пайплайнов |
| GET | `/api/v1/ingestion/metrics` | Метрики ingestion (объекты, ошибки, длительности) |
| GET | `/api/v1/ingestion/runs` | История запусков ingestion по источникам |
| GET | `/api/v1/ingestion/profiles` | Доступные ingestion-профили (`dev/stage/prod`) и whitelist брендов |
| GET | `/api/v1/ingestion/quality-summary` | Сводка quality/coverage по маркетплейсам |
| GET | `/api/v1/ingestion/quality/wb` | Quality-control WB атрибутов (цвет/материал/посадка/паттерн/длина/рукав) |
| GET | `/api/v1/ingestion/freshness` | Freshness/SLA по ценам и стоку (`sla_hours`, stale items per source) |
| GET | `/api/v1/ingestion/trends/daily` | Daily-тренды quality/coverage из БД (`ingestion_runs`) |
| GET | `/api/v1/ingestion/mvp/recommendations` | Рекомендации профиля `dev/stage` по эвристике качества за 7 дней |
| GET | `/api/v1/ingestion/runs/db` | История ingestion run-ов из БД с фильтрами (source/profile/state/days) |
| GET | `/api/v1/ingestion/events/db` | Audit trail ingestion-событий из БД (run/category/circuit-breaker) |
| GET | `/api/v1/ingestion/coverage-gaps` | Проблемные категории с низким coverage и статистикой ошибок |
| GET | `/api/v1/ingestion/retry-policies` | Retry/backoff policy по каждому marketplace |
| GET | `/api/v1/ingestion/alerts` | Алерты при просадке coverage/quality N дней подряд |
| GET | `/api/v1/ingestion/charts/config` | Frontend-ready конфиг графиков (series/colors/thresholds/legend) |
| GET | `/api/v1/ingestion/phase1/config` | Конфиг контролей Phase 1 (profiles/retry/alerts defaults) |
| GET | `/api/v1/ingestion/dead-letter` | Dead-letter список упавших категорий ingestion |
| GET | `/api/v1/ingestion/circuit-breaker/status` | Состояние circuit breaker по источникам |
| GET | `/api/v1/ingestion/tasks/status` | Статус Celery task по `task_id` (queued/running/success/fail) |
| POST | `/api/v1/ingestion/tasks/status/bulk` | Статусы для массива task IDs |
| POST | `/api/v1/ingestion/dead-letter/replay` | Точечный replay упавших категорий (sync/async) |
| POST | `/api/v1/ingestion/circuit-breaker/reset` | Ручной reset circuit breaker по source |
| POST | `/api/v1/ingestion/pinterest/start` | Запуск Pinterest ingestion |
| POST | `/api/v1/ingestion/marketplace/start` | Запуск ingestion маркетплейса |
| POST | `/api/v1/ingestion/marketplace/wb/stable-cycle/start` | Запуск стабильного WB ingestion цикла по расписанию/вручную |
| POST | `/api/v1/ingestion/marketplace/wb/daytime-probe/start` | Легкий дневной WB run (меньше категорий/лимитов, safer anti-bot) |
| POST | `/api/v1/ingestion/marketplace/wb/night-deep-run/start` | Ночной deep-run WB + авто-цепочка (quality gate -> dataset -> drift -> ranking snapshot) |
| GET | `/api/v1/ingestion/marketplace/wb/night-deep-run/report/latest` | Последний night-run отчёт со статусом post-run шагов |
| POST | `/api/v1/ingestion/marketplace/wb/night-orchestrator/start` | Единый night orchestrator (WB deep-run -> knowledge ingest -> checks -> consolidated report) |
| GET | `/api/v1/ingestion/marketplace/wb/night-orchestrator/status` | Текущий state machine оркестратора + last task id + SLA таймер |
| GET | `/api/v1/ingestion/marketplace/wb/night-orchestrator/report/latest` | Последний единый consolidated night report |
| GET | `/api/v1/ingestion/marketplace/wb/night-ops/status` | Агрегированный night-операционный статус (`include_history_days=0..90`): last run + gate + post-run errors + retry state + timeline + kpis + health |
| GET | `/api/v1/ingestion/outfits/knowledge/status` | Статус knowledge corpora (samples/quality/by-source + last run) для `/outfits/compose` |
| POST | `/api/v1/ingestion/outfits/knowledge/refresh/start` | Batch import knowledge corpora (Pinterest + curated metadata JSON) |
| POST | `/api/v1/ingestion/marketplace/wb/night-deep-run/postrun/retry` | Retry только failed шагов post-run (dataset/drift/ranking) |
| POST | `/api/v1/ingestion/marketplace/mvp/start` | MVP preset: one-click popular brands + `dev/stage` |
| POST | `/api/v1/ingestion/marketplace/mvp/auto-start` | Авто-выбор `dev/stage` по `/mvp/recommendations` и запуск |
| POST | `/api/v1/ingestion/pipeline/start` | Полный ingestion pipeline |
| POST | `/api/v1/ingestion/price-update/start` | Обновление цен |
| POST | `/api/v1/ingestion/quality/wb/backfill` | Backfill WB-атрибутов для уже сохраненных товаров |
| **AI** | | |
| GET | `/api/v1/ai/models` | Активная модель + каталог рекомендуемых OSS-моделей |
| GET | `/api/v1/ai/routing/resolve` | Разрешение модели по `task`/`tier` (cheap/default/high_quality) |
| GET | `/api/v1/ai/prompts` | Prompt registry: активные и доступные версии prompt-ов |
| GET | `/api/v1/ai/prompts/resolve` | Получить prompt template по `task` и optional `version` |
| POST | `/api/v1/ai/eval/ratings` | Сохранить human rating (offline eval set) |
| GET | `/api/v1/ai/eval/metrics` | Агрегированные метрики качества по `task/prompt_version/model` |
| POST | `/api/v1/ai/ranking/events` | Сохранить ranking-событие (`open/click/save`) |
| GET | `/api/v1/ai/ranking/top` | Top сущности по ranking score (weights: save=3, click=2, open=1) |
| POST | `/api/v1/ai/embeddings/drift/snapshot` | Снять snapshot embedding-метрик по коллекции |
| GET | `/api/v1/ai/embeddings/drift/status` | Drift status + deltas + alerts по baseline window |
| **Compliance** | | |
| GET | `/api/v1/compliance/checklist` | Технический compliance-checklist (PII retention + right-to-delete) |
| POST | `/api/v1/compliance/retention/run` | Dry-run/execute retention cleanup для аналитических таблиц |

---

## Переменные окружения

| Переменная | Описание | Пример |
|------------|----------|--------|
| `DATABASE_URL` | PostgreSQL (asyncpg) | `postgresql+asyncpg://user:pass@host:5432/db` |
| `REDIS_URL` | Redis | `redis://localhost:6379/0` |
| `JWT_SECRET` | Секрет JWT | Случайная строка |
| `JWT_ALGORITHM` | Алгоритм JWT | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Время жизни access-токена | `30` |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Время жизни refresh-токена | `30` |
| `REFRESH_TOKEN_ROTATION_ENABLED` | Включить одноразовый refresh token (rotation + revoke old jti) | `true` |
| `REFRESH_TOKEN_BLACKLIST_PREFIX` | Redis prefix для blacklist refresh `jti` | `dresser:auth:refresh:blacklist` |
| `REFRESH_TOKEN_REVOKE_BEFORE_PREFIX` | Redis prefix для revoke-all timestamp по пользователю | `dresser:auth:refresh:revoke_before` |
| `WEATHER_API_KEY` | OpenWeatherMap API key | — |
| `QDRANT_HOST` | Хост Qdrant | `localhost` |
| `QDRANT_PORT` | Порт Qdrant | `6333` |
| `S3_ENDPOINT` | MinIO/S3 endpoint | `http://localhost:9000` |
| `S3_ACCESS_KEY` | S3 access key | `minioadmin` |
| `S3_SECRET_KEY` | S3 secret key | `minioadmin` |
| `S3_BUCKET` | Имя бакета | `dresser` |
| `GIGACHAT_API_KEY` | GigaChat API key | — |
| `GIGACHAT_API_URL` | GigaChat API URL | `https://gigachat.devices.sberbank.ru/api/v1` |
| `AI_PROVIDER` | Логический провайдер (`gigachat`, `openai_compatible`) | `gigachat` |
| `AI_API_KEY` | API key для OpenAI-compatible backend | — |
| `AI_API_URL` | Base URL OpenAI-compatible backend | `http://localhost:11434/v1` |
| `AI_MODEL` | Имя модели для outfit/chat генерации | `GigaChat` / `qwen2.5-7b-instruct` |
| `AI_GATEWAY_ENABLED` | Флаг использования self-hosted gateway | `false` / `true` |
| `AI_GATEWAY_MODEL` | Модель для Ollama gateway (`make ai-pull-model`) | `qwen2.5:7b` |
| `AI_TIER_CHEAP_MODEL` | Модель для cheap-tier | `mistral-7b-instruct` |
| `AI_TIER_DEFAULT_MODEL` | Модель для default-tier | `qwen2.5-7b-instruct` |
| `AI_TIER_HIGH_QUALITY_MODEL` | Модель для high_quality-tier | `llama-3.1-8b-instruct` |
| `AI_ROUTING_DEFAULT_TIER` | Tier по умолчанию | `default` |
| `AI_TASK_OUTFIT_TIER` | Tier для генерации образов | `high_quality` |
| `AI_TASK_STYLIST_CHAT_TIER` | Tier для чата стилиста | `default` |
| `AI_PROMPT_OUTFIT_VERSION` | Активная версия prompt для outfit generation | `v1` / `v2` |
| `AI_PROMPT_STYLIST_CHAT_VERSION` | Активная версия prompt для stylist chat | `v1` / `v2` |
| `EMBEDDING_DRIFT_DEFAULT_SAMPLE_LIMIT` | Размер выборки в snapshot | `400` |
| `EMBEDDING_DRIFT_BASELINE_DAYS` | Окно baseline в днях | `14` |
| `EMBEDDING_DRIFT_MIN_SAMPLE_SIZE` | Минимально рекомендуемый sample size | `100` |
| `EMBEDDING_DRIFT_MAX_MEAN_NORM_DELTA_PCT` | Порог drift по mean norm | `0.15` |
| `EMBEDDING_DRIFT_MAX_STD_NORM_DELTA_PCT` | Порог drift по std norm | `0.25` |
| `EMBEDDING_DRIFT_MAX_MEAN_ABS_DELTA_PCT` | Порог drift по mean abs value | `0.20` |
| `RATE_LIMIT_PATH_TIERS` | Prefix-to-tier mapping для token bucket | `/api/v1/auth/=auth,...` |
| `TRUSTED_PROXY_CIDRS` | Trusted ingress/CDN CIDRs для real IP | `127.0.0.1/32,::1/128` |
| `REAL_IP_HEADER` | Header с цепочкой real IP | `x-forwarded-for` |
| `ABUSE_BLOCKED_UA_SUBSTRINGS` | UA сигнатуры для блокировки | `sqlmap,nikto,...` |
| `ABUSE_BLOCK_PATH_PATTERNS` | Path/query паттерны для блокировки | `../,%2e%2e,...` |
| `ALLOWED_HOSTS` | Allowed Host headers (TrustedHostMiddleware) | `localhost,127.0.0.1` |
| `PII_RETENTION_DAYS` | Политика хранения PII (policy value) | `365` |
| `ANALYTICS_RETENTION_DAYS` | Retention window для analytics/audit cleanup | `180` |
| `COMPLIANCE_ADMIN_TOKEN` | Токен для запуска retention cleanup endpoint | `<token>` |
| `QDRANT_PRODUCT_COLLECTION` | Коллекция векторов товаров | `product_embeddings` |
| `QDRANT_OUTFIT_COLLECTION` | Коллекция векторов образов | `outfit_embeddings` |
| `SENTRY_DSN` | Sentry DSN (optional) | `https://...` |
| `SENTRY_ENVIRONMENT` | Sentry environment tag | `local` / `production` |
| `SENTRY_TRACES_SAMPLE_RATE` | Tracing sample rate | `0.0`..`1.0` |

---

## Operations

- Monitoring runbook: `monitoring/RUNBOOK.md`
- Backup/restore runbook: `ops/BACKUP_RESTORE_RUNBOOK.md`

### Secrets management (prod)

Backend поддерживает `*_FILE` переменные (формат Docker/K8s secrets).  
Если указан путь `..._FILE`, значение читается из файла и имеет приоритет над plain env.

Поддерживаемые ключи:
- `DATABASE_URL_FILE`
- `REDIS_URL_FILE`
- `JWT_SECRET_FILE`
- `AI_API_KEY_FILE`
- `GIGACHAT_API_KEY_FILE`
- `S3_SECRET_KEY_FILE`
- `INGESTION_ADMIN_TOKEN_FILE`
- `SENTRY_DSN_FILE`

### WAF / Nginx draft

- Конфиг: `api_gateway/nginx.conf`
- Что делает:
  - real-ip доверяет только trusted private CIDRs (замените на CIDRs вашего ingress/CDN),
  - basic WAF maps по suspicious UA/path,
  - отдельные `limit_req` зоны для `auth/ai/ingestion/default`.

---

## Scraping Pipeline

Сервис `scraper_service` управляет сбором данных:

- **Pinterest** — образы для обучения и рекомендаций
- **Wildberries, Ozon, Lamoda** — товары и цены

### Использование

```python
from services.scraper_service.scraper_manager import ScraperManager

manager = ScraperManager()

# Pinterest — образы по категориям
await manager.run_pinterest_pipeline()

# Маркетплейс — товары
await manager.run_marketplace_pipeline("wildberries", max_products=500)
await manager.run_marketplace_pipeline("ozon", categories=["одежда"])

# Controlled profiles + MVP popular brands mode
await manager.run_marketplace_pipeline(
    "wildberries",
    profile="dev",
    only_popular_brands=True,
    allowed_brands=["ZARA", "Mango", "Zarina", "Befree"],
)

# One-click MVP preset эквивалент:
# POST /api/v1/ingestion/marketplace/mvp/start
# {"marketplace":"wildberries","profile":"stage","async_mode":true}

# Auto MVP (профиль выбирается автоматически по рекомендациям)
# POST /api/v1/ingestion/marketplace/mvp/auto-start?marketplace=wildberries&async_mode=true
```

Запуск через Celery или отдельный скрипт по расписанию.

### Anti-bot diagnostics and recovery

- В `GET /api/v1/ingestion/status` и `GET /api/v1/ingestion/events/db` теперь пишутся:
  - `block_reason` (`http_403`, `antibot_challenge`, `qrator_challenge`, ...)
  - `last_http_status`
  - `http_failures`
- Для `dev/stage` профилей добавлен recovery-pass:
  если категория `fetched > 0`, но `saved = 0` из-за слишком жёсткого popular-brand/quality фильтра,
  ingestion делает один повтор с ослабленными фильтрами и фиксирует `category_recovery_started/finished`.
- Перед каждым `run_marketplace_pipeline` теперь выполняется авто-preflight доступности источника.
  Если источник недоступен/заблокирован (403/429/5xx, challenge), ран завершается в состоянии `blocked`
  без траты времени на категории, а причина фиксируется в `source_preflight`.
- Для сетевого обхода anti-bot можно подключить прокси:

```bash
SCRAPER_PROXY_URL=http://user:pass@host:port
SCRAPER_TIMEOUT_SECONDS=30
SCRAPER_VERIFY_TLS=true
```

Если у вас есть Shadowsocks-профиль (VPS), можно использовать встроенный `shadowsocks_client`
в `docker-compose`:

```bash
SHADOWSOCKS_SERVER=<ip_or_host>
SHADOWSOCKS_SERVER_PORT=443
SHADOWSOCKS_PASSWORD=<password>
SHADOWSOCKS_METHOD=chacha20-ietf-poly1305
SCRAPER_PROXY_URL=socks5h://shadowsocks_client:1080
```

Для режима только с одним маркетплейсом (например, только WB):

```bash
INGESTION_ENABLED_MARKETPLACES=wildberries
```

Дополнительные operational endpoints:

```bash
# health по источникам (non-zero rate + блокировки + рекомендация)
curl "http://127.0.0.1:8000/api/v1/ingestion/source-health?days=7"

# точечный preflight по источнику перед bootstrap/run
curl "http://127.0.0.1:8000/api/v1/ingestion/source-preflight?source=ozon&category=women_dress"

# bootstrap-ран для набора целевого объёма live-товаров
curl -X POST "http://127.0.0.1:8000/api/v1/ingestion/nonzero/bootstrap" \
  -H "Content-Type: application/json" \
  -d '{"marketplace":"wildberries","target_new_objects":200,"profile":"dev","max_cycles":6,"max_products":60,"async_mode":false}'
```

---

## Open-source модели (рекомендации)

Для РФ-ограничений лучше держать fallback на self-hosted OpenAI-compatible API (Ollama / LocalAI / vLLM при наличии GPU).

### 1) LLM для стилиста и генерации образов

- `Qwen2.5-7B-Instruct` — хороший баланс качества/ресурсов (основной кандидат)
- `Llama-3.1-8B-Instruct` — сильная general reasoning модель
- `Mistral-7B-Instruct` — лёгкий и быстрый вариант для экономии GPU

### 2) Визуально-текстовые задачи (опционально)

- `Qwen2.5-VL-7B-Instruct` — мультимодальные сценарии (image+text)
- `InternVL` / `InternVL2.x` — альтернатива для VLM-пайплайнов

### 3) Эмбеддинги моды

- Текущий baseline уже подходит: `fashion-clip` (+ fallback `clip-vit-base-patch32`)
- Для текстового semantic search можно добавить отдельную text-embedding модель и хранить в отдельной Qdrant-коллекции.

### Практический rollout

1. Оставить `GigaChat` как primary в production.
2. Поднять локальный OpenAI-compatible endpoint (рекомендуется Ollama для CPU-машин).
3. В `.env` переключить:
   - `AI_PROVIDER=openai_compatible`
   - `AI_API_URL=http://<host>:<port>/v1`
   - `AI_MODEL=<model-name>`
4. Прогнать smoke + ручной regression по `/outfits/generate` и AI chat.

### Routing tiers (cheap/default/high_quality)

- `outfit_generation` по умолчанию идет в `high_quality` tier.
- `stylist_chat` по умолчанию идет в `default` tier.
- Проверка resolved модели:

```bash
curl "http://127.0.0.1:8000/api/v1/ai/models"
curl "http://127.0.0.1:8000/api/v1/ai/routing/resolve?task=outfit_generation"
curl "http://127.0.0.1:8000/api/v1/ai/routing/resolve?tier=cheap"
curl "http://127.0.0.1:8000/api/v1/ai/prompts"
curl "http://127.0.0.1:8000/api/v1/ai/prompts/resolve?task=outfit_generation"
curl "http://127.0.0.1:8000/api/v1/ai/prompts/resolve?task=stylist_chat&version=v2"
curl -X POST "http://127.0.0.1:8000/api/v1/ai/eval/ratings" \
  -H "Content-Type: application/json" \
  -d '{"task":"outfit_generation","prompt_version":"v1","model_name":"qwen2.5:7b","rating_overall":5,"rating_style_match":4,"rating_weather_fit":5,"rating_practicality":4,"rater_id":"qa-1","notes":"solid fit","latency_ms":820.5}'
curl "http://127.0.0.1:8000/api/v1/ai/eval/metrics?days=30&task=outfit_generation"
curl -X POST "http://127.0.0.1:8000/api/v1/ai/ranking/events" \
  -H "Content-Type: application/json" \
  -d '{"entity_type":"product","entity_id":"<uuid>","event_type":"click","source":"product_card"}'
curl "http://127.0.0.1:8000/api/v1/ai/ranking/top?entity_type=product&days=30&limit=20"
curl -X POST "http://127.0.0.1:8000/api/v1/ai/embeddings/drift/snapshot?collection=product&sample_limit=300&tag=daily"
curl "http://127.0.0.1:8000/api/v1/ai/embeddings/drift/status?collection=product&baseline_days=14"
curl -H "Authorization: Bearer <access_token>" -X DELETE "http://127.0.0.1:8000/api/v1/auth/me"
curl "http://127.0.0.1:8000/api/v1/compliance/checklist"
curl -X POST "http://127.0.0.1:8000/api/v1/compliance/retention/run?dry_run=true&retention_days=180" \
  -H "X-Compliance-Admin-Token: <compliance-admin-token>"
```

---

## Готовность к интеграции парсеров (чеклист)

1. Поднять инфраструктуру:

```bash
docker compose up -d postgres redis qdrant minio
```

2. Поднять API:

```bash
docker compose up -d app
```

3. Проверить health:

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/health/ready
curl http://127.0.0.1:8000/api/v1/ingestion/status
curl http://127.0.0.1:8000/api/v1/ingestion/metrics
curl http://127.0.0.1:8000/api/v1/ingestion/runs
curl http://127.0.0.1:8000/api/v1/ingestion/profiles
curl http://127.0.0.1:8000/api/v1/ingestion/quality-summary
curl "http://127.0.0.1:8000/api/v1/ingestion/freshness?sla_hours=48"
curl "http://127.0.0.1:8000/api/v1/ingestion/trends/daily?days=30"
curl http://127.0.0.1:8000/api/v1/ingestion/mvp/recommendations
curl "http://127.0.0.1:8000/api/v1/ingestion/runs/db?days=30&limit=100"
curl "http://127.0.0.1:8000/api/v1/ingestion/events/db?days=14&limit=200"
curl "http://127.0.0.1:8000/api/v1/ingestion/coverage-gaps?days=14&min_coverage_ratio=0.2"
curl http://127.0.0.1:8000/api/v1/ingestion/retry-policies
curl "http://127.0.0.1:8000/api/v1/ingestion/alerts?days=14&coverage_threshold=0.2&quality_threshold=0.75&min_streak_days=2"
curl http://127.0.0.1:8000/api/v1/ingestion/charts/config
curl http://127.0.0.1:8000/api/v1/ingestion/phase1/config
curl "http://127.0.0.1:8000/api/v1/ingestion/dead-letter?limit=50"
curl -X POST http://127.0.0.1:8000/api/v1/ingestion/dead-letter/replay -H "Content-Type: application/json" -d '{"marketplace":"wildberries","profile":"dev","batch_size":5,"offset":0,"idempotency_key":"replay-wb-20260311","async_mode":false}'
curl "http://127.0.0.1:8000/api/v1/ingestion/circuit-breaker/status"
curl -X POST "http://127.0.0.1:8000/api/v1/ingestion/circuit-breaker/reset?source=ozon"
curl "http://127.0.0.1:8000/api/v1/ingestion/tasks/status?task_id=<task_id>"
curl -X POST http://127.0.0.1:8000/api/v1/ingestion/tasks/status/bulk -H "Content-Type: application/json" -d '["<task_id_1>","<task_id_2>"]'
```

### Admin guardrails для ingestion

- Для чувствительных mutating endpoint-ов включена защита:
  - optional admin token (`INGESTION_ADMIN_TOKEN`)
  - rate limit per minute (`INGESTION_ADMIN_RATE_LIMIT_PER_MIN`, Redis-backed)
- Если `INGESTION_ADMIN_TOKEN` пустой, token-check отключен (удобно для локальной разработки).
- Если токен задан, передавайте заголовок:

```bash
X-Ingestion-Admin-Token: <your-token>
```

Пример для protected endpoint:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/ingestion/dead-letter/replay \
  -H "Content-Type: application/json" \
  -H "X-Ingestion-Admin-Token: <your-token>" \
  -d '{"marketplace":"wildberries","profile":"dev","batch_size":5,"offset":0,"idempotency_key":"replay-wb-20260311","async_mode":false}'
```

4. Прогнать smoke:

```bash
python3 scripts/smoke_api.py --base-url http://127.0.0.1:8000
# если включен INGESTION_ADMIN_TOKEN:
python3 scripts/smoke_api.py --base-url http://127.0.0.1:8000 --admin-token "<your-token>"
# или:
make smoke
```

5. Включить ingestion worker/beat (в Docker):

```bash
docker compose up -d celery_worker celery_beat
docker compose logs -f celery_worker
docker compose logs -f celery_beat
```

Если в локальной shell ошибка `command not found: celery`, это нормально: worker запускается внутри Docker-контейнера, а не из системного Python.
Контейнеры Celery запускаются без root-привилегий (`--uid=nobody --gid=nogroup`), чтобы убрать security warning.
