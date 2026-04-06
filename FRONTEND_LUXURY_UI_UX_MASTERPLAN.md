# Dresser Frontend Luxury Masterplan

## 1) Product Vision (Premium Fashion Experience)

- Приложение ощущается как цифровой luxury-бутик: чисто, дорого, тактильно, без визуального шума.
- Каждый экран работает как редакционная страница fashion-журнала: сильная типографика, белое пространство, акценты.
- Каждое действие пользователя дает эмоциональный фидбек: плавный motion, деликатный haptic, умные микровзаимодействия.
- Основная цель UX: минимальные усилия пользователя для получения "идеального образа под фигуру, повод и погоду".

---

## 2) Visual Design System 2.0

## 2.1 Color Architecture

- **Core нейтрали**:
  - `Noir 950`: глубокий почти-черный для premium dark фоновых сцен.
  - `Porcelain 050`: теплый белый для светлой темы.
  - `Graphite 700/500/300`: слои текста/иконок/границ.
- **Brand accents**:
  - `Burgundy 600` для CTA и модных акцентов.
  - `Champagne Gold 400` только для премиальных статусов/бейджей.
  - `Sage 500` для экологичного/neutral style mood.
- **Семантика**:
  - Success/Warning/Error только приглушенные, без "кислотных" цветов.
  - Состояния disabled на базе opacity + tone shift, а не серого "мыла".

## 2.2 Typography

- Пара шрифтов: editorial serif для заголовков + современный grotesk для UI.
- Scale:
  - Hero: 40/44
  - Section title: 28/32
  - Card title: 18/22
  - Body: 15/20
  - Caption: 12/16
- Строгие правила интерлиньяжа и tracking; убрать случайные разные веса в похожих блоках.

## 2.3 Spacing and Grid

- Единый 8pt rhythm + крупные editorials gaps (24/32) между смысловыми секциями.
- Карточки и блоки выровнены по общим safe margins; никаких "плавающих" отступов.
- Для iPhone Pro-линейки: адаптивные плотности (compact/regular layout tokens).

## 2.4 Components

- Кнопки: единые размеры S/M/L, одинаковая геометрия радиусов и pressed/hover states.
- Поля ввода: clear affordance, consistent focus ring, аккуратная контрастность в dark mode.
- Чипы и фильтры: интерактивные, с контрастным selected-state и заметной анимацией выбора.
- Карточки товара: полноценная высота, читаемые цены/бренд/маркетплейс, без обрезаний.

---

## 3) Motion & Haptics

- Единый motion-spec:
  - Quick: 120-160ms
  - Standard: 220-280ms
  - Emphasis: 320-420ms
- Easing:
  - Enter: `easeOutCubic`
  - Exit: `easeInCubic`
  - Shared transitions: `standard emphasized decelerate`.
- Микроанимации:
  - карточки: lift + shadow + scale 0.98 on press.
  - фильтры: animated underline/pill morph.
  - AI chat bubbles: мягкий fade+rise без дерганий.
- Haptic map:
  - Light impact: tap action.
  - Medium: save/add to wardrobe.
  - Success notification: generated look ready.

---

## 4) Information Architecture & UX Flows

## 4.1 Home

- Блоки:
  - Образ дня (hero)
  - Вдохновение (editorial strip)
  - Похожие товары (commerce rail)
  - Погода + контекст стиля (smart card)
- Sticky section headers без наложений.
- Персональные инсайты: "под вашу фигуру сегодня лучше X-силуэт".

## 4.2 Explore

- Фильтры сверху работают как "live query composer".
- Быстрые пресеты: `Runway`, `Minimal`, `Business`, `Date Night`, `Weekend`.
- Результаты в премиальной masonry-композиции с правильными aspect ratios.

## 4.3 Outfit Detail

- Структура:
  - Образ (full-width visual)
  - Почему подходит (body/weather/style explanation)
  - Состав образа по слоям
  - Похожие товары по каждому item
- CTA:
  - Сохранить образ
  - Купить по частям
  - Пересобрать под бюджет

## 4.4 AI Chat Stylist

- Полный luxury polish:
  - фон, пузырьки, типографика, spacing, skeleton-states.
- Сценарии:
  - "Собери образ на сегодня"
  - "Подбери под фигуру/повод"
  - "Сделай дешевле"
  - "Заменить верх/низ/обувь"

## 4.5 Onboarding & Profile

- Модуль фигуры:
  - расширенный список body types
  - 3D mannequin + sliders
  - мгновенный визуальный preview.
- Модуль стилевых предпочтений:
  - заменить "детские" картинки на fashion editorial visuals.
- Тема/light-dark переключается без артефактов и белых "островков".

---

## 5) Dark Theme Excellence

- Полноценная цветовая система, не инверсия.
- Контраст и читаемость: WCAG AA минимум для текста и ключевых controls.
- Проверить проблемные блоки:
  - weather card
  - marketplace badges (особенно Lamoda)
  - search field, outfit cards, overlay surfaces.

---

## 6) Commerce UX (Marketplace Layer)

- Карточка товара:
  - photo ratio 4:5
  - бренд, цена, скидка, маркетплейс, availability.
- Сравнение аналогов:
  - "похожесть", цена, материал, цвет.
- Маркетплейс-лейблы визуально отделены от контента карточки, без наложений.

---

## 7) Trust, Clarity, and Explainability

- Для каждого рекомендованного образа:
  - `Почему подходит вашей фигуре`
  - `Почему подходит погоде`
  - `Какие цвета сработали`
- Убрать "магичность" ИИ: пользователь должен понимать выбор и иметь контроль.

---

## 8) Accessibility & International Quality

- Динамический размер текста (Dynamic Type).
- VoiceOver labels для ключевых действий.
- Большие tap targets (>=44pt).
- Проверка контраста и фокуса в обеих темах.

---

## 9) Performance & Quality Requirements (Frontend)

- Time-to-interactive Home < 1.8s (warm start).
- Скролл без jank (60fps target на Pro-устройствах).
- Skeleton placeholders вместо белых экранов.
- Кэш изображений + graceful fallback.
- Никаких layout shift при подгрузке контента.

---

## 10) Analytics Events for Design Decisions

- `home_hero_opened`, `outfit_saved`, `item_clicked`, `chat_prompt_sent`.
- `filter_applied`, `filter_reset`, `style_preset_selected`.
- `mannequin_body_type_selected`, `mannequin_slider_changed`.
- `theme_switched`, `dark_mode_session_length`.

---

## 11) Frontend Backlog (Implementation Order)

1. **Stability Baseline**
   - фиксы всех дерганий, оверлеев, белых блоков, неработающих фильтров.
2. **Design System Hardening**
   - color/typography/spacing/motion tokens единым слоем.
3. **Home + Explore Premium Rebuild**
   - новые композиции карточек, sticky headers, premium rails.
4. **AI Chat Luxury Polish**
   - визуал + motion + readable conversation structure.
5. **Outfit Detail Explainability**
   - модуль "почему подходит" + CTA сценарии.
6. **Onboarding 3D Body Module**
   - body types + mannequin + sliders + preference presets.
7. **Dark Theme Perfection**
   - ручной аудит каждого экрана.
8. **Accessibility + Performance QA**
   - тесты и оптимизация.

---

## 12) Definition of Done (Luxury Standard)

- UI выглядит консистентно в light/dark без компромиссов.
- Нет визуальных багов/дребезга/сломанной навигации.
- Все ключевые сценарии проходят без когнитивного шума.
- Каждая рекомендация объяснима и воспринимается "умной".
- Пользователь получает эффект "дорогого fashion продукта", а не типичного шаблонного приложения.
