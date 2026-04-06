# Backup / Restore Runbook

This runbook describes how to back up and restore core backend data stores:
- PostgreSQL
- Redis
- Qdrant
- MinIO

## Scope and Frequency

- PostgreSQL: full daily dump + point-in-time strategy (future step).
- Redis: daily snapshot (`dump.rdb`) for operational state.
- Qdrant: daily snapshot export.
- MinIO: daily object sync + bucket metadata export.

## 1) PostgreSQL

### Backup

```bash
docker compose exec -T postgres pg_dump -U dresser -d dresser -Fc > backups/postgres/dresser_$(date +%Y%m%d_%H%M%S).dump
```

### Restore (to empty DB)

```bash
docker compose exec -T postgres dropdb -U dresser --if-exists dresser
docker compose exec -T postgres createdb -U dresser dresser
docker compose exec -T postgres pg_restore -U dresser -d dresser --clean --if-exists < backups/postgres/<file>.dump
```

## 2) Redis

### Backup

```bash
docker compose exec -T redis redis-cli BGSAVE
docker compose cp redis:/data/dump.rdb backups/redis/dump_$(date +%Y%m%d_%H%M%S).rdb
```

### Restore

1. Stop services using Redis heavily (`app`, `celery_worker`, `celery_beat`).
2. Copy backup to `/data/dump.rdb` inside Redis container.
3. Restart Redis.

```bash
docker compose stop app celery_worker celery_beat
docker compose cp backups/redis/<file>.rdb redis:/data/dump.rdb
docker compose restart redis
docker compose start app celery_worker celery_beat
```

## 3) Qdrant

### Backup (volume-level)

```bash
docker run --rm -v backend_qdrantdata:/source -v "$(pwd)/backups/qdrant:/target" alpine \
  sh -c "tar czf /target/qdrant_$(date +%Y%m%d_%H%M%S).tar.gz -C /source ."
```

### Restore

```bash
docker compose stop qdrant
docker run --rm -v backend_qdrantdata:/target -v "$(pwd)/backups/qdrant:/source" alpine \
  sh -c "rm -rf /target/* && tar xzf /source/<file>.tar.gz -C /target"
docker compose start qdrant
```

## 4) MinIO

### Backup (using `mc` inside temporary container)

```bash
docker run --rm --network backend_default -v "$(pwd)/backups/minio:/backup" minio/mc \
  sh -c "mc alias set minio http://minio:9000 minioadmin minioadmin && mc mirror --overwrite minio/dresser /backup/dresser"
```

### Restore

```bash
docker run --rm --network backend_default -v "$(pwd)/backups/minio:/backup" minio/mc \
  sh -c "mc alias set minio http://minio:9000 minioadmin minioadmin && mc mirror --overwrite /backup/dresser minio/dresser"
```

## Verification Checklist

- API health:
  - `curl http://127.0.0.1:8000/health`
  - `curl http://127.0.0.1:8000/health/ready`
- Smoke:
  - `make smoke`
- Monitoring:
  - `make monitoring-doctor`

## Notes

- Keep backups outside local machine for production.
- Encrypt backup artifacts at rest.
- Test restore monthly in staging environment.
