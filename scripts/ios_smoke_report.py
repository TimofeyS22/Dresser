#!/usr/bin/env python3
from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build iOS smoke markdown report from log.")
    parser.add_argument("--log", required=True, help="Path to ios_smoke log file.")
    parser.add_argument(
        "--out",
        required=False,
        default="qa-results/ios-smoke-latest-report.md",
        help="Output markdown path.",
    )
    return parser.parse_args()


def _status(log_text: str, marker: str) -> str:
    return "PASS" if marker in log_text else "FAIL"


def build_report(log_path: Path, out_path: Path) -> None:
    text = log_path.read_text(encoding="utf-8", errors="replace")
    widget_status = _status(text, "Shell navigation smoke test")
    integration_status = _status(
        text, "iOS launch blocker smoke: onboarding and main tabs"
    )
    completion_marker = _status(text, "== iOS smoke run completed successfully ==")
    has_test_failures = "Some tests failed." in text
    tests_passed_marker = "All tests passed!" in text
    final_status = "PASS" if not has_test_failures and tests_passed_marker else "FAIL"

    overall = (
        "PASS"
        if widget_status == "PASS"
        and integration_status == "PASS"
        and final_status == "PASS"
        else "FAIL"
    )

    report = f"""# iOS Smoke Report

- Generated at: `{datetime.now().isoformat(timespec="seconds")}`
- Source log: `{log_path}`
- Overall: **{overall}**

## Checks

- Widget smoke (`test/widget_test.dart`): **{widget_status}**
- Integration smoke (`integration_test/ios_launch_blocker_smoke_test.dart`): **{integration_status}**
- Test run completion status: **{final_status}**
- Script completion marker: **{completion_marker}**
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(report, encoding="utf-8")


def main() -> None:
    args = parse_args()
    build_report(Path(args.log), Path(args.out))


if __name__ == "__main__":
    main()
