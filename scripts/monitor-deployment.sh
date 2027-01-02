#!/usr/bin/env bash
# Production health check for the platform, workbook origin, disk, backups,
# and TLS certificate. Exits non-zero and alerts on failure.
#
# Optional config file: ~/.ocr-monitor.env
#   ALERT_WEBHOOK_URL=https://hooks.slack.com/services/...   (Slack-compatible)
#   DISK_MIN_GB=10
#   BACKUP_MAX_HOURS=26
#   HEARTBEAT_URL=https://hc-ping.com/<uuid>        (external dead-man switch)
#   HEARTBEAT_FAIL_URL=https://hc-ping.com/<uuid>/fail   (optional immediate fail)
#   INTEGRITY_MAX_HOURS=36                          (max age of the last integrity run)
#   INTEGRITY_TIMER_REQUIRED=1                      (fail when the timer is not installed)
#   OFFSITE_SSH_IDENTITY=/path/to/key               (key for the offsite backup host)
set -uo pipefail

STATE_DIR="${STATE_DIR:-$HOME/.local/state/ocr-monitor}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKUP_DIR="${BACKUP_DIR:-$HOME/backups}"
DISK_MIN_GB="${DISK_MIN_GB:-10}"
BACKUP_MAX_HOURS="${BACKUP_MAX_HOURS:-26}"
INTEGRITY_MAX_HOURS="${INTEGRITY_MAX_HOURS:-36}"
CERT_FILE="${CERT_FILE:-$HOME/opencyberrange/platform/certs/selfsigned.crt}"
HEARTBEAT_URL="${HEARTBEAT_URL:-}"
HEARTBEAT_FAIL_URL="${HEARTBEAT_FAIL_URL:-}"
# Deployment identity is local; the optional HA collector is not required.
IDENTITY_FILE="${IDENTITY_FILE:-/etc/ocr-ha/identity.json}"
# Set to 1 on a host that is expected to be the primary. A recorded failover
# then raises an alert instead of passing silently.
EXPECT_PRIMARY="${EXPECT_PRIMARY:-0}"
# Key for the offsite backup host. When set, the offsite check uses it instead
# of relying on the invoking account's ssh config.
OFFSITE_SSH_IDENTITY="${OFFSITE_SSH_IDENTITY:-}"

# shellcheck disable=SC1090
[ -f "$HOME/.ocr-monitor.env" ] && source "$HOME/.ocr-monitor.env"

mkdir -p "$STATE_DIR"
issues=()
now=$(date -u +%s)

instance_node="${OCR_INSTANCE_NODE:-unknown}"
instance_mode="${OCR_INSTANCE_MODE:-unknown}"

read_instance_identity() {
  if [ -f "$IDENTITY_FILE" ]; then
    local parsed
    parsed=$(python3 - "$IDENTITY_FILE" <<'PY' 2>/dev/null || true
import json, sys
try:
    record = json.load(open(sys.argv[1], encoding="utf-8"))
except (OSError, ValueError):
    raise SystemExit(0)
print(record.get("node") or "unknown", record.get("mode") or "unknown")
PY
)
    if [ -n "$parsed" ]; then
      read -r instance_node instance_mode <<<"$parsed"
    fi
  fi
}

check_instance() {
  read_instance_identity
  if [ "$EXPECT_PRIMARY" = "1" ] && [ "$instance_mode" = "failover" ]; then
    issues+=("failover-instance=$instance_node")
  fi
}

check_version() {
  curl -sk --max-time 10 https://127.0.0.1/api/version | grep -q '"version":"5' \
    || issues+=("api-version")
}

check_health() {
  curl -sf --max-time 10 http://127.0.0.1:8000/health | grep -q '"status":"healthy"' \
    || issues+=("backend-health")
}

check_workbook() {
  local code
  # /login is a 200 SPA route on the legacy 8443 origin; /wiki/ intentionally
  # redirects to /login when unauthenticated and produced noisy 302 probes.
  code=$(curl -sk -o /dev/null -w '%{http_code}' --max-time 10 https://127.0.0.1:8443/login || echo 000)
  [ "$code" = "200" ] || issues+=("workbook-8443")
}

check_containers() {
  local name status
  for name in ocr-backend ocr-frontend ocr-db ocr-valkey; do
    status=$(docker inspect -f '{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}' "$name" 2>/dev/null || echo missing)
    [ "$status" = "healthy" ] || [ "$status" = "running" ] || issues+=("container:$name=$status")
  done
}

check_disk() {
  local free_gb
  free_gb=$(df -Pk / | awk 'NR==2 {printf "%d", $4/1024/1024}')
  [ "$free_gb" -ge "$DISK_MIN_GB" ] || issues+=("disk=${free_gb}GB")
}

check_backup() {
  local latest age_h
  latest=$(find "$BACKUP_DIR" -maxdepth 1 -name 'ocr-backup-*.dump' -printf '%T@\n' 2>/dev/null | sort -nr | head -1)
  if [ -z "$latest" ]; then
    issues+=("backup-missing")
    return
  fi
  age_h=$(( (now - ${latest%.*}) / 3600 ))
  [ "$age_h" -le "$BACKUP_MAX_HOURS" ] || issues+=("backup-age=${age_h}h")
}

check_offsite() {
  local latest age_h
  local ssh_args=(-o BatchMode=yes -o ConnectTimeout=6)
  if [ -n "$OFFSITE_SSH_IDENTITY" ]; then
    ssh_args+=(-i "$OFFSITE_SSH_IDENTITY" -o IdentitiesOnly=yes)
  fi
  latest=$(ssh "${ssh_args[@]}" ocr-offsite \
    "find ~/backups/prod -maxdepth 1 -name 'ocr-backup-*.dump.gpg' -printf '%T@\\n' 2>/dev/null | sort -nr | head -1" 2>/dev/null) || {
    issues+=("offsite-unreachable")
    return
  }
  if [ -z "$latest" ]; then
    issues+=("offsite-backup-missing")
    return
  fi
  age_h=$(( (now - ${latest%.*}) / 3600 ))
  [ "$age_h" -le "$BACKUP_MAX_HOURS" ] || issues+=("offsite-age=${age_h}h")
}

check_cert() {
  [ -f "$CERT_FILE" ] || { issues+=("cert-missing"); return; }
  openssl x509 -checkend 2592000 -noout -in "$CERT_FILE" >/dev/null 2>&1 \
    || issues+=("cert-expires-30d")
}

check_integrity() {
  local helper="$SCRIPT_DIR/check-db-integrity-host.sh" tokens rc
  if [ ! -r "$helper" ]; then
    [ "${INTEGRITY_TIMER_REQUIRED:-0}" = "1" ] && issues+=("integrity-checker-missing")
    return
  fi
  tokens="$(bash "$helper" --quiet --state-dir "$STATE_DIR" 2>/dev/null)"
  rc=$?
  case "$rc" in
    0) ;;
    2) [ "${INTEGRITY_TIMER_REQUIRED:-0}" = "1" ] && issues+=("integrity-timer-missing") ;;
    *) if [ -n "$tokens" ]; then
         for token in $tokens; do issues+=("integrity:$token"); done
       else
         issues+=("integrity-check-failed")
       fi ;;
  esac
}

check_time() {
  local sync
  sync="$(timedatectl show -p NTPSynchronized --value 2>/dev/null || true)"
  case "$sync" in
    yes|1) ;;
    "") ;;
    *) issues+=("time-not-synchronized") ;;
  esac
}

check_instance
check_version
check_health
check_workbook
check_containers
check_disk
check_backup
check_offsite
check_cert
check_time
check_integrity

if [ ${#issues[@]} -gt 0 ]; then
  msg="OCR deployment check failed on ${instance_node}/${instance_mode}: ${issues[*]}"
  echo "[$(date -u +%FT%TZ)] FAIL $msg"
  printf '%s\n' "$msg" > "$STATE_DIR/last-failure.txt"
  if [ -n "${ALERT_WEBHOOK_URL:-}" ]; then
    payload=$(python3 -c 'import json,sys; print(json.dumps({"text": sys.argv[1]}))' "$msg")
    curl -sS --max-time 10 -X POST -H 'Content-Type: application/json' \
      --data "$payload" "$ALERT_WEBHOOK_URL" >/dev/null || true
  fi
  if [ -n "${ALERT_COMMAND:-}" ]; then
    "$ALERT_COMMAND" "$msg" >/dev/null 2>&1 || true
  fi
  if [ -n "${HEARTBEAT_FAIL_URL:-}" ]; then
    curl -fsS --max-time 10 "$HEARTBEAT_FAIL_URL" >/dev/null 2>&1 || true
  fi
  printf '{"ok":false,"checked_at":%s,"issues":%s}\n' "$now" \
    "$(python3 -c 'import json,sys; print(json.dumps(sys.argv[1:]))' "${issues[@]}")" \
    > "$STATE_DIR/status.json"
  exit 1
fi

rm -f "$STATE_DIR/last-failure.txt"
printf '{"ok":true,"checked_at":%s,"issues":[]}\n' "$now" > "$STATE_DIR/status.json"
# Dead-man switch: the external service alerts when this ping stops. If the
# host, Docker, or this timer dies, no ping is sent and the external check
# pages. Do not make the heartbeat itself a reason to fail the local check.
if [ -n "${HEARTBEAT_URL:-}" ]; then
  curl -fsS --max-time 10 "$HEARTBEAT_URL" >/dev/null 2>&1 \
    || echo "[$(date -u +%FT%TZ)] WARN heartbeat ping failed" >&2
fi
echo "[$(date -u +%FT%TZ)] OK"
