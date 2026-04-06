"""
Reload Prometheus config with retries.

Usage:
  python3 scripts/monitoring_reload.py
"""

from __future__ import annotations

import sys
import time
import urllib.error
import urllib.request


def main() -> int:
    url = "http://127.0.0.1:9090/-/reload"
    attempts = 8
    for idx in range(attempts):
        try:
            req = urllib.request.Request(url, method="POST")
            with urllib.request.urlopen(req, timeout=5) as response:
                code = response.getcode()
            if code == 200:
                print("[ok] prometheus reload accepted")
                return 0
            print(f"[warn] prometheus reload returned HTTP {code}")
        except urllib.error.HTTPError as exc:
            print(f"[warn] prometheus reload HTTP error: {exc.code}")
        except Exception as exc:
            print(f"[warn] prometheus reload transient failure: {exc}")

        if idx < attempts - 1:
            time.sleep(1)

    print("[fail] prometheus reload failed after retries")
    return 1


if __name__ == "__main__":
    sys.exit(main())
