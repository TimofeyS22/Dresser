"""
Checks local Prometheus/Grafana availability.

Usage:
  python3 scripts/monitoring_doctor.py
"""

from __future__ import annotations

import sys
import urllib.error
import urllib.request


def _check(url: str, name: str, allowed: set[int]) -> bool:
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=8) as response:
            code = response.getcode()
    except urllib.error.HTTPError as exc:
        code = exc.code
    except Exception as exc:
        print(f"[fail] {name}: unreachable ({exc})")
        return False

    if code in allowed:
        print(f"[ok] {name}: {code}")
        return True
    print(f"[fail] {name}: HTTP {code}, expected one of {sorted(allowed)}")
    return False


def main() -> int:
    ok = True
    ok &= _check("http://127.0.0.1:9090/-/healthy", "prometheus", {200})
    ok &= _check("http://127.0.0.1:3000/api/health", "grafana", {200})
    if not ok:
        print("\n[action] Try:")
        print("1) docker compose up -d prometheus grafana")
        print("2) docker compose logs --tail=200 prometheus")
        print("3) docker compose logs --tail=200 grafana")
        return 1
    print("[ok] monitoring doctor passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
