# iOS QA Run Report (Template)

Дата: `<YYYY-MM-DD>`
Сборка/commit: `<hash>`
Устройство: `<iPhone model / iOS version>`
Тестер: `<name>`

## Automated smoke result

- `test/widget_test.dart`: `PASS/FAIL`
- `integration_test/ios_launch_blocker_smoke_test.dart`: `PASS/FAIL`

## Manual critical flows

- Onboarding full flow: `PASS/FAIL`
- Open/close outfit detail: `PASS/FAIL`
- Explore filters interaction: `PASS/FAIL`
- Profile CTA actions: `PASS/FAIL`
- Wardrobe grid stability: `PASS/FAIL`

## Found issues

| Severity | Screen | Steps to reproduce | Expected | Actual | Status |
|---|---|---|---|---|---|
| Critical/High/Medium | `<screen>` | `<steps>` | `<expected>` | `<actual>` | Open/Fixed |

## Release decision

- Gate status: `GO / NO-GO`
- Notes: `<final conclusion>`
