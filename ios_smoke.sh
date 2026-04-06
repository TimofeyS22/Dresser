#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FLUTTER_BIN="$ROOT_DIR/flutter/bin/flutter"
DEFAULT_DEVICE_NAME="${IOS_DEVICE_NAME:-iPhone 17 Pro}"
DEVICE_ID="${IOS_DEVICE_ID:-}"
LOG_DIR="$ROOT_DIR/qa-results"
TIMESTAMP="$(date +"%Y%m%d-%H%M%S")"
LOG_FILE="$LOG_DIR/ios-smoke-$TIMESTAMP.log"
REPORT_FILE="$LOG_DIR/ios-smoke-$TIMESTAMP-report.md"
LATEST_REPORT_FILE="$LOG_DIR/ios-smoke-latest-report.md"

mkdir -p "$LOG_DIR"

if [[ ! -x "$FLUTTER_BIN" ]]; then
  echo "Flutter binary not found: $FLUTTER_BIN"
  exit 1
fi

echo "== iOS smoke run started at $(date) =="
echo "Root: $ROOT_DIR"
echo "Log: $LOG_FILE"

{
  echo "== Open Simulator =="
  open -a Simulator || true

  echo "== flutter pub get =="
  "$FLUTTER_BIN" pub get

  echo "== widget smoke =="
  "$FLUTTER_BIN" test test/widget_test.dart

  DEVICES_JSON="$("$FLUTTER_BIN" devices --machine || true)"

  if [[ -z "$DEVICE_ID" ]]; then
    echo "== detect iOS simulator by name: $DEFAULT_DEVICE_NAME =="
    SELECTED_DEVICE="$(
      DEVICES_JSON="$DEVICES_JSON" python3 - "$DEFAULT_DEVICE_NAME" <<'PY'
import json
import os
import sys

target_name = sys.argv[1]
raw = os.environ.get("DEVICES_JSON", "[]")

try:
    devices = json.loads(raw)
except Exception:
    devices = []

ios_devices = [d for d in devices if d.get("targetPlatform") == "ios"]
for device in ios_devices:
    if device.get("name") == target_name:
        print(f'{device.get("id","")}|{device.get("name","")}')
        raise SystemExit(0)

if ios_devices:
    first = ios_devices[0]
    print(f'{first.get("id","")}|{first.get("name","")}')
PY
    )"
    DEVICE_ID="${SELECTED_DEVICE%%|*}"
    RESOLVED_DEVICE_NAME="${SELECTED_DEVICE#*|}"
  fi

  if [[ -z "$DEVICE_ID" ]]; then
    echo "Cannot detect iOS simulator. Available devices:"
    "$FLUTTER_BIN" devices
    exit 2
  fi

  if [[ -n "${RESOLVED_DEVICE_NAME:-}" ]]; then
    echo "== integration smoke on device: $RESOLVED_DEVICE_NAME ($DEVICE_ID) =="
  else
    echo "== integration smoke on device: $DEVICE_ID =="
  fi
  "$FLUTTER_BIN" test integration_test/ios_launch_blocker_smoke_test.dart -d "$DEVICE_ID"
} | tee "$LOG_FILE"

echo "== iOS smoke run completed successfully ==" | tee -a "$LOG_FILE"
python3 "$ROOT_DIR/scripts/ios_smoke_report.py" --log "$LOG_FILE" --out "$REPORT_FILE"
cp "$REPORT_FILE" "$LATEST_REPORT_FILE"
echo "Report: $REPORT_FILE" | tee -a "$LOG_FILE"
echo "Latest: $LATEST_REPORT_FILE" | tee -a "$LOG_FILE"
