#!/usr/bin/env bash
# Send a dead-man heartbeat only while the platform is healthy.
#
# A monitor such as healthchecks.io alerts when pings stop. Ping on success,
# stay silent on failure, so a broken platform also stops the heartbeat.
#
# Environment:
#   OCR_HEARTBEAT_URL    required; the monitor's ping URL
#   OCR_HEARTBEAT_LOCAL  local health URL (default http://127.0.0.1:8000/api/version)
#   OCR_HEARTBEAT_TIMEOUT seconds (default 10)
#
# Usage: ocr-heartbeat.sh [--dry-run]
set -euo pipefail

URL="${OCR_HEARTBEAT_URL:-}"
LOCAL="${OCR_HEARTBEAT_LOCAL:-http://127.0.0.1:8000/api/version}"
TIMEOUT="${OCR_HEARTBEAT_TIMEOUT:-10}"
DRY_RUN=0

case "${1:-}" in
    --dry-run) DRY_RUN=1 ;;
    "") ;;
    *) echo "Usage: $0 [--dry-run]" >&2; exit 2 ;;
esac

if [ -z "$URL" ]; then
    echo "ERROR: OCR_HEARTBEAT_URL is not set" >&2
    exit 2
fi
if ! command -v curl >/dev/null 2>&1; then
    echo "ERROR: curl is required" >&2
    exit 2
fi

if ! curl -fsS --max-time "$TIMEOUT" "$LOCAL" >/dev/null 2>&1; then
    echo "ERROR: local health check failed ($LOCAL); heartbeat not sent" >&2
    exit 1
fi

if [ "$DRY_RUN" = "1" ]; then
    echo "DRY RUN: platform healthy; would ping the monitor"
    exit 0
fi

if ! curl -fsS --max-time "$TIMEOUT" "$URL" >/dev/null; then
    echo "ERROR: heartbeat request failed" >&2
    exit 1
fi

echo "heartbeat sent"
