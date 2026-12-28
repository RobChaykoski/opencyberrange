#!/usr/bin/env bash
# Ensure the OpenCyberRange Compose stack is running.
#
# Safe to run at boot and from a timer. It waits for the Docker daemon (a cold
# boot can lose the containerd start race), then starts the stack only when the
# API or an expected container is missing. It never deletes volumes, never
# restores a backup, and never changes the release.
#
# Supported layouts:
#   platform/docker-compose.prod.yml  production install
#   docker-compose.yml                legacy development install
#
# Environment overrides:
#   OCR_PLATFORM_DIR           checkout root (default: parent of this script)
#   OCR_COMPOSE_PROJECT        Compose project name (default: opencyberrange)
#   OCR_HEALTH_URL             API health URL (default: 127.0.0.1:8000/health)
#   OCR_DOCKER_WAIT_SECONDS    how long to wait for dockerd (default: 300)
#   OCR_ENSURE_LOCK            single-run lock file
set -uo pipefail

PLATFORM_DIR="${OCR_PLATFORM_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
COMPOSE_PROJECT="${OCR_COMPOSE_PROJECT:-opencyberrange}"
HEALTH_URL="${OCR_HEALTH_URL:-http://127.0.0.1:8000/health}"
WAIT_SECONDS="${OCR_DOCKER_WAIT_SECONDS:-300}"
LOCK_FILE="${OCR_ENSURE_LOCK:-/run/ocr-ensure-platform.lock}"

log() { printf '%s ensure-platform: %s\n' "$(date -u +%FT%TZ)" "$*"; }

if ! command -v docker >/dev/null 2>&1; then
  log "docker is not installed"
  exit 1
fi

# A timer and a manual start must not run the stack up at the same time.
# Probe in a subshell, then open the chosen file in THIS shell: a descriptor
# opened only inside the subshell closes on exit and leaves flock with a bad
# file descriptor, which looks like lock contention forever.
if ( exec 9>"$LOCK_FILE" ) 2>/dev/null; then
  exec 9>"$LOCK_FILE" || { log "cannot open lock file"; exit 1; }
else
  LOCK_FILE="${TMPDIR:-/tmp}/ocr-ensure-platform.$(id -u).lock"
  exec 9>"$LOCK_FILE" || { log "cannot open lock file"; exit 1; }
fi
flock -n 9
lock_rc=$?
if [ "$lock_rc" -eq 1 ]; then
  log "another run holds the lock; nothing to do"
  exit 0
elif [ "$lock_rc" -ne 0 ]; then
  log "could not lock ${LOCK_FILE} (flock exit ${lock_rc})"
  exit 1
fi

# Containerd can take longer than systemd's default start timeout on a cold
# boot. Wait for the daemon instead of failing the whole boot with a
# dependency error.
deadline=$(( $(date +%s) + WAIT_SECONDS ))
until docker info >/dev/null 2>&1; do
  if [ "$(date +%s)" -ge "$deadline" ]; then
    log "docker daemon not ready after ${WAIT_SECONDS}s"
    exit 1
  fi
  sleep 5
done

# Select the install layout. A development checkout can contain both the
# platform/ files and the legacy split layout, so prefer the layout that is
# actually deployed at the root (backend/ + docker-compose.yml).
if [ -f "$PLATFORM_DIR/docker-compose.yml" ] && [ -d "$PLATFORM_DIR/backend" ]; then
  cd "$PLATFORM_DIR" || exit 1
  compose=(docker compose --env-file .env --project-name "$COMPOSE_PROJECT"
           -f docker-compose.yml)
  [ -f docker-compose.override.yml ] && compose+=(-f docker-compose.override.yml)
elif [ -f "$PLATFORM_DIR/platform/docker-compose.prod.yml" ]; then
  cd "$PLATFORM_DIR/platform" || exit 1
  compose=(docker compose --env-file .env --project-name "$COMPOSE_PROJECT"
           -f docker-compose.prod.yml)
  [ -f docker-compose.adopt.yml ] && compose+=(-f docker-compose.adopt.yml)
  [ -f docker-compose.override.yml ] && compose+=(-f docker-compose.override.yml)
else
  log "no supported compose layout found in $PLATFORM_DIR"
  exit 1
fi

expected=$("${compose[@]}" config --services 2>/dev/null)
running=$("${compose[@]}" ps --format '{{.Service}}' 2>/dev/null)
missing=()
for service in $expected; do
  grep -qx "$service" <<<"$running" || missing+=("$service")
done

health_ok=0
if command -v curl >/dev/null 2>&1 &&
   curl -fsS --max-time 10 "$HEALTH_URL" >/dev/null 2>&1; then
  health_ok=1
fi

if [ "$health_ok" = "1" ] && [ ${#missing[@]} -eq 0 ]; then
  log "platform healthy; no action"
  exit 0
fi

if [ "$health_ok" = "0" ]; then
  log "API health check failed"
fi
if [ ${#missing[@]} -gt 0 ]; then
  log "containers not running: ${missing[*]}"
fi

log "bringing the stack up"
"${compose[@]}" up -d --wait
status=$?
if [ "$status" -ne 0 ]; then
  log "compose up failed with exit ${status}"
  exit "$status"
fi
log "platform recovered"
