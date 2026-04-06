## Дизайн и продуктовый UX

- **Единые состояния экранов**
  - Ввести reusable-компоненты для состояний:
    - `loading` (шимер / skeleton + короткий текст)
    - `empty` (иллюстрация, заголовок, описание, CTA-кнопка)
    - `error` (иконка/иллюстрация, текст ошибки, кнопка `Повторить`)
    - `offline` (стабильный текст про отсутствие сети + CTA `Попробовать снова`)
  - Обернуть в общий виджет, чтобы использовать на `Home`, `Explore`, `Wardrobe`, `Profile`, `AI Stylist`.
  - Настроить анимации появления/исчезновения состояний (fade/slide).

- **Унификация карточек**
  - Привести к единой сетке отступов/радиусов/типографики:
    - `OutfitCard` (общий виджет, используется на Home/Explore/Wardrobe)
    - `ProductCard` (товары маркетплейса)
    - `TrendCard` (подборки/подборы на Explore)
  - Общие правила:
    - Радиусы: использовать только токены `borderRadiusSm/Md/Lg/Full` из темы.
    - Внутренние отступы: фиксированные шаги `xs/sm/md/lg` из `AppSpacing`.
    - Заголовок, подзаголовок, цена, бейджи — строго по типографическим токенам (см. ниже).
  - Выровнять визуальный вес:
    - единая высота карточек по рядам
    - одинаковая плотность информации (не перегружать одну карточку и не оставлять пустой другую).

- **Sticky headers и контраст секций**
  - На `Home`:
    - Сделать заголовок "Образ дня" sticky на scroll (SliverPersistentHeader).
    - Легко отделить weather-блок и hero-block фоном (`surfaceVariant`) и скругленными контейнерами.
  - На `Explore`:
    - Зафиксировать search bar + фильтры как sticky header.
    - Добавить мягкий фон секции "Тренды сезона" и "Подборки", чтобы блоки читались как капсулы.
  - Единый rhythm отступов между секциями (`sectionSpacing`).

- **Микроанимации CTA**
  - Для основных действий (save/like, фильтр, выбор образа, кнопки "Купить", "Premium"):
    - scale-анимация 0.95–1.0 + лёгкий fade при тапе.
    - единый `HapticFeedback.lightImpact()` на все ключевые tap-ивенты (save, добавить в избранное, смена фильтра).
  - Вынести в общий helper (например, `AppTapEffects`) и использовать на всех кнопках/иконках-действиях.

- **Типографическая система**
  - Зафиксировать 5–6 ключевых текстовых стилей в `AppTypography`:
    - `display` (крупные заголовки, редкие)
    - `headlineLarge/Small`
    - `titleMedium/Small`
    - `bodyMedium/Small`
    - `labelMedium/Small`
  - Для каждого стиля определить:
    - `fontSize`
    - `fontWeight`
    - `height` (line-height)
    - `letterSpacing` (минимальная правка для аккуратного kerning)
  - Перепроверить использование стилей по экранам, убрать “пляску” размеров.

- **Пустые выборки и фильтры**
  - В `Explore` (и позже в других списках):
    - При отсутствии результатов после фильтра/поиска:
      - Показать empty-виджет с текстом вида:  
        "По текущим фильтрам ничего не найдено" + кнопка "Сбросить фильтры".
    - Интегрировать это в общий empty-state компонент.

- **Мягкое приведение всего UI**
  - Перепроверить все иконки (Iconsax) на консистентность (размеры, цвета, использование `withValues(alpha: ...)`).
  - Выровнять цвета для `textSecondary`, `textTertiary`, `divider`, чтобы не было слишком бледных/ярких сочетаний.
  - Добавить единый elevation/тени из `AppShadows` и избегать кастомных “разовых” теней.

- **Motion-spec (единый стандарт “премиум-слоя”)**
  - Цель: любой новый экран должен анимироваться и реагировать на действия одинаково, без “случайных” длительностей/кривых.
  - Источник истины: `AppMotion`, `AppTapScale`, `AppEntrance`, button-темы в `AppTheme`.
  - Правило: запрещены “разовые” значения `milliseconds`, `Curves.*`, `scale/opacity` в фичах, если есть соответствующий токен.

  - **Таблица motion-токенов**

    | Token | Значение | Где использовать | Не использовать |
    |---|---|---|---|
    | `AppMotion.fast` | `140ms` | tap feedback, chip/button state transitions, icon reactions | entrance секций и большие контент-блоки |
    | `AppMotion.medium` | `220ms` | локальные UI-переходы внутри блока (switch карточек, фильтр-состояния) | нажатия (слишком медленно), длинные page transitions |
    | `AppMotion.slow` | `320ms` | редкие, акцентные UI-появления (модальные микро-сцены, highlight) | массовые листовые элементы |
    | `AppMotion.sectionEntrance` | `420ms` | fade/slide появления ключевых секций экрана | tap-feedback и состояния кнопок |
    | `AppMotion.standard` | `easeOutCubic` | базовая кривая для большинства переходов и feedback | драматичные/акцентные появления |
    | `AppMotion.emphasized` | `Cubic(0.2, 0.0, 0.0, 1.0)` | entrance секций, premium reveal-эффект | быстрый отклик по тапу |
    | `AppMotion.pressedScale` | `0.96` | все tappable поверхности через `AppTapScale` | крупные контейнеры с текстом > 3 строки |
    | `AppMotion.hoverScale` | `0.985` | iPad/Desktop hover для карточек/кнопок | touch-only pressed сценарии |
    | `AppMotion.pressedOpacity` | `0.90` | визуальный отклик при нажатии | длительные fade переходы |
    | `AppMotion.hoverOpacity` | `0.96` | мягкий hover hint | pressed-состояния |
    | `AppMotion.sectionSlideOffset` | `Offset(0, 0.05)` | `AppEntrance` для секций Home/Explore/Profile | микроtap-анимации |

  - **Карта применения по компонентам**
    - `Buttons (Filled/Elevated/Outlined/Text/Icon)`:
      - только через `AppTheme` (`overlayColor`, `animationDuration`, `shape`, `textStyle`).
      - локальные `styleFrom` допускаются только для контекстного цвета/размера, без изменения motion-логики.
    - `Tap surfaces` (`cards`, `chips`, `list tiles`, `avatar actions`):
      - оборачивать в `AppTapScale`.
      - единый haptic: `HapticFeedback.lightImpact()`.
    - `Section reveal` (`Home`, `Explore`, `Profile`, далее все новые экраны):
      - использовать `AppEntrance` с каскадом задержек `60ms / 120ms / 180ms / 240ms`.
      - не анимировать каждый элемент списка; анимировать блоки-секции.
    - `Screen states` (`loading/empty/error/offline`):
      - при первом показе экрана — мягкий entrance секции состояния;
      - CTA внутри состояний наследуют button-тему и tap-feedback.

  - **Правила для новых экранов (Definition of Done)**
    - Экран использует минимум 2 секции с `AppEntrance` (каскад).
    - Все интерактивные элементы либо:
      - используют themed Button, либо
      - обернуты в `AppTapScale`.
    - Нет жестко прописанных `Duration(...)` и `Curves.*` в feature-виджетах без обоснования.
    - Empty/Error/Offline состояния построены на общем state-компоненте.
    - Hover/Pressed поведение консистентно на iOS + iPad.

  - **Быстрый шаблон подключения для нового экрана**
    - Шаг 1: разбить экран на 2-4 крупные секции.
    - Шаг 2: обернуть секции в `AppEntrance` (step-delay +60ms).
    - Шаг 3: все tap targets перевести на `AppTapScale` или themed Button.
    - Шаг 4: добавить стандартные `loading/empty/error/offline`.
    - Шаг 5: проверить, что визуально нет “выбивающихся” скоростей/кривых.

---

## Backend: текущий уровень и дальше под парсеры

- **Текущий достигнутый уровень**
  - Поднят стек Docker: `postgres`, `redis`, `qdrant`, `minio`, `app`, `celery_worker`, `celery_beat`.
  - `health` и `readiness`:
    - `GET /health` — базовая проверка API.
    - `GET /health/ready` — проверка DB/Redis/Qdrant/S3.
  - Auth/Outfit/Search:
    - Рабочие endpoints для регистрации/логина/JWT/`/me`.
    - Лента образов `/api/v1/outfits/feed`, `/outfits/today`, `/outfits/{id}`, `/outfits/{id}/save`, `/outfits/generate`.
    - Маркетплейс: `/api/v1/marketplace/search`, `/marketplace/similar`, `/products/{id}/price-history`.
  - Ingestion API:
    - `/api/v1/ingestion/status`
    - `/api/v1/ingestion/pinterest/start`
    - `/api/v1/ingestion/marketplace/start`
    - `/api/v1/ingestion/pipeline/start`
    - `/api/v1/ingestion/price-update/start`
  - Smoke и тесты:
    - `scripts/smoke_api.py` — быстрый end-to-end чек.
    - Тесты для `auth`, `outfit`, `search`, `ingestion` — проходят в контейнере.

- **Что сделать по backend дальше (до и параллельно с парсерами)**
  - **Стейбл dev-конфиг**
    - Отдельный `.env.dev`, `.env.prod` (структура неизменна, но значения разные).
    - Отключение внешних зависимостей (OpenWeather, GigaChat) в dev по условию (fallbackы, уже частично сделано для погоды).
  - **Настройка логирования и мониторинга**
    - Больше структурированных логов для ingestion (pipeline id, marketplace, category, duration).
    - Простой метрик-эндпоинт (кол-во outfitов, products, последнее время ingestion).
  - **Улучшение схем/валидации**
    - Явные pydantic-схемы для всех ответов search/marketplace.
    - Ограничения по длине строк, списков (чтобы не тянуть гигантские payload’ы в клиент).
  - **Роли и лимиты**
    - Минимальный RBAC: free vs premium (лимит запросов на генерацию образов/AI-стилиста).
    - Rate-limit на уровне gateway (можно оставить мягким: только header’ы и базовые ограничения).
  - **Подготовка к продовому деплою**
    - Docker-образы с отдельными `prod`-настройками (без `--reload`, без dev-зависимостей).
    - Базовые health-check команды для оркестратора (Kubernetes/Docker Swarm/Compose Prod).

---

## Парсеры: Pinterest и маркетплейсы

- **Pinterest (образы)**
  - Уже есть:
    - `PinterestScraper` с:
      - пулом `USER_AGENTS`;
      - rate limiting;
      - парсингом JSON-ответа Pinterest (`_parse_pin`);
      - загрузкой изображений, сохранением в S3 (MinIO);
      - генерацией эмбеддингов и сохранением в Qdrant (`outfit_embeddings` коллекция);
    - `ScraperManager.run_pinterest_pipeline` и Celery-таск `scrape_pinterest_task`.
  - Что сделать дальше:
    - “Thin API” над Pinterest ingestion:
      - быстрый endpoint для одноразовой выборки: `POST /api/v1/ingestion/pinterest/start` (уже есть) + UI-контрол в админке.
      - ручка для просмотра статистики: сколько пинов/образов добавлено по категориям.
    - Мягкие ограничения:
      - лимиты на количество пинов в dev (например, не более 50 на категорию).
      - graceful handling блокировок/429 (пауза и повтор, логирование).
    - Связка с recommendation:
      - обеспечить, чтобы новые outfits попадали в `outfits.feed` и использовались мобильным приложением (мигрировать seed’овые + scraped образы в общий pipeline).

- **Маркетплейсы (Wildberries, Ozon, Lamoda и др.)**
  - Уже есть:
    - Scrapers:
      - `WildberriesScraper` с поиском/детализацией товаров, расчётом image URL.
      - `OzonScraper`, `LamodaScraper` (аналогичная логика).
    - `ScraperManager`:
      - `run_marketplace_pipeline` (по маркетплейсу и категориям).
      - `update_prices` (обновление цен, запись в `PriceHistory`).
      - `deduplicate_products` (дедуп по имени/бренду).
    - Celery-таски для:
      - парсинга категорий,
      - обновления цен,
      - генерации эмбеддингов `product_embeddings`.
    - Ingestion API для старта пайплайнов.
  - Что сделать дальше:
    - **Контролируемый запуск ingestion:**
      - Модернизировать endpoint `marketplace/start` так, чтобы можно было:
        - выбирать маркетплейсы и категории;
        - ограничивать количество товаров (наполнение dev/стейджа).
      - Логировать резюме: сколько товаров добавлено, сколько обновлено, ошибки по категориям.
    - **Глубокая интеграция с AI-стилистом:**
      - API для “match outfits → marketplace products”:
        - по embedding образа искать matching товары (через Qdrant коллекцию `product_embeddings`);
        - endpoint вида `/api/v1/marketplace/match-outfit/{outfit_id}`.
      - Использовать это в mobile:
        - на экране подробностей образа подставлять реальные продукты с маркетплейсов.
    - **Resilience и ограничения:**
      - ограничить concurrency/скорость запросов к WB/Ozon/Lamoda, чтобы не попасть под блокировку;
      - добавить retry/timeout-политику и логирование неудачных запросов по категориям.

- **Единый ingestion “контрольный центр”**
  - В backend:
    - уже есть `ScraperManager.get_scraping_status` — развить его до:
      - хранения времени последнего успешного запуска по каждому marketplace и Pinterest;
      - количества записей в БД, новинок за последние N часов.
  - В приложении / админке:
    - минимальная internal-страница (в админном UI или отдельном tool), которая:
      - показывает статус ingestion;
      - позволяет триггерить пайплайны вручную (Pinterest + WB/Ozon/Lamoda);
      - показывает последние ошибки пайплайна.

---

Этот файл — живая дорожная карта для:
- доведения дизайна мобильного приложения до премиального уровня (UX/UI),
- стабилизации и расширения backend (health, ingestion, AI-пайплайны),
- построения полноценных парсеров Pinterest + маркетплейсов с готовностью к продакшен-нагрузке.

