SHELL := /bin/bash

.PHONY: up-infra up-app up-workers up-monitoring up-ai up-edge ai-pull-model up-all up-prod-ready down logs-app logs-worker logs-beat logs-prom logs-grafana logs-ai logs-edge ps smoke smoke-docker migrate doctor monitoring-doctor monitoring-reload restart-workers rebuild-workers metrics-check build-training-dataset loadtest-read loadtest-ingestion loadtest-all loadtest-report ci-loadtest-smoke ci-venv ci-lint ci-test ci-migrate-check ci-rollback-rehearsal ci-image-build ci-backend-all

VENV_DIR ?= .venv-ci
VENV_PYTHON := $(VENV_DIR)/bin/python
VENV_PIP := $(VENV_DIR)/bin/pip
LOADTEST_RESULTS_DIR ?= loadtest/results
DAYS ?= 30
OUT_DIR ?= /app/artifacts/training

up-infra:
	docker compose up -d postgres redis qdrant minio

up-app:
	docker compose up -d app

up-workers:
	docker compose up -d celery_worker celery_beat

up-monitoring:
	docker compose up -d prometheus grafana

up-ai:
	docker compose --profile ai up -d llm_gateway

up-edge:
	docker compose --profile edge up -d nginx_gateway

ai-pull-model:
	docker compose exec -T llm_gateway ollama pull $${MODEL:-qwen2.5:7b}

# Safe restart without rebuild (works offline if images already exist).
restart-workers:
	docker compose up -d celery_worker celery_beat

# Explicit rebuild (requires Docker Hub/network access).
rebuild-workers:
	docker compose up -d --build celery_worker celery_beat

up-all:
	docker compose up -d

# Production-ready local bootstrap:
# brings up all services + applies migrations.
up-prod-ready:
	docker compose up -d
	docker compose exec -T app alembic upgrade head

down:
	docker compose down

logs-app:
	docker compose logs -f app

logs-worker:
	docker compose logs -f celery_worker

logs-beat:
	docker compose logs -f celery_beat

logs-prom:
	docker compose logs -f prometheus

logs-grafana:
	docker compose logs -f grafana

logs-ai:
	docker compose logs -f llm_gateway

logs-edge:
	docker compose logs -f nginx_gateway

ps:
	docker compose ps

smoke:
	python3 scripts/smoke_api.py --base-url http://127.0.0.1:8000

smoke-docker:
	docker compose exec -T app python scripts/smoke_api.py --base-url http://127.0.0.1:8000

migrate:
	docker compose exec -T app alembic upgrade head

doctor:
	python3 scripts/dev_doctor.py --base-url http://127.0.0.1:8000

monitoring-doctor:
	python3 scripts/monitoring_doctor.py

monitoring-reload:
	python3 scripts/monitoring_reload.py

metrics-check:
	python3 scripts/metrics_check.py --url http://127.0.0.1:8000/metrics

build-training-dataset:
	docker compose exec -T app sh -lc 'PYTHONPATH=/app python /app/scripts/build_training_dataset.py --days $(DAYS) --output-dir $(OUT_DIR)'

loadtest-read:
	mkdir -p $(LOADTEST_RESULTS_DIR)
	docker run --rm -i \
		--add-host=host.docker.internal:host-gateway \
		-v "$$(pwd)/loadtest/k6:/scripts" \
		-v "$$(pwd)/$(LOADTEST_RESULTS_DIR):/results" \
		-e BASE_URL=$${BASE_URL:-http://host.docker.internal:8000} \
		-e HOST_HEADER=$${HOST_HEADER:-localhost} \
		-e READ_VUS=$${READ_VUS:-3} \
		-e READ_DURATION=$${READ_DURATION:-2m} \
		-e READ_SLEEP_SECONDS=$${READ_SLEEP_SECONDS:-1.0} \
		grafana/k6:latest run --summary-export /results/read_summary.json /scripts/read_heavy.js

loadtest-ingestion:
	mkdir -p $(LOADTEST_RESULTS_DIR)
	docker run --rm -i \
		--add-host=host.docker.internal:host-gateway \
		-v "$$(pwd)/loadtest/k6:/scripts" \
		-v "$$(pwd)/$(LOADTEST_RESULTS_DIR):/results" \
		-e BASE_URL=$${BASE_URL:-http://host.docker.internal:8000} \
		-e HOST_HEADER=$${HOST_HEADER:-localhost} \
		-e INGESTION_VUS=$${INGESTION_VUS:-1} \
		-e INGESTION_DURATION=$${INGESTION_DURATION:-2m} \
		-e INGESTION_SLEEP_SECONDS=$${INGESTION_SLEEP_SECONDS:-4.0} \
		grafana/k6:latest run --summary-export /results/ingestion_summary.json /scripts/ingestion_heavy.js

loadtest-all: loadtest-read loadtest-ingestion

loadtest-report:
	-$(MAKE) loadtest-read
	-$(MAKE) loadtest-ingestion
	python3 scripts/loadtest_report.py \
		--read "$(LOADTEST_RESULTS_DIR)/read_summary.json" \
		--ingestion "$(LOADTEST_RESULTS_DIR)/ingestion_summary.json" \
		--out-md "$(LOADTEST_RESULTS_DIR)/report.md" \
		--out-json "$(LOADTEST_RESULTS_DIR)/report.json"

ci-loadtest-smoke:
	BASE_URL=$${BASE_URL:-http://host.docker.internal:8000} \
	HOST_HEADER=$${HOST_HEADER:-localhost} \
	READ_VUS=$${READ_VUS:-2} \
	READ_DURATION=$${READ_DURATION:-30s} \
	READ_SLEEP_SECONDS=$${READ_SLEEP_SECONDS:-0.8} \
	INGESTION_VUS=$${INGESTION_VUS:-1} \
	INGESTION_DURATION=$${INGESTION_DURATION:-30s} \
	INGESTION_SLEEP_SECONDS=$${INGESTION_SLEEP_SECONDS:-2.0} \
	$(MAKE) loadtest-report

ci-lint:
	$(MAKE) ci-venv
	$(VENV_PIP) install -r requirements.txt
	$(VENV_PIP) install ruff
	$(VENV_DIR)/bin/ruff check .

ci-test:
	$(MAKE) ci-venv
	$(VENV_PIP) install -r requirements.txt
	$(VENV_PIP) install pytest pytest-asyncio pytest-cov aiosqlite
	JWT_SECRET=ci-test-secret DATABASE_URL=sqlite+aiosqlite:///./test.db $(VENV_DIR)/bin/pytest tests/ -v --tb=short

ci-migrate-check:
	alembic upgrade head

ci-rollback-rehearsal:
	alembic downgrade -1
	alembic upgrade head

ci-image-build:
	docker build -t dresser-backend-ci .

ci-backend-all: ci-lint ci-test ci-migrate-check ci-rollback-rehearsal ci-image-build

ci-venv:
	@if [ ! -d "$(VENV_DIR)" ]; then python3 -m venv "$(VENV_DIR)"; fi
