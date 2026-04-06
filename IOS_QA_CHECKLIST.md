# iOS Manual QA Checklist (Launch Blocker)

Цель: закрыть критические баги UI/UX перед production запуском.

## 0) Automated smoke contour (обязательно перед ручным QA)

- [ ] `open -a Simulator` (или запуск из Xcode).
- [ ] `bash ./ios_smoke.sh` (рекомендуемый one-command прогон).
- [ ] `./flutter/bin/flutter pub get`
- [ ] `./flutter/bin/flutter test test/widget_test.dart`
- [ ] `./flutter/bin/flutter test integration_test/ios_launch_blocker_smoke_test.dart -d "iPhone 17 Pro"`  
      (или точный ID устройства из `./flutter/bin/flutter devices`)
- [ ] Лог прогона сохранен (дата, commit, device, результат PASS/FAIL).

Критичные auto-сценарии (release gate):

- [ ] Приложение запускается и не падает на cold start.
- [ ] Onboarding завершается (кнопка `Начать`) и переводит в main shell.
- [ ] Все табы (`Главная`, `Поиск`, `Стилист`, `Гардероб`, `Профиль`) кликабельны.
- [ ] Из Home открывается detail образа и работает возврат назад.
- [ ] В Explore фильтр кликается без regressions/краша.
- [ ] В Profile открывается системный диалог `О приложении`.

## 1) Smoke navigation

- [ ] Onboarding проходит до конца без падений.
- [ ] Bottom tabs (`Home`, `Explore`, `Wardrobe`, `Profile`) открываются стабильно.
- [ ] Возврат назад (`back`) работает на всех detail-экранах.

## 2) Home / Explore

- [ ] `Home`: карточки образов открываются и закрываются без белого экрана.
- [ ] Sticky headers не перекрывают контент при скролле.
- [ ] `Explore`: поиск и фильтры реагируют на изменения.
- [ ] Пустые/ошибочные состояния отображаются корректно (`loading`, `empty`, `error`, `offline`).

## 3) Wardrobe / Profile

- [ ] `Wardrobe`: нет overflow на сетке и при разных размерах экрана.
- [ ] `Profile`: все кнопки активны и имеют expected action.
- [ ] Визуальные компоненты не прыгают и не ломают layout при rotate/safe-area.

## 4) Motion and interaction

- [ ] Tap/press анимации консистентны (`AppTapScale`).
- [ ] Entrance animations не вызывают лагов на старых устройствах.
- [ ] Нажатия на CTA не приводят к double-submit.

## 5) Backend integration sanity

- [ ] Приложение корректно работает с реальным backend URL (`--dart-define=API_BASE_URL=...` и `--dart-define=PREFER_MOCK_DATA=false`).
- [ ] Ошибки API показываются user-friendly сообщением.
- [ ] При недоступном API приложение не крашится.

## 6) Device matrix

- [ ] iPhone SE (малый экран), iPhone 17 Pro (базовый), iPhone Pro Max (большой экран).
- [ ] Light/Dark mode.
- [ ] Локали: RU + EN.

## 7) Exit criteria

- [ ] Нет crash/freeze на ключевых user-flows.
- [ ] Нет блокирующих багов по навигации и основным CTA.
- [ ] Все баги категории Critical/High закрыты или имеют approved workaround.
