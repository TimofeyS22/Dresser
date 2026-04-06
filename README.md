# Dresser

**AI-стилист — персональный подбор образов**

Dresser — мобильное приложение с AI-стилистом для персонального подбора образов и поиска товаров на маркетплейсах. Приложение анализирует ваш гардероб, погоду и предпочтения, чтобы предлагать стильные сочетания и находить похожие вещи на Wildberries, Ozon и Lamoda.

---

## Технологический стек

| Компонент | Технологии |
|-----------|------------|
| **Frontend** | Flutter 3.x, BLoC, Clean Architecture |
| **Backend** | Python 3.12, FastAPI, SQLAlchemy (async) |
| **AI** | Fashion-CLIP, GroundingDINO, GigaChat API |
| **Базы данных** | PostgreSQL 16, Redis 7, Qdrant |
| **Инфраструктура** | Docker, Nginx, Yandex Cloud |

---

## Структура проекта

```
Dresser/
├── lib/                          # Flutter-приложение
│   ├── core/                     # DI, роутинг, тема, сеть
│   ├── features/                 # Фичи (auth, wardrobe, ai_stylist, marketplace...)
│   │   └── */data|domain|presentation
│   └── shared/                   # Общие виджеты и модели
├── backend/                      # Python API
│   ├── services/                 # auth, outfit, weather, search, scraper, notification
│   ├── shared/                   # Модели, конфиг, утилиты
│   ├── migrations/               # Alembic-миграции
│   └── tests/
├── assets/                       # Изображения, шрифты, анимации
├── android/                      # Конфигурация Android
├── ios/                          # Конфигурация iOS
└── test/                         # Flutter-тесты
```

---

## Быстрый старт

### Требования

- **Flutter SDK** 3.2+
- **Python** 3.12+
- **Docker** и **Docker Compose**
- **Git**

### Backend

```bash
cd backend
cp .env.example .env
# Отредактируйте .env (API-ключи, секреты)

docker-compose up -d
alembic upgrade head
# При необходимости: python scripts/seed_data.py
```

API будет доступен на `http://localhost:8000`.

### Frontend

```bash
flutter pub get
flutter run
```

Backend integration mode (без mock-данных):

```bash
./flutter/bin/flutter run \
  --dart-define=API_BASE_URL=http://127.0.0.1:8000/api/v1 \
  --dart-define=PREFER_MOCK_DATA=false

# Опционально, чтобы принудительно отключить wardrobe API:
# --dart-define=ENABLE_WARDROBE_API=false
```

### iOS smoke before release

```bash
# One-command запуск (рекомендуется)
bash ./ios_smoke.sh

# 1) Базовый smoke navigation
./flutter/bin/flutter test test/widget_test.dart

# 2) Launch-blocker smoke на iOS симуляторе
./flutter/bin/flutter test integration_test/ios_launch_blocker_smoke_test.dart -d "iPhone 17 Pro"

# Альтернатива: запуск по точному ID (рекомендуется, если имя устройства меняется)
./flutter/bin/flutter devices
./flutter/bin/flutter test integration_test/ios_launch_blocker_smoke_test.dart -d <IOS_SIMULATOR_ID>
```

### Переменные окружения

Скопируйте `backend/.env.example` в `backend/.env` и заполните:

| Переменная | Описание |
|------------|----------|
| `DATABASE_URL` | PostgreSQL (asyncpg) |
| `REDIS_URL` | Redis |
| `JWT_SECRET` | Секрет для JWT |
| `WEATHER_API_KEY` | OpenWeatherMap API |
| `GIGACHAT_API_KEY` | GigaChat API |
| `QDRANT_HOST`, `QDRANT_PORT` | Qdrant |
| `S3_*` | MinIO/S3 (локально — MinIO) |

---

## Архитектура

### Clean Architecture (Frontend)

- **Presentation** — BLoC, страницы, виджеты
- **Domain** — entities, use cases (бизнес-логика)
- **Data** — repositories, datasources (API, локальное хранилище)

### Backend

Микросервисная структура: `auth`, `outfit`, `weather`, `search` — каждый сервис со своими роутерами, схемами и зависимостями. Общие модели и конфигурация в `shared/`.

---

## API

Интерактивная документация FastAPI:

- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## Деплой

1. Соберите Docker-образ backend: `docker build -t dresser-api ./backend`
2. Настройте Nginx как reverse proxy для API
3. Разверните PostgreSQL, Redis, Qdrant в Yandex Cloud (или аналогах)
4. Настройте CI/CD для автоматического деплоя
5. Соберите Flutter-приложение: `flutter build apk` / `flutter build ios`

---

## Лицензия

[Укажите лицензию]
