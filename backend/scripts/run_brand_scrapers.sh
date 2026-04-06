#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
BACKEND_DIR="$(dirname "$SCRIPT_DIR")"

cd "$BACKEND_DIR"

echo "=== Dresser Brand Scraper Launcher ==="
echo ""
echo "Brands to scrape: befree, zarina, lime, gloria_jeans, 12storeez, oodji, mango, sela"
echo ""

if ! docker info >/dev/null 2>&1; then
    echo "[ERROR] Docker daemon is not running. Start Docker Desktop first."
    exit 1
fi

echo "[1/4] Starting infrastructure (postgres, redis, qdrant, minio)..."
docker compose up -d postgres redis qdrant minio
echo "Waiting for services to become healthy..."
sleep 8

echo "[2/4] Running database migrations..."
docker compose run --rm app alembic upgrade head

echo "[3/4] Starting app + celery worker..."
docker compose up -d app celery_worker

echo "Waiting for app to start..."
sleep 5

echo "[4/4] Triggering brand ingestion pipeline..."

ADMIN_TOKEN="${INGESTION_ADMIN_TOKEN:-}"
if [ -f "$BACKEND_DIR/.env" ]; then
    ADMIN_TOKEN=$(grep -oP 'INGESTION_ADMIN_TOKEN=\K.*' "$BACKEND_DIR/.env" 2>/dev/null || echo "")
fi

BRANDS=("befree" "zarina" "oodji" "12storeez" "mango" "sela" "gloria_jeans" "lime")

for brand in "${BRANDS[@]}"; do
    echo "  -> Starting scrape for: $brand"
    curl -s -X POST "http://localhost:8000/api/v1/ingestion/marketplace/start" \
        -H "Content-Type: application/json" \
        -H "X-Ingestion-Token: ${ADMIN_TOKEN}" \
        -d "{\"marketplace\": \"${brand}\", \"async_mode\": true, \"profile\": \"dev\"}" \
        | python3 -c "import sys,json; d=json.load(sys.stdin); print(f'    Task ID: {d.get(\"task_id\",\"N/A\")}, Status: {d.get(\"status\",\"N/A\")}')" \
        2>/dev/null || echo "    [WARN] Failed to start $brand scraping"
    sleep 1
done

echo ""
echo "Also triggering outfit knowledge corpus ingestion..."
curl -s -X POST "http://localhost:8000/api/v1/ingestion/outfits/knowledge/refresh/start" \
    -H "Content-Type: application/json" \
    -H "X-Ingestion-Token: ${ADMIN_TOKEN}" \
    -d '{"async_mode": true}' \
    | python3 -c "import sys,json; d=json.load(sys.stdin); print(f'  Knowledge Task: {d.get(\"task_id\",\"N/A\")}')" \
    2>/dev/null || echo "  [WARN] Failed to start knowledge ingestion"

echo ""
echo "=== All scraping tasks launched ==="
echo "Monitor progress:"
echo "  docker compose logs -f celery_worker"
echo "  curl http://localhost:8000/api/v1/ingestion/status"
