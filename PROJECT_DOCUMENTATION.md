# Dresser — Полная техническая документация проекта

**Версия**: 1.0.1+2
**Платформа**: Flutter (iOS + Android) + Python FastAPI backend
**Домен**: https://drssr.ru

---

## Содержание

1. [Общее описание проекта](#1-общее-описание-проекта)
2. [Технологический стек](#2-технологический-стек)
3. [Структура проекта (полная карта файлов)](#3-структура-проекта)
4. [Frontend — Flutter-приложение](#4-frontend--flutter-приложение)
   - 4.1 [Точка входа (main.dart)](#41-точка-входа)
   - 4.2 [Core-слой](#42-core-слой)
   - 4.3 [Дизайн-система (тема, цвета, типографика, анимации, тени)](#43-дизайн-система)
   - 4.4 [Навигация и роутинг](#44-навигация-и-роутинг)
   - 4.5 [Анимации переходов между страницами](#45-анимации-переходов)
   - 4.6 [Сетевой слой](#46-сетевой-слой)
   - 4.7 [Dependency Injection](#47-dependency-injection)
   - 4.8 [Сервисы](#48-сервисы)
   - 4.9 [Features (фичи)](#49-features)
   - 4.10 [Shared-слой (общие виджеты и модели)](#410-shared-слой)
5. [Backend — Python FastAPI](#5-backend--python-fastapi)
   - 5.1 [Точка входа (main.py)](#51-точка-входа-backend)
   - 5.2 [Сервисы](#52-сервисы-backend)
   - 5.3 [Модели данных (SQLAlchemy)](#53-модели-данных)
   - 5.4 [Конфигурация](#54-конфигурация)
   - 5.5 [AI-подсистема](#55-ai-подсистема)
   - 5.6 [Embedding Gateway](#56-embedding-gateway)
   - 5.7 [Скрапинг и ингест товаров](#57-скрапинг-и-ингест)
   - 5.8 [Платёжная система](#58-платёжная-система)
   - 5.9 [Middleware и безопасность](#59-middleware-и-безопасность)
6. [Инфраструктура](#6-инфраструктура)
   - 6.1 [Docker Compose](#61-docker-compose)
   - 6.2 [Мониторинг](#62-мониторинг)
   - 6.3 [CI/CD](#63-cicd)
   - 6.4 [API Gateway (Nginx)](#64-api-gateway)
7. [Модели данных (подробно)](#7-модели-данных)
8. [API-эндпоинты (полный перечень)](#8-api-эндпоинты)
9. [Подписочная модель](#9-подписочная-модель)
10. [Дизайн-система (исчерпывающе)](#10-дизайн-система-полное-описание)

---

## 1. Общее описание проекта

**Dresser** — мобильное приложение с AI-стилистом для персонального подбора образов и поиска товаров на российских маркетплейсах. Приложение анализирует гардероб пользователя, текущую погоду и стилевые предпочтения, чтобы предлагать стильные сочетания одежды и находить похожие вещи на Befree, Zarina, Lime, Gloria Jeans, 12 STOREEZ, oodji, SELA, Love Republic, LICHI, MONOCHROME, O'STIN, ТВОЕ, Mango, FINN FLARE, Henderson, Ekonika, Respect, POMPA, Charuel, Tezenis.

Ключевые функции:
- **AI-стилист** — чат с ИИ для консультаций по стилю (GigaChat / open-source LLM)
- **Генерация образов** — AI подбирает outfit'ы на основе погоды, фигуры, предпочтений
- **Swipe Discovery** — Tinder-подобный интерфейс для выбора образов свайпами
- **Маркетплейс-поиск** — семантический поиск товаров по 20 брендам через Fashion-CLIP embeddings
- **Виртуальный гардероб** — каталогизация своей одежды с фото, капсулы, календарь образов
- **Style DNA** — визуальный профиль стиля пользователя (радарная диаграмма)
- **Погодные рекомендации** — учёт температуры, осадков при подборе
- **Подписочная модель** — Free / Premium (449 ₽/мес) / Pro (899 ₽/мес)
- **Геймификация** — серии (streaks), достижения, еженедельные итоги
- **Тёмная тема** — полноценная luxury dark mode с бургундийными свечениями

---

## 2. Технологический стек

| Компонент | Технологии |
|-----------|------------|
| **Frontend** | Flutter 3.x, Dart SDK ≥3.2, BLoC 8.x, go_router 14.x, Dio 5.x, Hive, Material 3 |
| **Backend** | Python 3.12, FastAPI ≥0.115, SQLAlchemy async 2.x, Pydantic 2.x |
| **AI / ML** | Fashion-CLIP (Marqo/marqo-fashionSigLIP), GigaChat API, Qwen2.5-VL (vision), open_clip_torch |
| **Базы данных** | PostgreSQL 16, Redis 7, Qdrant (vector DB) |
| **Хранилище** | MinIO (S3-совместимое) |
| **Задачи** | Celery + Redis broker, Celery Beat (cron) |
| **Скрапинг** | Scrapy, Playwright, httpx, pinterest-dl |
| **Мониторинг** | Prometheus, Grafana, Sentry |
| **Инфраструктура** | Docker Compose, Nginx, Yandex Cloud |
| **CI** | GitHub Actions (Flutter analyze/test + backend ruff/pytest + migrations) |
| **Платежи** | YooKassa |
| **Прокси** | Shadowsocks (для скрапинга через SOCKS5) |

### Зависимости Flutter (pubspec.yaml)

**State Management**: flutter_bloc 8.1.6, equatable 2.0.5
**Networking**: dio 5.4.1, retrofit 4.1.0, json_annotation 4.8.1
**DI**: get_it 7.6.7, injectable 2.3.5
**Local Storage**: hive 2.2.3, hive_flutter 1.1.0, shared_preferences 2.2.2
**UI**: flutter_staggered_grid_view 0.7.0, shimmer 3.0.0, cached_network_image 3.3.1, flutter_svg 2.0.9, smooth_page_indicator 1.1.0, flutter_animate 4.5.0, google_fonts 6.1.0, iconsax 0.0.8
**Navigation**: go_router 14.0.2
**Location**: geolocator 11.0.0, geocoding 3.0.0
**Utils**: url_launcher 6.2.4, intl 0.19.0, image_picker 1.0.7, permission_handler 11.3.0, share_plus 9.0.0
**Notifications**: flutter_local_notifications 17.1.0
**Network**: connectivity_plus 7.0.0

### Зависимости Backend (requirements.txt)

fastapi ≥0.115.0, uvicorn[standard] ≥0.32.0, sqlalchemy[asyncio] ≥2.0.36, asyncpg ≥0.30.0, alembic ≥1.14.0, pydantic ≥2.10.0, pydantic-settings ≥2.6.0, email-validator ≥2.2.0, python-jose[cryptography] ≥3.3.0, passlib[bcrypt] ≥1.7.4, python-multipart ≥0.0.17, httpx ≥0.28.0, socksio ≥1.0.0, redis ≥5.2.0, celery ≥5.4.0, qdrant-client ≥1.12.0, Pillow ≥11.0.0, boto3 ≥1.35.0, scrapy ≥2.12.0, playwright ≥1.49.0, openai ≥1.57.0, prometheus-client ≥0.23.1, sentry-sdk[fastapi] ≥2.16.0, pinterest-dl ≥0.4.0, open_clip_torch

---

## 3. Структура проекта

```
Dresser/
├── lib/                              # Flutter-приложение (~140 Dart файлов)
│   ├── main.dart                     # Точка входа
│   ├── core/                         # Ядро: DI, роутинг, тема, сеть, утилиты
│   │   ├── analytics/                # (зарезервировано для Firebase Analytics)
│   │   ├── constants/
│   │   │   ├── api_constants.dart    # URL, endpoints, лимиты, brand URLs
│   │   │   └── app_constants.dart    # Стили, типы фигуры, бюджеты, маркетплейсы
│   │   ├── di/
│   │   │   └── injection.dart        # GetIt — регистрация всех зависимостей
│   │   ├── errors/
│   │   │   └── failures.dart         # Server/Network/Auth/Cache/Validation/RateLimit/Subscription Failure
│   │   ├── network/
│   │   │   ├── api_client.dart       # Dio HTTP-клиент (GET/POST/PUT/DELETE/upload)
│   │   │   └── auth_interceptor.dart # JWT Bearer injection + auto-refresh при 401
│   │   ├── routing/
│   │   │   ├── app_router.dart       # GoRouter — все маршруты, guards, ShellRoute
│   │   │   ├── shell_scaffold.dart   # Bottom nav bar с spring-анимациями
│   │   │   └── page_transitions.dart # fadeThrough, sharedAxisVertical, containerTransform, modalSheet
│   │   ├── services/
│   │   │   ├── connectivity_service.dart  # Онлайн/оффлайн мониторинг
│   │   │   ├── notification_service.dart  # Push-уведомления + device token
│   │   │   └── subscription_service.dart  # Free/Premium/Pro лимиты и проверки
│   │   ├── theme/
│   │   │   ├── app_colors.dart       # ~90 цветов: palette, semantic, brand, swipe, dark
│   │   │   ├── app_typography.dart   # Playfair Display + SF Pro / Roboto, 18 стилей
│   │   │   ├── app_theme.dart        # Light + Dark ThemeData (Material 3)
│   │   │   ├── app_motion.dart       # Durations, curves, springs (4 типа), scale/opacity
│   │   │   ├── app_spacing.dart      # Spacing system: xs(4)..xxxl(64), border radii, paddings
│   │   │   ├── app_shadows.dart      # 14 наборов теней (light + dark)
│   │   │   └── theme_mode_controller.dart  # ValueNotifier<ThemeMode> + Hive persistence
│   │   └── utils/
│   │       ├── result.dart           # sealed Result<T> = Success | Error
│   │       └── haptics.dart          # Тактильная обратная связь: 14 типов вибрации
│   ├── features/                     # Фичи по Clean Architecture
│   │   ├── auth/                     # Авторизация (12 файлов)
│   │   │   ├── data/datasources/     # auth_local_datasource, auth_remote_datasource
│   │   │   ├── data/repositories/    # auth_repository_impl
│   │   │   ├── domain/entities/      # auth_entity
│   │   │   ├── domain/usecases/      # login_usecase, register_usecase
│   │   │   └── presentation/         # bloc (auth_bloc/event/state), pages (login, register, forgot_password)
│   │   ├── onboarding/               # Онбординг (12 файлов)
│   │   │   └── presentation/         # bloc, pages/onboarding_page, widgets (9 шагов)
│   │   ├── home/                     # Главная лента (9 файлов)
│   │   │   ├── data/                 # home_remote_datasource, home_repository_impl
│   │   │   ├── domain/entities/      # home_entity
│   │   │   └── presentation/         # bloc, pages/home_page, widgets (hero_outfit_card, feed_outfit_card)
│   │   ├── explore/                  # Explore / Discover (6 файлов)
│   │   │   └── presentation/         # bloc, pages/explore_page, widgets (trend_card, search_bar)
│   │   ├── swipe_discovery/          # Swipe Discovery (5 файлов)
│   │   │   └── presentation/         # bloc, pages/swipe_discovery_page, widgets/swipe_card
│   │   ├── ai_stylist/               # AI-стилист чат (11 файлов)
│   │   │   ├── data/                 # ai_stylist_remote_datasource, ai_stylist_repository_impl
│   │   │   ├── domain/              # chat_entity, send_message_usecase
│   │   │   └── presentation/        # bloc, pages/ai_stylist_page, widgets (bubble, chips, typing)
│   │   ├── marketplace/             # Маркетплейс поиск (9 файлов)
│   │   │   ├── data/                # marketplace_remote_datasource, marketplace_repository_impl
│   │   │   ├── domain/              # subscription_entity, track_price_usecase
│   │   │   └── presentation/        # bloc, pages (search, product_detail)
│   │   ├── wardrobe/                # Гардероб (10 файлов)
│   │   │   ├── data/                # wardrobe_remote_datasource, wardrobe_repository_impl
│   │   │   └── presentation/        # bloc, pages (wardrobe, outfit_calendar), widgets (item_card, capsule_card)
│   │   ├── profile/                 # Профиль (9 файлов)
│   │   │   ├── data/                # profile_remote_datasource, style_dna_model
│   │   │   └── presentation/        # pages (profile, subscription, legal, weekly_recap), widgets (style_dna_card, radar_chart, subscription_card)
│   │   └── outfit_detail/           # Детали образа (1 файл)
│   │       └── presentation/pages/  # outfit_detail_page
│   └── shared/                      # Общие модели и виджеты
│       ├── models/                  # 4 модели: user, product, outfit, weather
│       └── widgets/                 # 24 переиспользуемых виджета
├── backend/                         # Python API (~314 файлов без venv)
│   ├── main.py                      # FastAPI app, lifespan, health, readiness, routers
│   ├── services/                    # 11 сервисных модулей
│   │   ├── auth_service/main.py     # JWT, профиль, style DNA, достижения, streak
│   │   ├── ai_service/main.py       # AI модели, routing, eval, embeddings drift
│   │   ├── billing_service/main.py  # YooKassa платежи, подписки
│   │   ├── compliance_service/main.py # GDPR-подобный compliance
│   │   ├── notification_service/main.py # Push-уведомления
│   │   ├── outfit_service/main.py   # Генерация образов, RAG, ранкинг, swipe, weekly recap (~2010 строк)
│   │   ├── scraper_service/main.py  # Скрапинг 20 маркетплейсов (~1474 строки)
│   │   ├── search_service/main.py   # Семантический поиск, visual search (~977 строк)
│   │   ├── stylist_service/main.py  # AI-чат стилиста
│   │   ├── wardrobe_service/main.py # Гардероб CRUD, капсулы, календарь
│   │   └── weather_service/main.py  # Погода (Open-Meteo / OWM)
│   ├── shared/
│   │   ├── config/                  # settings.py (212 параметров), ai_client.py, prompt_registry.py
│   │   ├── models/                  # 18 SQLAlchemy моделей
│   │   ├── middleware/              # metrics.py (Prometheus), observability.py (rate limit, logging)
│   │   ├── utils/                   # Утилиты
│   │   ├── logging/                 # Структурированное логирование
│   │   └── observability/           # sentry_setup.py
│   ├── migrations/versions/         # 14 Alembic-миграций
│   ├── embedding_gateway/           # Отдельный сервис для Fashion-CLIP embeddings
│   ├── api_gateway/                 # Nginx конфиги
│   ├── monitoring/                  # Prometheus + Grafana configs
│   ├── scripts/                     # Утилиты, seed data, orchestrators
│   ├── tests/                       # pytest тесты
│   ├── artifacts/                   # Training data, knowledge samples
│   ├── loadtest/                    # k6 нагрузочные тесты
│   ├── ops/                         # Runbooks, rollback чеклисты
│   ├── static/                      # HTML: login, register, terms, privacy, payment success
│   ├── docker-compose.yml           # 13 сервисов
│   ├── Dockerfile                   # Backend image
│   ├── Makefile                     # Dev commands
│   └── requirements.txt             # 25 зависимостей
├── assets/                          # Ресурсы приложения
│   ├── icons/                       # SVG иконки навбара
│   ├── images/                      # App icon, placeholders
│   ├── animations/                  # (зарезервировано для Lottie/Rive)
│   └── fonts/                       # (зарезервировано)
├── android/                         # Android host project, signing, keystore
├── ios/                             # iOS host project, Xcode, CocoaPods
├── test/                            # Flutter unit/widget тесты
├── integration_test/                # iOS launch-blocker smoke test
├── scripts/                         # iOS smoke report parser
├── .github/workflows/ci.yml         # CI pipeline
└── README.md                        # Quickstart
```

---

## 4. Frontend — Flutter-приложение

### 4.1 Точка входа

Файл `lib/main.dart`:

1. **Инициализация**: `WidgetsFlutterBinding.ensureInitialized()`
2. **Ориентация**: только `portraitUp` (вертикальная)
3. **System UI**: `edgeToEdge` — контент под системными панелями
4. **Hive**: `Hive.initFlutter()` — локальное K/V хранилище
5. **Locale**: `initializeDateFormatting('ru')` — русская локализация дат
6. **DI**: `configureDependencies()` — регистрация всех зависимостей в GetIt
7. **Тема**: `ThemeModeController.loadFromStorage()` — загрузка сохранённой темы
8. **Уведомления**: `NotificationService.init()` — инициализация push
9. **Connectivity**: `ConnectivityService.instance.init()` — мониторинг сети

`DresserApp` (StatefulWidget с `WidgetsBindingObserver`):
- При **resumed** — синхронизация подписки с бэкендом (`/auth/me`)
- `MultiBlocProvider` с 5 глобальными блоками: Auth, Home, Wardrobe, Explore, Onboarding
- `ValueListenableBuilder<ThemeMode>` — реактивное переключение темы
- `MaterialApp.router` с light/dark темами и `go_router`

### 4.2 Core-слой

#### Constants

**ApiConstants**: базовый URL (`https://drssr.ru/api/v1` по умолчанию, переопределяется через `--dart-define=API_BASE_URL`), таймауты (connect 20s, receive 30s), 24 endpoint-константы, URL-фабрики для 20 брендов, лимиты (5 образов/день для free, размер страницы 20, лимит поиска 10).

**AppConstants**: appName "Dresser", tagline "Твой AI-стилист", 8 стилей (Casual, Smart-casual, Streetwear, Классика, Минимализм, Спорт, Бохо, Гранж), 5 типов фигуры (Песочные часы, Прямоугольник, Треугольник, Перевёрнутый треугольник, Круг), 3 уровня бюджета (Эконом, Средний, Премиум), 20 маркетплейсов, 7 категорий одежды (Верхняя одежда, Верх, Низ, Обувь, Аксессуары, Сумки, Головные уборы), 4 сезона, пределы параметров тела (рост 140–210, вес 40–150, возраст 14–80).

#### Errors (Failures)

Иерархия ошибок на основе `Equatable`:
- `ServerFailure` — "Ошибка сервера"
- `NetworkFailure` — "Нет подключения к интернету"
- `AuthFailure` — "Ошибка авторизации"
- `CacheFailure` — "Ошибка кэширования"
- `ValidationFailure` — с кастомным сообщением
- `RateLimitFailure` — "Превышен лимит. Обновите подписку"
- `SubscriptionRequiredFailure` — "Функция доступна по подписке Premium"

#### Result Pattern

Sealed-класс `Result<T>` с подтипами `Success<T>` и `Error<T>`. Extension-методы: `dataOrNull`, `failureOrNull`, `when(success, error)`.

### 4.3 Дизайн-система

#### Цветовая палитра (AppColors — ~90 определений)

**Luxury Core Palette**:
- `noir950` (#111214) — основной чёрный, сверхтёмный с холодным подтоном
- `porcelain050` (#F8F4EE) — фарфоровый белый, тёплый off-white
- `graphite700` (#343741) — графитовый тёмный
- `graphite500` (#6A707D) — средний серо-синий
- `graphite300` (#B2B8C2) — светлый серый
- `burgundy600` (#7E1F36) — бургундийский, основной акцент бренда
- `champagneGold400` (#C8A97E) — шампань золотой, вторичный акцент
- `sage500` (#6C8B74) — шалфейный зелёный

**Primary**: primary = noir950, secondary = porcelain050, accent = champagneGold400.

**Backgrounds (light)**: background (#FFFFFF), surface (#FAFAFA), surfaceVariant (#F2F2F7)

**Text**: textPrimary (#1A1A1A), textSecondary (#8E8E93), textTertiary (#AEAEB2), textOnPrimary (#FFFFFF), textOnAccent (#FFFFFF)

**Semantic**: error (#B84A4A — приглушённый красный), success (#4F8B66 — лесной зелёный), warning (#BE8A44 — янтарный), info (#4D7AA8 — стальной синий)

**Borders**: border (#E5E5EA), divider (#F2F2F7)

**Shimmer**: shimmerBase (#E0E0E0), shimmerHighlight (#F5F5F5)

**Brand Colors** (20 брендов): befree (#1A1A1A), zarina (#B8860B — золотой), lime (#6B8E23 — оливковый), gloriaJeans (#2E5090 — синий), twelveStoreez (#3C3C3C), oodji (#E91E63 — розовый), sela (#00897B — бирюзовый), loveRepublic (#C62828 — красный), lichi (#D4A373 — песочный), monochrome (#212121), ostin (#009688 — teal), tvoe (#FF6F00 — оранжевый), mango (#2D2D2D), finnFlare (#1565C0 — синий), henderson (#37474F — серо-синий), ekonika (#AD1457 — малиновый), respect (#5D4037 — коричневый), pompa (#880E4F — вишнёвый), charuel (#7B1FA2 — фиолетовый), tezenis (#D50000 — алый)

**Swipe Feedback**: swipeLike (#4ADE80 — зелёный), swipeLikeBg (#2E7D4E), swipeDislike (#F87171 — коралловый), swipeDislikeBg (#9B2D3F), swipeSuperLike (#FFD700 — золотой)

**Context Colour Stories** (для тематических секций):
- Weather: weatherSky (#6B8EAE), weatherSkyLight (#E8F0F6)
- Style DNA: styleDnaGold (#D4AF6E), styleDnaGoldLight (#FAF4EB)
- Shop: shopCool (#8B7EA6), shopCoolLight (#F3F0F8)
- Trends: trendRose (#B67B7B), trendRoseLight (#FAF2F2)
- Calendar: calendarMint (#6BA895), calendarMintLight (#EDF7F4)

**Градиенты** (8 штук):
- `brandGradient` — burgundy600 → #4A1224 (диагональ)
- `warmGradient` — champagneGold400 → #B8956A
- `subtleGradient` — #F8F4EE → #F0EAE0
- `heroGradient` — burgundy600 → #3D0F1E → noir950 (3 стопа: 0.0, 0.6, 1.0)
- `luxuryShimmer` — champagneGold400 → #E8D5B5 → champagneGold400 (шиммер-блик)
- `editorialGradient` — porcelain050 → #F5EDE2 → #EDE3D5
- `burgundyToGold` — burgundy600 → champagneGold400
- `darkHeroGradient` — #2A0F18 → #0A0B0D
- `premiumCta` — noir950 → graphite700

**Dark Theme**:
- darkBackground (#0A0B0D), darkSurface (#131519), darkSurfaceVariant (#1C1F26)
- darkAccent (#D2B186 — тёплое золото), darkTextPrimary (#F0F1F4), darkTextSecondary (#8A8F9B), darkTextTertiary (#5C6170), darkBorder (#262B36)
- Dark context tints: darkWeatherSky (#3A5A78), darkStyleDnaGold (#6E5934), darkShopCool (#4A3F64), darkTrendRose (#6B3F3F), darkCalendarMint (#3A6B5A)

#### Типографика (AppTypography)

**Заголовки (display)**: Playfair Display (Google Fonts) — элегантный serif:
- displayLarge: 40px, w700, letterSpacing -0.8
- displayMedium: 32px, w600, letterSpacing -0.5
- displaySmall: 26px, w600, letterSpacing -0.3

**Body/UI**: SF Pro Text (iOS/macOS), Roboto (Android/Web) с fallback-цепочкой:
- headlineLarge: 22px w600, headlineMedium: 20px w600, headlineSmall: 18px w600
- titleLarge: 17px w600, titleMedium: 15px w600, titleSmall: 13px w600
- bodyLarge: 17px w400, bodyMedium: 15px w400, bodySmall: 13px w400
- labelLarge: 15px w600, labelMedium: 12px w600, labelSmall: 11px w500

**Специальные стили**:
- `price` — SF Mono / Roboto Mono, 16px w600, tabularFigures
- `priceOld` — 14px w400, lineThrough (зачёркнутая старая цена)
- `priceDiscount` — 16px w600 (цена со скидкой)
- `editorial` — Playfair Display Italic, 14px w400, height 1.6 (для цитат/советов)
- `overline` — 10px w600, letterSpacing 2.0 (маленькие категории: "EDITORIAL MOODBOARD")

#### Анимации (AppMotion)

**Длительности**:
- `quick` / `fast` — 140ms (микро-взаимодействия)
- `regular` / `medium` — 240ms (обычные переходы)
- `emphasis` / `slow` — 360ms (акцентированные)
- `sheetEnter` — 340ms (появление bottom sheet)
- `sheetExit` — 260ms (скрытие bottom sheet)
- `pageTransition` — 350ms (переходы между страницами)
- `sectionEntrance` — 420ms (появление секций)

**Кривые анимации**:
- `enterCurve` — Curves.easeOutCubic
- `exitCurve` — Curves.easeInCubic
- `emphasized` — Cubic(0.2, 0.0, 0.0, 1.0) — Material 3 emphasized motion
- `sheetCurve` — Cubic(0.0, 0.0, 0.2, 1.0)

**Spring-анимации** (кастомный `_SpringCurve` на базе `SpringSimulation`):
- `spring` — mass:1, stiffness:300, damping:22 — для кнопок, карточек, навбара (лёгкий overshoot)
- `springSnap` — mass:1, stiffness:500, damping:28 — быстрый snap для toggle/select
- `springGentle` — mass:1, stiffness:180, damping:20 — для page transitions, sheets
- `springDramatic` — mass:1.2, stiffness:150, damping:16 — для onboarding, celebrations

**Scale/Opacity при нажатии**:
- `pressedScale` — 0.96 (уменьшение при press)
- `hoverScale` — 0.985 (уменьшение при hover)
- `pressedOpacity` — 0.88
- `hoverOpacity` — 0.96
- `sectionSlideOffset` — Offset(0, 0.05)

#### Тени (AppShadows)

**Light Mode** (двухслойные, с бургундийским оттенком):
- `card` — noir950 alpha 0.06, blur 12, offset(0,4) + burgundy600 alpha 0.03, blur 24, offset(0,8)
- `cardElevated` — noir950 alpha 0.10, blur 24, offset(0,8) + burgundy600 alpha 0.06, blur 40, offset(0,16)
- `hero` — noir950 alpha 0.18, blur 32, offset(0,12) + burgundy600 alpha 0.08, blur 48, offset(0,24)
- `bottomNav` — noir950 alpha 0.08, blur 20, offset(0,-4)
- `modal` — noir950 alpha 0.20, blur 40, offset(0,-12)
- `button` — noir950 alpha 0.12, blur 12, offset(0,4)
- `glow` — burgundy600 alpha 0.25, blur 32, spreadRadius -4
- `subtle` — noir950 alpha 0.04, blur 8, offset(0,2)

**Dark Mode** (глубокие с бургундийским свечением "smolder"):
- `darkCard(contextColor)` — context alpha 0.08 + noir950 alpha 0.6
- `darkCardElevated` — burgundy600 alpha 0.08 + noir950 alpha 0.7
- `darkHero` — burgundy600 alpha 0.15, blur 48 + noir950 alpha 0.8
- `darkGlow` — тройной слой: burgundy alpha 0.12, gold alpha 0.06, noir alpha 0.5
- `darkBottomNav` — noir alpha 0.7, blur 28 + burgundy alpha 0.06
- `darkSmolder` — burgundy alpha 0.18, blur 40 (тлеющее свечение)

#### Отступы (AppSpacing)

Масштабная система: xs=4, sm=8, md=16, lg=24, xl=32, xxl=48, xxxl=64
Screen padding: 20px, card padding: 16px, section spacing: 32px
Border radii: sm=8, md=12, lg=16, xl=20, full=999 (pill)
Предготовые SizedBox: vXs, vSm, vMd, vLg, vXl, vXxl (вертикальные), hXs, hSm, hMd, hLg (горизонтальные)
Предготовые EdgeInsets: screenH (horizontal 20), screenAll (all 20)

### 4.4 Навигация и роутинг

`go_router` с двумя NavigatorKey (root и shell).

**Guards** (redirect-логика):
1. Если онбординг не пройден → `/onboarding`
2. Если пройден, но не авторизован → `/login`
3. Если авторизован и на login/register/onboarding → `/home`

**Маршруты**:

| Путь | Страница | Переход |
|------|----------|---------|
| `/login` | LoginPage | fadeThrough |
| `/register` | RegisterPage | sharedAxisVertical |
| `/forgot-password` | ForgotPasswordPage | sharedAxisVertical |
| `/onboarding` | OnboardingPage | fadeThrough |
| **ShellRoute** (с bottom nav): | | |
| `/home` | HomePage | NoTransition |
| `/explore` | SwipeDiscoveryPage | NoTransition |
| `/discover` | ExplorePage | NoTransition |
| `/shop` | MarketplaceSearchPage | NoTransition |
| `/stylist` | AiStylistPage | NoTransition |
| `/wardrobe` | WardrobePage | NoTransition |
| `/profile` | ProfilePage | fadeThrough |
| **Standalone routes**: | | |
| `/outfit/:id` | OutfitDetailPage | containerTransform |
| `/product/:id` | ProductDetailPage | containerTransform |
| `/subscription` | SubscriptionPage | sharedAxisVertical |
| `/premium` | redirect → /subscription | — |
| `/weekly-recap` | WeeklyRecapPage | modalSheet |
| `/outfit-calendar` | OutfitCalendarPage | modalSheet |

**Bottom Navigation Bar** (`ShellScaffold`):

5 вкладок с spring-анимированными иконками (Iconsax):
1. **Главная** (home_2 / home_15) — `Iconsax.home_2`
2. **Подбор** (discover_1 / discover) — `Iconsax.discover_1`
3. **Стилист** (magic_star / magicpen) — центральная, с градиентным фоном burgundy→gold при активности
4. **Магазин** (bag_2 / bag5) — `Iconsax.bag_2`
5. **Гардероб** (archive_1 / archive5) — `Iconsax.archive_1`

Каждая иконка имеет:
- Spring scale-анимацию при нажатии (0.82 → 1.0 с пружиной)
- Точечный индикатор (4px круг) для обычных вкладок
- Градиентный контейнер для центральной (Стилист)
- Индивидуальную haptic-обратную связь (tabHome=selectionClick, tabStylist=mediumImpact)

### 4.5 Анимации переходов

**fadeThrough**: opacity (задержка 0.3→1.0 easeOut) + scale (0.92→1.0 emphasized), 350ms вход / 250ms выход

**sharedAxisVertical**: slide вверх (0.08→0.0 emphasized) + fade (задержка 0.1→0.7 easeOut), 350ms / 280ms

**containerTransform**: scale (0.85→1.0 emphasized) + fade (0.0→0.6 easeOut), 400ms / 350ms

**modalSheet**: slide снизу (0→0 sheetCurve), 340ms вход / 260ms выход, полупрозрачный барьер (Colors.black54), dismissible

### 4.6 Сетевой слой

**ApiClient** (Dio):
- baseUrl из `ApiConstants.baseUrl` (переопределяется `--dart-define`)
- Headers: `Content-Type: application/json`, `Accept: application/json`
- Interceptors: `AuthInterceptor` + `LogInterceptor` (только debug)
- Методы: `get`, `post`, `put`, `delete`, `upload` (FormData для multipart)
- При инициализации сохраняет `base_url` в Hive для использования в token refresh

**AuthInterceptor**:
- На каждый запрос: извлекает `access_token` из Hive → добавляет `Authorization: Bearer {token}`
- При 401: вызывает `_refreshToken()` через `POST /auth/refresh` с `refresh_token`
- При успешном refresh: обновляет оба токена в Hive, ретрит оригинальный запрос
- При неудачном refresh: пропускает ошибку далее

### 4.7 Dependency Injection

GetIt (Service Locator) с ручной регистрацией в `injection.dart`.

**Hive Boxes** (открываются при старте): `auth`, `settings`, `cache`

**Регистрации** (все lazySingleton кроме Bloc'ов — factory):
- ApiClient (singleton)
- Auth: RemoteDS → LocalDS → RepositoryImpl → LoginUseCase → RegisterUseCase → AuthBloc
- Home: RemoteDS → RepositoryImpl → HomeBloc
- Wardrobe: RemoteDS → RepositoryImpl → WardrobeBloc
- Explore: ExploreBloc (без datasource, mock-данные)
- SwipeDiscovery: SwipeDiscoveryBloc (без datasource, mock-данные)
- Marketplace: RemoteDS → RepositoryImpl → MarketplaceBloc
- Profile: ProfileRemoteDataSource
- Onboarding: OnboardingBloc (без datasource)
- AI Stylist: RemoteDS → RepositoryImpl → SendMessageUseCase → AiStylistBloc

### 4.8 Сервисы

**ConnectivityService** (singleton):
- Мониторит сеть через `connectivity_plus`
- Стрим `onStatusChanged` для реактивных UI
- Проверяет mobile, wifi, ethernet
- Используется `OfflineBanner` и `OfflineScreen` виджетами

**NotificationService**:
- Инициализация `flutter_local_notifications` (Android @mipmap/ic_launcher, iOS без auto-permissions)
- `requestPermission()` — запрос разрешения через `permission_handler`
- `registerDeviceToken()` — генерирует локальный токен, отправляет `POST /notifications/register-device`
- Повторная регистрация при следующем запуске, если первая не удалась

**SubscriptionService**:
- Три плана: `free`, `premium`, `pro` (enum `SubscriptionPlan`)
- Хранит в Hive `settings` box
- Лимиты для каждого плана:

| | Free | Premium | Pro |
|---|---|---|---|
| Образов/день | 5 | ∞ | ∞ |
| Свайпов/день | 10 | ∞ | ∞ |
| AI-сообщений/день | 3 | 15 | ∞ |
| Вещей в гардеробе | 20 | 200 | ∞ |
| Капсул | 0 | 5 | ∞ |
| AI-стилист | Да | Да | Да |
| Style DNA | Нет | Да | Да |
| Виртуальная примерка | Нет | Нет | Да |
| Погодные рекомендации | Нет | Да | Да |
| Без рекламы | Нет | Да | Да |

- `syncPlanFromBackend(planName)` — синхронизация плана с бэкенда (вызывается при app resume)
- `canUseFeature(feature)`, `isWithinDailyLimit(resource, count)` — проверки доступа

**AppHaptics**:
- 14 типов тактильной обратной связи:
  - `tap` — light, `select` — selection, `confirm` — medium, `success` — heavy
  - `swipe` — selection, `error` — heavy, `navigate` — light, `save` — medium
  - `milestone` — heavy → medium (100ms) → light (200ms) — каскадный паттерн
  - `tabHome/Discover/Shop/Wardrobe` — selection, `tabStylist` — medium (акцент)
  - `swipeLike` — medium, `swipeDislike` — light, `swipeSuperLike` — heavy, `swipeUndo` — selection

### 4.9 Features

#### Auth (Авторизация)

**auth_entity**: `AuthTokens` (accessToken, refreshToken), `AuthResult` (user, tokens)

**auth_remote_datasource**: `POST /auth/login` (email, password), `POST /auth/register` (email, password, name), `GET /auth/me`

**auth_local_datasource**: Hive box `auth` — `saveTokens()`, `getTokens()`, `clearTokens()`, `isLoggedIn()`

**auth_repository_impl**: объединяет remote + local, при логине/регистрации сохраняет токены

**login_usecase / register_usecase**: простые use case с Result<AuthResult>

**AuthBloc**: events — CheckAuthStatus, LoginRequested, RegisterRequested, LogoutRequested, ClearError
States — AuthInitial, AuthLoading, Authenticated(user), Unauthenticated, AuthError(message)

**LoginPage**: форма email + password, анимированные поля, ссылка на register/forgot-password, валидация

**RegisterPage**: email + password + name, переход к login после успеха

**ForgotPasswordPage**: поле email, кнопка "Восстановить"

#### Onboarding (Онбординг — 9 шагов)

**OnboardingBloc**: управляет шагами (step index), сохраняет данные профиля

Шаги онбординга:
1. **WelcomeStep** — приветствие, описание возможностей
2. **GenderAgeStep** — выбор пола (male/female/unisex) и возраста
3. **BodyParamsStep** — рост, вес, тип фигуры
4. **StylePreferencesStep** — выбор любимых стилей (Casual, Smart-casual, Streetwear и т.д.)
5. **ColorPreferencesStep** — выбор предпочитаемых цветов
6. **BudgetStep** — выбор уровня бюджета (Эконом, Средний, Премиум)
7. **CityStep** — указание города (для погоды)
8. **MarketplaceStep** — выбор предпочитаемых маркетплейсов из 20
9. **RegisterStep** — создание аккаунта (email + password)

После завершения: сохраняет `onboarding_completed: true` в Hive, отправляет профиль на бэкенд

#### Home (Главная страница)

**HomeBloc**: events — LoadHome, RefreshHome, LoadMoreFeed, ToggleSaveOutfit, ApplyFeedFilters, ClearFeedFilters
States — HomeInitial, HomeLoading, HomeLoaded(homeData, filters, snackMessage), HomeError(message)

**home_entity**: `HomeData` — outfitOfDay, alternatives, feed, weather, isLoadingMore, hasMoreFeed, feedPage
`FeedFilters` — occasion, style, season, bodyType

**home_remote_datasource**: `GET /outfits/today`, `GET /outfits/feed` с пагинацией и фильтрами, `POST /outfits/{id}/save`, `DELETE /outfits/{id}/save`

**HomePage UI**:
- **SliverAppBar** (float+snap): логотип "Dresser" (Playfair Display), streak badge, profile icon
- **Quick Actions** — 3 gradient tiles: Календарь (sky blue), Style DNA (burgundy), Итоги (gold)
- **Editorial tip** — ежедневный совет по стилю (сезонный, с вертикальной burgundy→gold полоской)
- **Quick Filters** — горизонтальный scroll с 4 фильтрами (Повод, Стиль, Сезон, Фигура) + сброс
- **Weather Card** — температура, рекомендация по одежде
- **Hero Carousel** — PageView с parallax+rotateY+scale анимациями, outfit карточки
- **Page Indicator** — WormEffect dots (burgundy600)
- **Editorial Moodboard** — MasonryGridView (staggered grid 2 columns, переменные aspect ratio)
- **Infinite scroll** — подгрузка ленты при приближении к концу (400px threshold)
- **Pull-to-refresh** — RefreshIndicator с burgundy accent
- **Shimmer loading** — HomeSkeletonView
- **Empty state** — FashionIllustrations (SVG vector)

**HeroOutfitCard**: карточка образа с полноэкранным изображением, градиентным оверлеем, стилем/сезоном badges, кнопкой сохранения (animated heart), premium card mode

**FeedOutfitCard**: компактная карточка для masonry grid с закруглёнными углами, тенями, тапом для перехода в /outfit/:id

#### Swipe Discovery

**SwipeDiscoveryBloc**: загрузка стопки карточек, обработка свайпов (like/dislike/superlike/undo), батчевая отправка на бэкенд

**SwipeDiscoveryPage**: стек карточек с drag-to-swipe, overlay'и (LIKE зелёный / NOPE красный / SUPER LIKE золотой), кнопки действий внизу, haptic feedback

**SwipeCard**: карточка с изображением образа, градиентный низ с информацией, parallax-эффект при драге

#### AI Stylist (Чат со стилистом)

**chat_entity**: `ChatMessage` (id, text, isUser, timestamp, products), `ChatSession` (id, messages)

**ai_stylist_remote_datasource**: `POST /stylist/chat` (session_id, message, user_context)

**send_message_usecase**: отправка сообщения с пользовательским контекстом

**AiStylistBloc**: events — SendMessage, LoadSession, ClearChat
States — AiStylistInitial, AiStylistLoading, AiStylistLoaded(messages, isTyping)

**AiStylistPage**: чат-интерфейс с пузырьками сообщений, suggestion chips, typing indicator

**Виджеты чата**:
- `ChatMessageBubble` — пузырь сообщения (пользователь справа / AI слева), markdown, встроенные карточки товаров
- `SuggestionChips` — предзаданные запросы ("Что надеть на свидание?", "Подбери casual look")
- `TypingIndicator` — три анимированных точки (sequential pulse)

#### Marketplace (Поиск товаров)

**marketplace_remote_datasource**: `GET /marketplace/search` (query, filters), `GET /marketplace/similar/{id}`, `GET /products/{id}`, `GET /products/{id}/price-history`

**MarketplaceBloc**: events — SearchProducts, LoadMore, LoadProductDetail, ToggleSaveProduct
States — MarketplaceInitial, Searching, SearchResults, ProductDetailLoaded

**MarketplaceSearchPage**: поле поиска, grid товаров, фильтры (бренд, цена, размер)

**ProductDetailPage**: полноэкранное изображение, галерея, цена (current + old + скидка %), рейтинг, описание, кнопка "Купить" (deep link), похожие товары, график истории цен (PriceChart)

#### Wardrobe (Гардероб)

**wardrobe_remote_datasource**: CRUD для `GET/POST /wardrobe`, `GET/POST /wardrobe/capsules`, `POST /wardrobe/upload` (image), `GET /wardrobe/calendar`

**WardrobeBloc**: events — LoadWardrobe, AddItem, RemoveItem, CreateCapsule, LoadCalendar
States — WardrobeInitial, WardrobeLoading, WardrobeLoaded(items, capsules)

**WardrobePage**: вкладки (Все, Категории, Капсулы), grid вещей с фото, кнопка "+" для добавления из камеры/галереи (ImagePicker)

**OutfitCalendarPage**: месячный календарь с запланированными образами, отметки дней

**Виджеты**: `WardrobeItemCard` (фото, категория, бренд), `CapsuleCard` (название, 4-фото превью, счётчик)

#### Profile (Профиль)

**ProfilePage**: аватар, имя, email, подписка, статистика (дни активности, образы, гардероб), Style DNA карточка, настройки (тема, город, уведомления), кнопки (подписка, правовая информация, выход)

**SubscriptionPage**: сравнение планов, текущий план, кнопки покупки, список преимуществ

**WeeklyRecapPage**: еженедельная статистика (образы, свайпы, AI сообщения, streak), визуализации

**LegalPage**: пользовательское соглашение, политика конфиденциальности (WebView/URL)

**Виджеты**:
- `StyleDnaCard` — радарная диаграмма стилевого профиля (custom CustomPainter)
- `StyleRadarChart` — 6-осевая диаграмма (casual, elegant, streetwear, minimal, boho, classic)
- `SubscriptionCard` — карточка текущего плана с gradient background

#### Explore

**ExploreBloc**: загрузка трендов, категорий, рекомендаций

**ExplorePage**: поиск + категории + тренды

**Виджеты**: `TrendCard` (трендовый образ), `SearchBarWidget` (поисковая строка)

#### Outfit Detail

**OutfitDetailPage**: полноэкранный образ, AI-описание, список предметов (items), для каждого item — похожие товары с маркетплейсов, кнопка сохранения, шаринг

### 4.10 Shared-слой

#### Модели данных (Dart)

**UserModel**: id, email, name, avatarUrl, profile (UserProfile), subscription (SubscriptionPlan), createdAt
**UserProfile**: gender (male/female/unisex), age, height, weight, bodyType, favoriteStyles[], favoriteColors[], dislikedStyles[], budgetLevel, city, marketplaces[]

**ProductModel**: id, externalId, marketplace (enum 20 значений), name, imageUrl, images[], price, originalPrice, rating, reviewCount, brand, category, gender, season, attributes (color, material), size, inStock, deepLink, similarityScore, isSaved. Computed: discountPercent, color, material.

**OutfitModel**: id, imageUrl, style, season, gender, description, aiDescription, colors[], items (OutfitItemModel[]), compatibilityScore, qualityScore, qualityGrade, occasion, bodyTypeTags[], weatherConditions, materials[], isAnalyzed, isSaved, createdAt
**OutfitItemModel**: id, category, name, imageUrl, color, material, fit, boundingBox (для crop), similarProducts[]

**WeatherModel**: temperature, feelsLike, humidity, windSpeed, description, icon, city, hasRain, hasSnow. Computed: recommendation (текст на русском в зависимости от температуры), temperatureFormatted ("+15°")

#### Виджеты (24 штуки)

| Виджет | Назначение |
|--------|-----------|
| `AppCachedImage` | Кэшированное изображение с shimmer placeholder, error state, border radius |
| `AnimatedHeartButton` | Анимированное сердце (scale bounce + color transition) для сохранения |
| `WeatherCard` | Карточка погоды с иконкой, температурой, рекомендацией по одежде |
| `SectionHeader` | Заголовок секции с overline + display style |
| `PaywallModal` | Модальное окно paywall с описанием преимуществ Premium/Pro |
| `OfflineScreen` | Полноэкранное состояние "нет сети" с retry |
| `ProductCard` | Карточка товара: фото, цена, бренд, marketplace badge, скидка |
| `MarketplaceBadge` | Бейдж маркетплейса (цветной по бренду) |
| `OfflineBanner` | Всплывающий баннер "Нет подключения" сверху экрана |
| `AppScreenState` | Loading / Error / Empty state wrapper |
| `ScrollTiltCard` | Карточка с 3D tilt-эффектом при скролле (Matrix4 transform) |
| `AnimatedStreakBadge` | Бейдж серии (fire icon + число) с pulse-анимацией |
| `FashionIllustrations` | SVG vector-иллюстрации для empty states (6 типов: noResults, error, emptyWardrobe, ...) |
| `SkeletonLoader` | Shimmer-скелетоны для loading state (различные формы: card, text, circle) |
| `DresserLoading` | Фирменный индикатор загрузки (rotating logo с shimmer gradient) |
| `AppTapScale` | Универсальный wrapper: scale-down при нажатии (spring animation) |
| `GlassContainer` | Стеклянный контейнер с blur (glassmorphism) |
| `SwipeResultOverlay` | Оверлей LIKE/NOPE/SUPER LIKE при свайпе (scale + fade + gradient) |
| `AppEntrance` | Entrance-анимация (slide up + fade in с задержкой) для секций |
| `ConfettiBurst` | Конфетти-анимация для celebrations (случайные частицы, гравитация) |
| `TextureOverlay` | Текстурный оверлей (зернистость, линейные паттерны) для luxury feel |
| `OutfitCard` | Универсальная карточка образа для списков |
| `PremiumCardMode` | Enum + helper для определения визуального режима карточки (default, editorial, magazine, cinematic, minimal) |
| `PriceChart` | График истории цен (CustomPainter, линейный с заливкой) |

---

## 5. Backend — Python FastAPI

### 5.1 Точка входа Backend

`backend/main.py` — FastAPI приложение с lifespan:

**Startup**:
1. `_ensure_db_tables()` — создание таблиц SQLAlchemy (idempotent)
2. `_ensure_qdrant_collections()` — создание 4 коллекций в Qdrant (product_embeddings, outfit_embeddings, fashion_knowledge, user_taste), все с размером 768 и Distance.COSINE
3. `_init_fashion_rag()` — фоновая инициализация RAG knowledge base (если пуста)

**Middleware** (в порядке обработки):
1. `CORSMiddleware` — разрешены origins: drssr.ru, www.drssr.ru, localhost:3000
2. `TrustedHostMiddleware` — whitelist хостов из `ALLOWED_HOSTS`
3. `observability_middleware` — JSON logging, request IDs, abuse detection, rate limiting
4. `metrics_middleware` — Prometheus counters/histograms

**Health endpoints**:
- `GET /health` — простой `{"status": "ok"}`
- `GET /health/ready` — проверка Database + Redis + Qdrant + S3 (degraded/ready)
- `GET /metrics` — Prometheus формат

**Routers** (все под `/api/v1`):
auth, billing, outfit, weather, wardrobe, search, ingestion (scraper), ai, compliance, stylist, notification

### 5.2 Сервисы Backend

#### Auth Service (436 строк)

- `POST /auth/register` — регистрация (email, password, name), bcrypt hash, JWT выдача
- `POST /auth/login` — аутентификация, access + refresh tokens
- `POST /auth/refresh` — ротация refresh token (old blacklisted в Redis)
- `GET /auth/me` — профиль текущего пользователя
- `PUT /auth/me/profile` — обновление профиля (gender, age, height, weight, body_type, style_preferences, budget, city, marketplaces)
- `GET /auth/me/style-dna` — стилевой профиль (радарные данные)
- `GET /auth/me/stats` — статистика (days_active, total_outfits, wardrobe_size, swipes, ai_messages)
- `GET /auth/me/achievements` — достижения пользователя
- `GET /auth/me/streak` — текущая серия дней
- `POST /auth/me/activity` — регистрация ежедневной активности (обновление streak)
- `DELETE /auth/me` — удаление аккаунта (GDPR)

JWT: HS256, access 30 min, refresh 30 days, ротация + blacklist в Redis.

#### AI Service (803 строки)

- `GET /ai/models` — каталог доступных AI-моделей
- `POST /ai/route` — маршрутизация AI-запроса по tier (cheap/default/high_quality)
- `GET /ai/prompts` — реестр промптов
- `POST /ai/eval` — оценка качества AI-ответа
- `GET /ai/ranking` — ранкинг AI-событий
- `GET /ai/embedding-drift` — мониторинг дрифта эмбеддингов
- `GET /ai/style-dna/{user_id}` — Style DNA по user_id
- `POST /ai/virtual-tryon` — виртуальная примерка (внешний API)

Три tier'а моделей: cheap (mistral-7b), default (qwen2.5-7b), high_quality (llama-3.1-8b)

#### Billing Service (313 строк)

- `POST /subscription/create` — создание платежа через YooKassa
- `POST /subscription/webhook` — webhook от YooKassa
- `GET /subscription/status` — статус подписки
- `POST /subscription/verify` — верификация платежа
- `POST /subscription/rustore-verify` — верификация RuStore (stub)

Цены: Premium 449 ₽/мес, Pro 899 ₽/мес. Trial: 7 дней.

#### Outfit Service (~2010 строк — самый большой сервис)

- `POST /outfits/impressions` — запись impression events
- `GET /outfits/today` — образ дня (с учётом погоды, стиля, фигуры)
- `GET /outfits/explore` — лента образов для explore
- `GET /outfits/feed` — персонализированная лента с пагинацией и фильтрами
- `GET /outfits/{id}` — детали образа
- `POST /outfits/{id}/save` / `DELETE /outfits/{id}/save` — сохранение/удаление
- `GET /outfits/{id}/shop-the-look` — shop-the-look (похожие товары для каждого item)
- `POST /outfits/{id}/affiliate-track` — трекинг аффилиатных кликов
- `POST /outfits/analyze` — анализ образа AI (style, colors, materials, compatibility)
- `POST /outfits/share-look` — генерация share-ссылки
- `GET /outfits/similar-products/{item_id}` — похожие товары
- `POST /outfits/swipe/batch` — батчевая отправка свайпов
- `GET /outfits/swipe/stats` — статистика свайпов
- `GET /outfits/weekly-recap` — еженедельный отчёт
- `POST /outfits/generate` — AI-генерация образа
- `POST /outfits/compose` — композиция образа из элементов

Включает Fashion RAG: retrieval-augmented generation из knowledge base `fashion_knowledge` в Qdrant.

#### Scraper Service (~1474 строки)

- Celery задачи для скрапинга 20 маркетплейсов
- **Ночной оркестратор** (WB Night Ops): cron 3:30, SLA 120 мин
- **Дневной скрапер**: cron */1 час
- Scrapers для каждого бренда: WB, Ozon, Lamoda, Pinterest, + отдельные scrapers в `brands/`
- Circuit breaker, dead letter queue, метрики
- Post-run: quality check, dataset building, embedding drift check, ranking export
- Shadowsocks SOCKS5 прокси для обхода блокировок
- `POST /ingestion/trigger` — ручной триггер (admin token)
- `GET /ingestion/metrics` — метрики скрапинга
- `GET /ingestion/status` — статус задач

#### Search Service (~977 строк)

- `GET /marketplace/search` — гибридный поиск: keyword (PostgreSQL full-text) + semantic (Qdrant vector) + RRF fusion
- `GET /marketplace/similar/{id}` — похожие товары через Fashion-CLIP embeddings
- `POST /marketplace/visual-search` — поиск по фото (embed image → Qdrant → products)
- `GET /marketplace/detect-items` — обнаружение предметов на фото (Vision API)
- `GET /products/{id}` — детали товара
- `GET /products/{id}/price-history` — история цен
- `POST /marketplace/match-outfit` — match товаров к образу

Использует Fashion-CLIP (768-dim) embeddings через embedding_gateway.

#### Stylist Service (583 строки)

- `POST /stylist/chat` — отправка сообщения AI-стилисту
- `GET /stylist/sessions` — список сессий
- `GET /stylist/sessions/{id}` — сообщения сессии
- `POST /stylist/upload-image` — загрузка фото в S3 для контекста
- `POST /stylist/suggest-products` — подбор товаров через embeddings

Стилист использует prompt_registry для структурированных промптов с контекстом пользователя (стиль, фигура, погода).

#### Wardrobe Service (~1116 строк)

- `GET /wardrobe` — список вещей пользователя
- `POST /wardrobe` — добавление вещи (category, name, brand, color, season, image upload)
- `PUT /wardrobe/{id}` — обновление
- `DELETE /wardrobe/{id}` — удаление
- `GET /wardrobe/capsules` — капсульные коллекции
- `POST /wardrobe/capsules` — создание капсулы
- `GET /wardrobe/saved-products` — сохранённые товары
- `POST /wardrobe/compose` — AI-компоновка образа из гардероба
- `GET /wardrobe/gaps` — AI-анализ пробелов в гардеробе
- `GET /wardrobe/calendar` — календарь запланированных образов
- `POST /wardrobe/calendar` — планирование образа на дату

Вещи индексируются в Qdrant для семантического matching при compose.

#### Weather Service (153 строки)

- `GET /weather` — текущая погода по координатам или городу
- Провайдеры: Open-Meteo (бесплатный) / OpenWeatherMap (по API key)
- Redis кеш (TTL 30 мин)

#### Notification Service (84 строки)

- `POST /notifications/register-device` — регистрация device token (platform: ios/android)
- `DELETE /notifications/unregister-device` — удаление
- `PushService` — отправка push-уведомлений

#### Compliance Service (119 строк)

- `GET /compliance/checklist` — чеклист compliance
- `POST /compliance/retention-run` — запуск retention policy (удаление старых данных, admin token)
- PII retention: 365 дней, analytics retention: 180 дней

### 5.3 Модели данных (SQLAlchemy)

18 моделей в `shared/models/`:

| Модель | Назначение |
|--------|-----------|
| `User` | Пользователь (id, email, hashed_password, name, avatar_url, subscription_plan, created_at) |
| `UserProfile` | Профиль (gender, age, height, weight, body_type, style_preferences JSON, budget_level, city, marketplaces JSON) |
| `MarketplaceProduct` | Товар (external_id, marketplace, name, image_url, images JSON, price, original_price, rating, review_count, brand, category, gender, season, attributes JSON, size, in_stock, deep_link, embedding vector) |
| `PriceHistory` | История цен (product_id, price, recorded_at) |
| `Outfit` | Образ (image_url, style, season, gender, description, ai_description, colors JSON, compatibility_score, quality_score, quality_grade, occasion, body_type_tags JSON, weather_conditions JSON, materials JSON, is_analyzed) |
| `OutfitItem` | Элемент образа (outfit_id, category, name, image_url, color, material, fit, bounding_box JSON) |
| `WardrobeItem` | Вещь в гардеробе (user_id, category, name, brand, color, season, image_url) |
| `Capsule` | Капсула (user_id, name, description, item_ids JSON) |
| `SavedLook` | Сохранённый образ (user_id, outfit_id) |
| `SavedProduct` | Сохранённый товар (user_id, product_id) |
| `PlannedOutfit` | Запланированный образ (user_id, outfit_id, date) |
| `Subscription` | Подписка (user_id, plan, status, started_at, expires_at, trial_end) |
| `Payment` | Платёж (user_id, amount, currency, status, provider, external_id) |
| `ImpressionEvent` | Impression (user_id, outfit_id, event_type, timestamp) |
| `SwipeReaction` | Свайп (user_id, outfit_id, reaction: like/dislike/superlike, timestamp) |
| `UserStreak` | Серия дней (user_id, current_streak, max_streak, last_active_date) |
| `UserAchievement` | Достижение (user_id, achievement_type, unlocked_at) |
| `DeviceToken` | Push-токен (user_id, token, platform, created_at) |
| `UserTasteVector` | Вкусовой вектор (user_id, embedding[768], updated_at) |
| `AiRankingEvent` | Событие AI-ранкинга |
| `AiEvalRating` | Оценка AI-ответа |
| `EmbeddingDriftSnapshot` | Снапшот дрифта эмбеддингов |
| `IngestionRun` | Запуск скрапинга (marketplace, status, counts, timestamps) |
| `IngestionEvent` | Событие скрапинга |
| `OutfitKnowledgeSample` | Знание об образах (для RAG) |

### 5.4 Конфигурация

`shared/config/settings.py` (pydantic-settings, 212 параметров):

- **Database**: DATABASE_URL (asyncpg)
- **Redis**: REDIS_URL
- **JWT**: SECRET, ALGORITHM (HS256), ACCESS 30min, REFRESH 30days, rotation, blacklist
- **Weather**: WEATHER_API_KEY (OWM)
- **Qdrant**: HOST, PORT, PRODUCT_COLLECTION, OUTFIT_COLLECTION
- **Embeddings**: MODEL (Marqo/marqo-fashionSigLIP), DIM (768), GATEWAY_URL
- **S3**: ENDPOINT, ACCESS_KEY, SECRET_KEY, BUCKET
- **AI (multi-provider)**: AI_PROVIDER (gigachat), API_KEY, API_URL, MODEL, GATEWAY_ENABLED, tier routing (cheap/default/high_quality), prompt versions
- **Embedding drift**: sample limits, baseline days, delta thresholds
- **Ingestion**: ADMIN_TOKEN, enabled marketplaces, WB configs (categories, limits, profiles, cron schedules, quality thresholds, night orchestrator, post-run params)
- **Rate limiting**: Redis token-bucket (capacity, refill rate), per-tier (auth, search, ai, ingestion)
- **Security**: TRUSTED_PROXY_CIDRS, ABUSE detection (blocked UAs, path patterns)
- **Compliance**: PII_RETENTION_DAYS (365), ANALYTICS_RETENTION_DAYS (180)
- **Sentry**: DSN, environment, traces sample rate
- **Payments**: YOOKASSA_SHOP_ID, SECRET_KEY, RETURN_URL, prices (449/899 ₽)
- **Affiliates**: WB_TAG, OZON_TAG, LAMODA_TAG
- **Scraper**: PROXY_URL, TIMEOUT, TLS_VERIFY, Shadowsocks config
- **Virtual Try-On**: TRYON_API_URL, TRYON_API_KEY
- **Secret files**: поддержка Docker/K8s secrets (DATABASE_URL_FILE и т.д.)

### 5.5 AI-подсистема

**Prompt Registry** (`prompt_registry.py`): структурированный реестр промптов для всех AI-задач, версионирование (v1, v2, v3), шаблоны с переменными (user_profile, weather, wardrobe_context).

**AI Client** (`ai_client.py`): OpenAI-совместимый клиент для GigaChat, vLLM, Ollama. Tier routing: задачи маршрутизируются на модели разной мощности (outfit generation → high_quality, chat → default, simple → cheap).

**Fashion RAG**: при старте создаётся knowledge base в Qdrant коллекции `fashion_knowledge`. Используется для augmented generation при подборе образов.

**Embedding Drift Monitoring**: периодическая проверка дрифта эмбеддингов (mean norm delta, std norm delta, mean abs delta) с настраиваемыми порогами.

### 5.6 Embedding Gateway

Отдельный сервис (`embedding_gateway/app.py`, свой Dockerfile):
- Модель: Fashion-SigLIP (Marqo/marqo-fashionSigLIP) → fallback на Fashion-CLIP
- Endpoints: `/health`, `/embed/text`, `/embed/image`, `/embed/url`, `/embed/batch-text`
- Выдаёт 768-мерные векторы
- Лимит памяти: 4GB (Docker)
- HuggingFace кеш: маунтится read-only

### 5.7 Скрапинг и ингест

**Celery** (broker: Redis):
- `celery_worker` — выполнение задач скрапинга
- `celery_beat` — cron-планировщик

**Ночной оркестратор** (WB Night):
- Cron: 3:30
- Категории: women_dress, women_blouse, women_jeans, women_skirt, women_coat
- Макс. товаров: 180
- Quality threshold: 0.72
- SLA: 120 мин
- Post-run: dataset build, embedding drift check, ranking export
- Reports: JSON в /app/artifacts/night_runs

**Дневной скрапер**:
- Cron: каждый час (:15)
- Категории: women_dress, women_blouse, women_jeans
- Макс. товаров: 40
- Quality threshold: 0.7

**Circuit breaker**: при 2 подряд заблокированных категориях — остановка.

**Shadowsocks**: опциональный SOCKS5 прокси для обхода IP-блокировок при скрапинге.

### 5.8 Платёжная система

**YooKassa** интеграция:
- Создание платежа с redirect_url
- Webhook обработка (payment.succeeded / payment.canceled)
- Верификация статуса
- Return URL: https://drssr.ru/payment/success

Планы: Premium 449 ₽/мес, Pro 899 ₽/мес, Trial 7 дней.

### 5.9 Middleware и безопасность

**Rate Limiting** (Redis token-bucket):
- Глобальный: 120 tokens, 2/sec refill
- Auth endpoints: 40 tokens, 0.8/sec
- Search: 90 tokens, 1.5/sec
- AI: 30 tokens, 0.5/sec
- Ingestion: 20 tokens, 0.33/sec
- Excluded: /health, /metrics, /docs

**Abuse Protection**:
- Блокировка подозрительных User-Agent (sqlmap, nikto, nmap, masscan, acunetix, zgrab)
- Блокировка path traversal (../, <script>)
- Trusted proxy validation (CIDR whitelist)

**Observability**:
- Структурированное JSON-логирование
- Request ID в каждом запросе
- Sentry error tracking (опционально)
- Prometheus метрики (request count, latency histogram, error rate)

---

## 6. Инфраструктура

### 6.1 Docker Compose

13 сервисов в `docker-compose.yml`:

| Сервис | Образ | Порты | Назначение |
|--------|-------|-------|-----------|
| `postgres` | postgres:16 | 5432 | Основная БД |
| `redis` | redis:7 | 6379 | Кеш, rate limit, Celery broker, JWT blacklist |
| `qdrant` | qdrant/qdrant:latest | 6333, 6334 | Векторная БД для embeddings |
| `minio` | minio/minio:latest | 9000, 9001 | S3-совместимое хранилище для изображений |
| `shadowsocks_client` | teddysun/shadowsocks-libev | 1080 | SOCKS5 прокси для скрапинга |
| `embedding_gateway` | custom build | 8010 | Fashion-CLIP inference |
| `app` | custom build | 8000 | FastAPI приложение |
| `celery_worker` | custom build | — | Воркер для фоновых задач |
| `celery_beat` | custom build | — | Cron-планировщик |
| `prometheus` | prom/prometheus | 9090 | Сбор метрик |
| `grafana` | grafana/grafana | 3000 | Визуализация метрик |
| `llm_gateway` | ollama/ollama | 8001 | Опциональный local LLM (profile: ai) |
| `nginx_gateway` | nginx:stable-alpine | 8080 | Опциональный reverse proxy (profile: edge) |

Volumes: pgdata, redisdata, qdrantdata, miniodata, prometheusdata, grafanadata, ollamadata

### 6.2 Мониторинг

- **Prometheus**: сбор метрик с `/metrics` endpoint (request count, latency, error rate)
- **Grafana**: dashboards для API performance, scraper health, embedding drift
- **Sentry**: error tracking с traces (опционально)
- **RUNBOOK.md**: инструкции по реагированию на инциденты

### 6.3 CI/CD

GitHub Actions (`ci.yml`):
- Flutter: analyze + test
- Backend: ruff lint + pytest
- Migrations: проверка Alembic миграций

### 6.4 API Gateway

Nginx configs: `nginx.conf` (HTTP), `nginx-ssl.conf` (HTTPS), `proxy_params` — reverse proxy для FastAPI.

---

## 7. Модели данных (подробно)

### Marketplace Enum (20 брендов)

| Enum | API Name | Display | URL |
|------|----------|---------|-----|
| befree | befree | Befree | befree.ru |
| zarina | zarina | Zarina | zarina.ru |
| lime | lime | Lime | lime-shop.com |
| gloriaJeans | gloria_jeans | Gloria Jeans | gloria-jeans.ru |
| twelveStoreez | 12storeez | 12 STOREEZ | 12storeez.com |
| oodji | oodji | oodji | oodji.com |
| sela | sela | SELA | sela.ru |
| loveRepublic | love_republic | Love Republic | loverepublic.ru |
| lichi | lichi | LICHI | lichi.com |
| monochrome | monochrome | MONOCHROME | monochrome.ru |
| ostin | ostin | O'STIN | ostin.com |
| tvoe | tvoe | ТВОЕ | tvoe.ru |
| mango | mango | Mango | shop.mango.com/ru |
| finnFlare | finn_flare | FINN FLARE | finn-flare.ru |
| henderson | henderson | Henderson | henderson.ru |
| ekonika | ekonika | Ekonika | ekonika.ru |
| respect | respect | Respect | respect-shoes.ru |
| pompa | pompa | POMPA | pompafashion.ru |
| charuel | charuel | Charuel | charuel.ru |
| tezenis | tezenis | Tezenis | tezenis.com/ru |

---

## 8. API-эндпоинты (полный перечень)

### Auth
| Метод | Путь | Описание |
|-------|------|----------|
| POST | /api/v1/auth/register | Регистрация |
| POST | /api/v1/auth/login | Вход |
| POST | /api/v1/auth/refresh | Обновление токена |
| GET | /api/v1/auth/me | Текущий пользователь |
| PUT | /api/v1/auth/me/profile | Обновление профиля |
| GET | /api/v1/auth/me/style-dna | Style DNA |
| GET | /api/v1/auth/me/stats | Статистика |
| GET | /api/v1/auth/me/achievements | Достижения |
| GET | /api/v1/auth/me/streak | Серия дней |
| POST | /api/v1/auth/me/activity | Запись активности |
| DELETE | /api/v1/auth/me | Удаление аккаунта |

### Outfits
| Метод | Путь | Описание |
|-------|------|----------|
| GET | /api/v1/outfits/today | Образ дня |
| GET | /api/v1/outfits/feed | Лента образов |
| GET | /api/v1/outfits/explore | Explore лента |
| GET | /api/v1/outfits/{id} | Детали образа |
| POST | /api/v1/outfits/{id}/save | Сохранить образ |
| DELETE | /api/v1/outfits/{id}/save | Убрать из сохранённых |
| GET | /api/v1/outfits/{id}/shop-the-look | Shop the Look |
| POST | /api/v1/outfits/{id}/affiliate-track | Affiliate tracking |
| POST | /api/v1/outfits/analyze | AI-анализ |
| POST | /api/v1/outfits/share-look | Share link |
| GET | /api/v1/outfits/similar-products/{item_id} | Похожие товары |
| POST | /api/v1/outfits/swipe/batch | Батч свайпов |
| GET | /api/v1/outfits/swipe/stats | Статистика свайпов |
| GET | /api/v1/outfits/weekly-recap | Еженедельный отчёт |
| POST | /api/v1/outfits/generate | AI-генерация |
| POST | /api/v1/outfits/compose | Композиция |
| POST | /api/v1/outfits/impressions | Impressions |

### Marketplace / Search
| Метод | Путь | Описание |
|-------|------|----------|
| GET | /api/v1/marketplace/search | Поиск товаров |
| GET | /api/v1/marketplace/similar/{id} | Похожие товары |
| POST | /api/v1/marketplace/visual-search | Поиск по фото |
| GET | /api/v1/marketplace/detect-items | Обнаружение предметов |
| POST | /api/v1/marketplace/match-outfit | Match к образу |
| GET | /api/v1/products/{id} | Детали товара |
| GET | /api/v1/products/{id}/price-history | История цен |

### Stylist
| Метод | Путь | Описание |
|-------|------|----------|
| POST | /api/v1/stylist/chat | Отправка сообщения |
| GET | /api/v1/stylist/sessions | Список сессий |
| GET | /api/v1/stylist/sessions/{id} | Сессия |
| POST | /api/v1/stylist/upload-image | Загрузка фото |
| POST | /api/v1/stylist/suggest-products | Подбор товаров |

### Wardrobe
| Метод | Путь | Описание |
|-------|------|----------|
| GET | /api/v1/wardrobe | Список вещей |
| POST | /api/v1/wardrobe | Добавление |
| PUT | /api/v1/wardrobe/{id} | Обновление |
| DELETE | /api/v1/wardrobe/{id} | Удаление |
| GET | /api/v1/wardrobe/capsules | Капсулы |
| POST | /api/v1/wardrobe/capsules | Создание капсулы |
| GET | /api/v1/wardrobe/saved-products | Сохранённые товары |
| POST | /api/v1/wardrobe/compose | AI-компоновка |
| GET | /api/v1/wardrobe/gaps | Пробелы в гардеробе |
| GET | /api/v1/wardrobe/calendar | Календарь |
| POST | /api/v1/wardrobe/calendar | Планирование |

### Weather
| Метод | Путь | Описание |
|-------|------|----------|
| GET | /api/v1/weather | Текущая погода |

### Subscription / Billing
| Метод | Путь | Описание |
|-------|------|----------|
| POST | /api/v1/subscription/create | Создание платежа |
| POST | /api/v1/subscription/webhook | YooKassa webhook |
| GET | /api/v1/subscription/status | Статус подписки |
| POST | /api/v1/subscription/verify | Верификация |
| POST | /api/v1/subscription/rustore-verify | RuStore верификация |

### AI
| Метод | Путь | Описание |
|-------|------|----------|
| GET | /api/v1/ai/models | Каталог моделей |
| POST | /api/v1/ai/route | Маршрутизация |
| GET | /api/v1/ai/prompts | Реестр промптов |
| POST | /api/v1/ai/eval | Оценка ответа |
| GET | /api/v1/ai/ranking | Ранкинг |
| GET | /api/v1/ai/embedding-drift | Дрифт |
| GET | /api/v1/ai/style-dna/{user_id} | Style DNA |
| POST | /api/v1/ai/virtual-tryon | Примерка |

### Notifications
| Метод | Путь | Описание |
|-------|------|----------|
| POST | /api/v1/notifications/register-device | Регистрация |
| DELETE | /api/v1/notifications/unregister-device | Удаление |

### Ingestion
| Метод | Путь | Описание |
|-------|------|----------|
| POST | /api/v1/ingestion/trigger | Ручной запуск |
| GET | /api/v1/ingestion/metrics | Метрики |
| GET | /api/v1/ingestion/status | Статус |

### Compliance
| Метод | Путь | Описание |
|-------|------|----------|
| GET | /api/v1/compliance/checklist | Чеклист |
| POST | /api/v1/compliance/retention-run | Retention policy |

### System
| Метод | Путь | Описание |
|-------|------|----------|
| GET | /health | Health check |
| GET | /health/ready | Readiness check |
| GET | /metrics | Prometheus metrics |

---

## 9. Подписочная модель

### Планы

| Характеристика | Free (Базовый) | Premium (449 ₽/мес) | Pro (899 ₽/мес) |
|----------------|----------------|---------------------|-----------------|
| Образов в день | 5 | Безлимит | Безлимит |
| Свайпов в день | 10 | Безлимит | Безлимит |
| AI-сообщений/день | 3 | 15 | Безлимит |
| Вещей в гардеробе | 20 | 200 | Безлимит |
| Капсульные коллекции | — | 5 | Безлимит |
| AI-стилист | Да | Да | Да |
| Style DNA | — | Да | Да |
| Виртуальная примерка | — | — | Да |
| Погодные рекомендации | — | Да | Да |
| Без рекламы | — | Да | Да |

Пробный период: 7 дней Premium.
Платежи: YooKassa (веб-redirect).
Синхронизация: при app resume — проверка `/auth/me` и обновление локального плана.

---

## 10. Дизайн-система (полное описание)

### Философия

Dresser визуально позиционируется как **luxury fashion magazine** в формате мобильного приложения. Дизайн вдохновлён эстетикой Vogue, Net-a-Porter, Farfetch:
- Минималистичные surfaces с обилием "воздуха"
- Serif-заголовки (Playfair Display) для editorial feel
- Sans-serif body text (SF Pro / Roboto) для readability
- Бургундийный + золото-шампань как brand signature
- Двухслойные тени с цветным (бургундийным) компонентом
- Spring-анимации для тактильности и "живости"
- Тёмная тема с "smolder" свечением (тлеющие бургундийные тени)

### Принципы

1. **Content First** — изображения образов полноэкранные, UI максимально ненавязчив
2. **Motion as Branding** — каждый элемент имеет осмысленную spring/curve анимацию
3. **Haptic Language** — разные типы вибрации для разных действий (свайп ≠ навигация ≠ сохранение)
4. **Context Color Stories** — каждая функциональная зона имеет свой цветовой акцент (weather=sky blue, style dna=gold, shop=cool purple, trends=rose, calendar=mint)
5. **Progressive Disclosure** — paywall как soft-wall, а не hard-block
6. **Accessibility** — Semantics labels на всех интерактивных элементах

### Компонентная иерархия карточек

- **HeroOutfitCard** — полноэкранная, с parallax + rotateY + scale в carousel
- **FeedOutfitCard** — компактная для masonry grid (переменный aspect ratio 0.62–0.76)
- **ProductCard** — товар с ценой, скидкой, marketplace badge
- **SwipeCard** — карточка для Tinder-like свайпа с drag feedback
- **WeatherCard** — компактная карточка погоды
- **QuickActionTile** — gradient tile для быстрых действий
- **CapsuleCard** — 4-фото grid с названием капсулы
- **WardrobeItemCard** — вещь с фото и категорией

### Визуальные эффекты

- **Parallax в hero carousel**: Matrix4 rotateY + scale при свайпе между карточками
- **Spring scale на tab bar**: 0.82→1.0 с пружиной при тапе
- **Entrance animations**: slide up (5% offset) + fade in, staggered по delay
- **Shimmer loading**: base #E0E0E0 → highlight #F5F5F5 (shimmer пакет)
- **Glassmorphism**: blur + alpha container для модальных элементов
- **Confetti burst**: случайные частицы с гравитацией для celebration
- **Texture overlay**: зернистость для luxury feel
- **ScrollTiltCard**: 3D tilt по оси скролла (Matrix4 perspective + rotateX)
- **Animated heart**: bounce scale + color transition при сохранении
- **Streak badge**: pulse glow анимация вокруг fire icon
- **Typing indicator**: 3 точки с sequential opacity pulse

### Dark Mode

Полностью проработанная тёмная тема:
- Background: #0A0B0D → #0B0C0E (почти чёрный с холодным оттенком)
- Surface: #111215 → #131519
- SurfaceVariant: #1A1B1F → #1C1F26
- Accent: #D2B186 (тёплое золото, чуть светлее чем в light)
- Selected nav item: #BF4D66 (бургундийный розовый)
- Тени: глубокие с бургундийным свечением (smolder effect)
- Карточки: тёмные с контекстным цветным свечением
- Bottom nav: noir тень + бургундийный отсвет
- Inputs: darkSurfaceVariant fill, burgundy600 focus border

---

*Документ сгенерирован на основе полного анализа исходного кода проекта Dresser (84 Dart файла frontend, 314 Python файлов backend, 18 SQLAlchemy моделей, 24 shared-виджета, 14 Alembic-миграций, 13 Docker-сервисов).*
