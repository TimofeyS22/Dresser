"""
Checks backend /metrics endpoint and reports exporter mode.

Usage:
  python3 scripts/metrics_check.py --url http://127.0.0.1:8000/metrics
"""

from __future__ import annotations

import argparse
import sys
import time
import urllib.request


def fetch_with_retry(url: str, attempts: int = 6, timeout: int = 5) -> str:
    for idx in range(attempts):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as response:
                return response.read().decode("utf-8", "ignore")
        except Exception:
            if idx == attempts - 1:
                return ""
            time.sleep(1)
    return ""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8000/metrics")
    args = parser.parse_args()

    body = fetch_with_retry(args.url)
    api = "YES" if body else "NO"
    has_total = "dresser_http_requests_total" in body
    has_latency = "dresser_http_request_duration_seconds" in body
    fallback = "dresser_metrics_exporter_ready 0" in body
    mode = "FULL" if (has_total and has_latency) else ("FALLBACK" if fallback else "MISSING")

    print("api_reachable", api)
    print("metrics_mode", mode)
    print("dresser_http_requests_total", "OK" if has_total else "MISSING")
    print("dresser_http_request_duration_seconds", "OK" if has_latency else "MISSING")
    print("exporter_ready_fallback", "YES" if fallback else "NO")
    return 0 if api == "YES" else 1


if __name__ == "__main__":
    sys.exit(main())
