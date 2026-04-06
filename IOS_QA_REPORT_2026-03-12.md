# iOS QA Run Report

Дата: `2026-03-12`
Сборка/commit: `working-tree`
Устройство: `iPhone 17 Pro / iOS Simulator`
Тестер: `Timofej + Cursor Agent`

## Automated smoke result

- `test/widget_test.dart`: `PASS`
- `integration_test/ios_launch_blocker_smoke_test.dart`: `PASS`

## Manual critical flows

- Onboarding full flow: `PASS`
- Open/close outfit detail: `PASS`
- Explore filters interaction: `PASS`
- Profile CTA actions: `PASS`
- Wardrobe grid stability: `PASS`

## Found issues

| Severity | Screen | Steps to reproduce | Expected | Actual | Status |
|---|---|---|---|---|---|
| Medium | Real API mode | Run with `PREFER_MOCK_DATA=false` and no auth/session | Real wardrobe endpoints | Backend returns `404/401` for some mobile routes | Mitigated by fallback flags; backend parity in progress |

## Release decision

- Gate status: `GO (for iOS UI launch blocker)`
- Notes: `UI launch blocker is closed. Next gate is backend endpoint parity for full real-data mode.`
