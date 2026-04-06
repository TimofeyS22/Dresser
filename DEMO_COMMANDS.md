# Команды для демонстрации Dresser

Краткая шпаргалка для запуска backend, приложения и проверок.

---

## 1. Backend (API)

### Вариант A: Всё в Docker (рекомендуется для демо)

```bash
cd backend
cp .env.example .env
# При необходимости отредактировать .env (JWT_SECRET, DATABASE_URL и т.д.)

docker-compose up -d
```

Миграции (один раз после первого подъёма):

```bash
cd backend
docker-compose exec app alembic upgrade head
```

Опционально — тестовые данные:

```bash
cd backend
docker-compose exec app python scripts/seed_data.py
```

API: **http://localhost:8000**  
Документация: **http://localhost:8000/docs**

---

### Вариант B: Только инфраструктура + API локально

```bash
cd backend
docker-compose up -d postgres redis qdrant minio
cp .env.example .env
# В .env указать DATABASE_URL=postgresql+asyncpg://dresser:dresser@127.0.0.1:5432/dresser и т.д.

python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

API: **http://localhost:8000**

---

## 2. Проверка API (smoke)

Убедиться, что backend отвечает и основные эндпоинты работают:

```bash
cd backend
python scripts/smoke_api.py --base-url http://127.0.0.1:8000
```

С админ-токеном (если нужна проверка защищённых маршрутов):

```bash
python scripts/smoke_api.py --base-url http://127.0.0.1:8000 --admin-token "<token>"
```

---

## 3. Flutter-приложение (iOS симулятор)

### С mock-данными (без backend)

```bash
./flutter/bin/flutter pub get
./flutter/bin/flutter run -d "iPhone 17 Pro"
```

Или если Flutter в PATH:

```bash
flutter pub get
flutter run -d "iPhone 17 Pro"
```

---

### С реальным backend (после запуска API)

```bash
./flutter/bin/flutter run \
  -d "iPhone 17 Pro" \
  --dart-define=API_BASE_URL=http://127.0.0.1:8000/api/v1 \
  --dart-define=PREFER_MOCK_DATA=false
```

На физическом устройстве замените `127.0.0.1` на IP вашего компьютера в той же сети.

---

## 4. iOS smoke-тесты (перед релизом)

Один запуск — виджет-тесты + интеграционный сценарий (онбординг, табы, деталь образа, фильтры, профиль):

```bash
bash ./ios_smoke.sh
```

Отчёты сохраняются в `qa-results/`:
- `qa-results/ios-smoke-latest-report.md`
- `qa-results/ios-smoke-<timestamp>-report.md`

Ручной запуск по шагам:

```bash
./flutter/bin/flutter pub get
./flutter/bin/flutter test test/widget_test.dart
./flutter/bin/flutter test integration_test/ios_launch_blocker_smoke_test.dart -d "iPhone 17 Pro"
```

---

## 5. Мониторинг (если поднят полный docker-compose)

- **Prometheus:** http://localhost:9090  
- **Grafana:** http://localhost:3000 (логин/пароль по умолчанию: `admin` / `admin`)

---

## Быстрый сценарий демо (копировать целиком)

```bash
# Терминал 1 — backend
cd backend
cp .env.example .env
docker-compose up -d
docker-compose exec app alembic upgrade head
python scripts/smoke_api.py --base-url http://127.0.0.1:8000

# Терминал 2 — приложение с реальным API
cd ..
./flutter/bin/flutter pub get
./flutter/bin/flutter run -d "iPhone 17 Pro" \
  --dart-define=API_BASE_URL=http://127.0.0.1:8000/api/v1 \
  --dart-define=PREFER_MOCK_DATA=false
```

После этого в симуляторе откройте приложение, при необходимости залогиньтесь — Главная и Гардероб будут ходить в реальный API.
