# iOS Smoke Runbook

Цель: запускать release-критичный smoke контур одной последовательностью без ручных догадок по device name.

## Быстрый запуск

```bash
cd /Users/timofejsemikin/Desktop/Dresser
bash ./ios_smoke.sh
```

Скрипт сохранит лог в `qa-results/ios-smoke-<timestamp>.log`.
Скрипт также сгенерирует отчёты:
- `qa-results/ios-smoke-<timestamp>-report.md`
- `qa-results/ios-smoke-latest-report.md`
Если точное имя не найдено, скрипт автоматически возьмет первый доступный iOS simulator из `flutter devices --machine`.

## Надежный запуск по ID (предпочтительно)

```bash
cd /Users/timofejsemikin/Desktop/Dresser
open -a Simulator
./flutter/bin/flutter devices
./flutter/bin/flutter test integration_test/ios_launch_blocker_smoke_test.dart -d 0CEACCA8-0E6E-4312-A367-F2733056BBC5
```

## Gate policy

- `widget_test.dart` = PASS
- `ios_launch_blocker_smoke_test.dart` = PASS
- Авто-критичные потоки: onboarding, tabs, home->detail->back, explore filter tap, profile about dialog.
- Если один из пунктов FAIL, релиз блокируется до фикса.
