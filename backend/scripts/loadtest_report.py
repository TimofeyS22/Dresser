from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _load_json(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"summary file not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def _collect_thresholds(summary: dict) -> list[tuple[str, str, bool]]:
    metrics = summary.get("metrics", {})
    results: list[tuple[str, str, bool]] = []
    for metric_name, metric_payload in metrics.items():
        thresholds = metric_payload.get("thresholds") or {}
        for threshold_expr, payload in thresholds.items():
            if isinstance(payload, dict):
                ok = bool(payload.get("ok"))
            else:
                # k6 summary-export stores threshold value as:
                # false => threshold passed, true => threshold failed
                ok = not bool(payload)
            results.append((metric_name, threshold_expr, ok))
    return sorted(results, key=lambda item: (item[2], item[0], item[1]))


def _print_section(title: str, thresholds: list[tuple[str, str, bool]]) -> bool:
    print(f"\n== {title} ==")
    if not thresholds:
        print("No thresholds found in summary.")
        return False
    all_ok = True
    for metric_name, expr, ok in thresholds:
        mark = "PASS" if ok else "FAIL"
        print(f"[{mark}] {metric_name}: {expr}")
        all_ok = all_ok and ok
    return all_ok


def _write_markdown(
    path: Path,
    read_thresholds: list[tuple[str, str, bool]],
    ingestion_thresholds: list[tuple[str, str, bool]],
    overall_ok: bool,
) -> None:
    lines: list[str] = [
        "# Loadtest Report",
        "",
        "## read-heavy",
        "",
    ]
    for metric_name, expr, ok in read_thresholds:
        mark = "PASS" if ok else "FAIL"
        lines.append(f"- [{mark}] `{metric_name}`: `{expr}`")
    lines.extend(["", "## ingestion-heavy", ""])
    for metric_name, expr, ok in ingestion_thresholds:
        mark = "PASS" if ok else "FAIL"
        lines.append(f"- [{mark}] `{metric_name}`: `{expr}`")
    lines.extend(["", "## overall", ""])
    lines.append(f"- {'PASS' if overall_ok else 'FAIL'}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_json(
    path: Path,
    read_thresholds: list[tuple[str, str, bool]],
    ingestion_thresholds: list[tuple[str, str, bool]],
    overall_ok: bool,
) -> None:
    payload = {
        "overall_ok": overall_ok,
        "read_heavy": [
            {"metric": metric, "threshold": expr, "ok": ok}
            for metric, expr, ok in read_thresholds
        ],
        "ingestion_heavy": [
            {"metric": metric, "threshold": expr, "ok": ok}
            for metric, expr, ok in ingestion_thresholds
        ],
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build consolidated PASS/FAIL report from k6 summary exports."
    )
    parser.add_argument("--read", required=True, help="Path to read-heavy summary json")
    parser.add_argument(
        "--ingestion", required=True, help="Path to ingestion-heavy summary json"
    )
    parser.add_argument(
        "--out-md",
        default="",
        help="Optional markdown output path for consolidated report",
    )
    parser.add_argument(
        "--out-json",
        default="",
        help="Optional json output path for consolidated report",
    )
    args = parser.parse_args()

    try:
        read_summary = _load_json(Path(args.read))
        ingestion_summary = _load_json(Path(args.ingestion))
    except Exception as exc:
        print(f"[loadtest-report] error: {exc}")
        return 2

    read_thresholds = _collect_thresholds(read_summary)
    ingestion_thresholds = _collect_thresholds(ingestion_summary)
    read_ok = _print_section("read-heavy", read_thresholds)
    ingestion_ok = _print_section("ingestion-heavy", ingestion_thresholds)
    overall_ok = read_ok and ingestion_ok

    if args.out_md:
        out_md = Path(args.out_md)
        out_md.parent.mkdir(parents=True, exist_ok=True)
        _write_markdown(out_md, read_thresholds, ingestion_thresholds, overall_ok)
    if args.out_json:
        out_json = Path(args.out_json)
        out_json.parent.mkdir(parents=True, exist_ok=True)
        _write_json(out_json, read_thresholds, ingestion_thresholds, overall_ok)

    print("\n== overall ==")
    if overall_ok:
        print("PASS: all thresholds are green")
        return 0

    print("FAIL: one or more thresholds are red")
    return 1


if __name__ == "__main__":
    sys.exit(main())
