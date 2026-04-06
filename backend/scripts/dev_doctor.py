"""
Local environment doctor for backend stack.

Usage:
  python scripts/dev_doctor.py --base-url http://127.0.0.1:8000
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import urllib.error
import urllib.request


def _run(command: list[str]) -> tuple[int, str]:
    try:
        result = subprocess.run(command, capture_output=True, text=True, check=False)
        return result.returncode, (result.stdout or result.stderr).strip()
    except Exception as exc:  # pragma: no cover - local environment dependent
        return 1, str(exc)


def _check_cli(name: str) -> bool:
    if shutil.which(name):
        print(f"[ok] CLI found: {name}")
        return True
    print(f"[fail] CLI missing: {name}")
    return False


def _check_docker_daemon() -> bool:
    code, out = _run(["docker", "info"])
    if code == 0:
        print("[ok] Docker daemon is running")
        return True
    print("[fail] Docker daemon is not reachable")
    print("       Start Docker Desktop and wait until it is fully started.")
    print("       macOS quick command: open -a Docker")
    print(f"       Details: {out}")
    return False


def _check_compose_ps() -> bool:
    code, out = _run(["docker", "compose", "ps", "--format", "json"])
    if code != 0:
        print(f"[fail] docker compose ps failed: {out}")
        return False
    if not out:
        print("[warn] No compose services are running")
        return True
    try:
        # docker compose versions differ:
        # - one JSON array
        # - newline-delimited JSON objects
        parsed = json.loads(out)
        if isinstance(parsed, list):
            services = parsed
        elif isinstance(parsed, dict):
            services = [parsed]
        else:
            services = []
    except Exception:
        services = []
        for line in out.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                item = json.loads(line)
                if isinstance(item, dict):
                    services.append(item)
            except Exception:
                continue
        if not services:
            print("[warn] Could not parse compose JSON output")
            return True

    bad = []
    running_services: set[str] = set()
    for svc in services:
        state = str(svc.get("State", "")).lower()
        health = str(svc.get("Health", "")).lower()
        name = str(svc.get("Service", svc.get("Name", "unknown")))
        running_services.add(name)
        if state not in {"running"}:
            bad.append(f"{name}: state={state}")
        elif health and health not in {"", "healthy"} and "starting" not in health:
            bad.append(f"{name}: health={health}")
    if bad:
        print("[warn] Some services are not healthy yet:")
        for item in bad:
            print(f"       - {item}")
    else:
        print("[ok] Compose services look healthy")
    if "app" not in running_services:
        print("[warn] Service 'app' is not running (API checks may fail)")
    return True


def _check_http(base_url: str) -> bool:
    try:
        health_req = urllib.request.Request(f"{base_url}/health", method="GET")
        ready_req = urllib.request.Request(f"{base_url}/health/ready", method="GET")
        with urllib.request.urlopen(health_req, timeout=8) as health_resp:
            health_status = health_resp.getcode()
        with urllib.request.urlopen(ready_req, timeout=8) as ready_resp:
            ready_status = ready_resp.getcode()
    except urllib.error.HTTPError as exc:
        # /health/ready can legitimately return 503
        if str(exc.url).endswith("/health/ready") and exc.code == 503:
            health_status = 200
            ready_status = 503
        else:
            print(f"[fail] API returned unexpected HTTP error: {exc.code} at {exc.url}")
            return False
    except Exception as exc:
        print(f"[fail] API not reachable at {base_url}: {exc}")
        return False

    if health_status != 200:
        print(f"[fail] /health returned {health_status}")
        return False
    print("[ok] /health is reachable")

    if ready_status not in {200, 503}:
        print(f"[fail] /health/ready returned {ready_status}")
        return False
    print(f"[ok] /health/ready returned {ready_status}")
    return True


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    args = parser.parse_args()

    ok = True
    ok &= _check_cli("docker")
    ok &= _check_docker_daemon()
    if ok:
        ok &= _check_compose_ps()
        ok &= _check_http(args.base_url.rstrip("/"))

    if not ok:
        print("\n[action] Recovery steps:")
        print("1) open -a Docker")
        print("2) wait until Docker is fully started")
        print("3) make up-app   # or make up-prod-ready")
        print("4) make doctor")
        return 1

    print("[ok] backend doctor passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
