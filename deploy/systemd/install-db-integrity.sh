#!/usr/bin/env bash
# Install the database-integrity timer on a host.
#
# This is deliberately separate from install-platform.sh: the timer belongs to
# the host, not the installer, and it must survive a platform redeploy. It
# installs a stable copy of the check script and records the checkout path in
# /etc/opencyberrange/integrity.env, so the unit never hardcodes a home
# directory.
#
# Usage (as root):
#   sudo bash deploy/systemd/install-db-integrity.sh --platform-dir /home/ocr/opencyberrange
#   sudo bash deploy/systemd/install-db-integrity.sh --remove-cron --cron-user ocr
#   bash deploy/systemd/install-db-integrity.sh --dry-run
#
# Options:
#   --platform-dir PATH   checkout that contains scripts/database_integrity.py
#   --cron-user USER      remove db-integrity lines from this user's crontab
#   --remove-cron         remove the old cron entry (backed up first)
#   --dry-run             print actions, change nothing
set -euo pipefail

SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SELF_DIR/../.." && pwd)"
PLATFORM_DIR="${OCR_PLATFORM_DIR:-$REPO_DIR}"
EVIDENCE_DIR="${OCR_INTEGRITY_EVIDENCE_DIR:-/var/lib/ocr-integrity}"
ENV_DIR="/etc/opencyberrange"
ENV_FILE="$ENV_DIR/integrity.env"
DEST_DIR="/usr/local/lib/ocr"
DEST_SCRIPT="$DEST_DIR/db-integrity-check.sh"
UNIT_DIR="/etc/systemd/system"
CRON_USER=""
REMOVE_CRON=0
DRY_RUN=0

log() { printf '%s\n' "$*"; }
fail() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }
run() {
    if [ "$DRY_RUN" -eq 1 ]; then
        printf '+ %s\n' "$*"
    else
        "$@"
    fi
}

while [ $# -gt 0 ]; do
    case "$1" in
        --platform-dir) PLATFORM_DIR="${2:?}"; shift 2 ;;
        --cron-user) CRON_USER="${2:?}"; shift 2 ;;
        --remove-cron) REMOVE_CRON=1; shift ;;
        --dry-run) DRY_RUN=1; shift ;;
        -h|--help) sed -n '2,24p' "$0"; exit 0 ;;
        *) fail "unknown option: $1" ;;
    esac
done

if [ "$DRY_RUN" -eq 0 ] && [ "$(id -u)" -ne 0 ]; then
    fail "run as root (or use --dry-run)"
fi

[ -r "$PLATFORM_DIR/scripts/db-integrity-check.sh" ] \
    || fail "missing $PLATFORM_DIR/scripts/db-integrity-check.sh"
[ -r "$PLATFORM_DIR/scripts/database_integrity.py" ] \
    || fail "missing $PLATFORM_DIR/scripts/database_integrity.py"
[ -r "$SELF_DIR/ocr-db-integrity.service" ] \
    || fail "missing ocr-db-integrity.service"
[ -r "$SELF_DIR/ocr-db-integrity.timer" ] \
    || fail "missing ocr-db-integrity.timer"

log "Installing database-integrity timer"
log "  platform: $PLATFORM_DIR"
log "  script:   $DEST_SCRIPT"
log "  env:      $ENV_FILE"
log "  evidence: $EVIDENCE_DIR"

run install -d -m 0755 "$DEST_DIR"
run install -m 0755 "$PLATFORM_DIR/scripts/db-integrity-check.sh" "$DEST_SCRIPT"

run install -d -m 0755 "$ENV_DIR"
# The env file with the signing key stays 0600; the directory is traversable
# so the state file (0644) is readable by the deploy user's monitor check.
run chmod 0755 "$ENV_DIR"
run touch "$ENV_FILE"
run chmod 0600 "$ENV_FILE"

set_env() {
    local key="$1" value="$2"
    if [ "$DRY_RUN" -eq 1 ]; then
        printf '+ set %s=%s in %s\n' "$key" "$value" "$ENV_FILE"
        return
    fi
    if grep -q "^${key}=" "$ENV_FILE"; then
        sed -i "s|^${key}=.*|${key}=${value}|" "$ENV_FILE"
    else
        printf '%s=%s\n' "$key" "$value" >> "$ENV_FILE"
    fi
}

# Do not overwrite DB_INTEGRITY_KEY or other operator values.
set_env OCR_PLATFORM_DIR "$PLATFORM_DIR"
set_env OCR_INTEGRITY_EVIDENCE_DIR "$EVIDENCE_DIR"
set_env OCR_INTEGRITY_LOCK "/run/ocr-db-integrity.lock"
if [ "$DRY_RUN" -eq 0 ]; then
    if ! grep -q '^DB_INTEGRITY_KEY=' "$ENV_FILE"; then
        log "  note: DB_INTEGRITY_KEY is not set; the weekly manifest will be skipped"
    fi
fi

run install -m 0644 "$SELF_DIR/ocr-db-integrity.service" "$UNIT_DIR/"
run install -m 0644 "$SELF_DIR/ocr-db-integrity.timer" "$UNIT_DIR/"
if [ -r "$SELF_DIR/ocr-db-integrity-alert@.service" ]; then
    run install -m 0644 "$SELF_DIR/ocr-db-integrity-alert@.service" "$UNIT_DIR/"
fi

# Record what was installed so the host check can detect a replaced unit or
# wrapper. Hashes are not secret; the file stays readable for the deploy user's
# monitor job, while the env file with the signing key stays 0600.
STATE_FILE="$ENV_DIR/integrity.state"
if [ "$DRY_RUN" -eq 1 ]; then
    log "+ write $STATE_FILE with wrapper/unit hashes"
else
    wrapper_sha="$(sha256sum "$DEST_SCRIPT" | awk '{print $1}')"
    service_sha="$(sha256sum "$UNIT_DIR/ocr-db-integrity.service" | awk '{print $1}')"
    timer_sha="$(sha256sum "$UNIT_DIR/ocr-db-integrity.timer" | awk '{print $1}')"
    {
        printf 'WRAPPER_PATH=%s\n' "$DEST_SCRIPT"
        printf 'WRAPPER_SHA256=%s\n' "$wrapper_sha"
        printf 'SERVICE_SHA256=%s\n' "$service_sha"
        printf 'TIMER_SHA256=%s\n' "$timer_sha"
        printf 'PLATFORM_DIR=%s\n' "$PLATFORM_DIR"
        printf 'EVIDENCE_DIR=%s\n' "$EVIDENCE_DIR"
        printf 'INSTALLED_AT=%s\n' "$(date -u +%FT%TZ)"
    } > "$STATE_FILE"
    chmod 0644 "$STATE_FILE"
fi

run systemctl daemon-reload
run systemctl enable --now ocr-db-integrity.timer
# Apply a changed timer definition to an already-active timer.
run systemctl restart ocr-db-integrity.timer

# Run once so verification has a trigger and evidence immediately.
if [ "$DRY_RUN" -eq 0 ]; then
    if systemctl start ocr-db-integrity.service; then
        log "  first check completed"
    else
        log "  WARN: first check failed; see journalctl -u ocr-db-integrity.service"
    fi
fi

if [ "$REMOVE_CRON" -eq 1 ]; then
    if [ -z "$CRON_USER" ]; then
        CRON_USER="${SUDO_USER:-$(id -un)}"
    fi
    log "Removing db-integrity lines from $CRON_USER crontab"
    if crontab -u "$CRON_USER" -l >/tmp/ocr-crontab.$$ 2>/dev/null; then
        if grep -q 'db-integrity-check.sh' /tmp/ocr-crontab.$$; then
            if [ "$DRY_RUN" -eq 1 ]; then
                log "+ back up to /root/ocr-crontab-$CRON_USER.$(date -u +%Y%m%dT%H%M%SZ).bak"
                log "+ remove matching lines from $CRON_USER crontab"
            else
                backup="/root/ocr-crontab-$CRON_USER.$(date -u +%Y%m%dT%H%M%SZ).bak"
                cp /tmp/ocr-crontab.$$ "$backup"
                chmod 0600 "$backup"
                grep -v 'db-integrity-check.sh' /tmp/ocr-crontab.$$ | crontab -u "$CRON_USER" -
                log "  backup: $backup"
            fi
        else
            log "  no db-integrity line found"
        fi
    else
        log "  no crontab for $CRON_USER"
    fi
    rm -f /tmp/ocr-crontab.$$
fi

if [ "$DRY_RUN" -eq 0 ]; then
    log ""
    log "Timer status:"
    systemctl is-enabled ocr-db-integrity.timer || true
    systemctl list-timers ocr-db-integrity.timer --all || true
    log ""
    log "Run one check now with: systemctl start ocr-db-integrity.service"
    log "Evidence is written to $EVIDENCE_DIR (root-owned, mode 755)."
fi
