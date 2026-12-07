#!/usr/bin/env bash
# Verify the database-integrity timer has not been disabled, replaced, or left
# stale.
#
# This is the tamper check used by monitor-deployment.sh and verify-upgrade.sh.
# It compares the installed units and wrapper against the hashes recorded at
# install time, then checks that the timer ran recently and succeeded.
#
# A root attacker can edit the state file too. This raises the bar and catches
# drift and casual tampering; the external dead-man heartbeat is the backstop
# for a host that stops reporting.
#
# Usage:
#   bash scripts/check-db-integrity-host.sh            # human readable
#   bash scripts/check-db-integrity-host.sh --quiet    # issue tokens, exit 1
#   bash scripts/check-db-integrity-host.sh --state-dir DIR
#
# Exit: 0 healthy, 1 issue, 2 not installed (not an error by itself).
set -uo pipefail

STATE_FILE="${OCR_INTEGRITY_STATE:-/etc/opencyberrange/integrity.state}"
MAX_HOURS="${INTEGRITY_MAX_HOURS:-36}"
MIN_RUNS_7D="${INTEGRITY_MIN_RUNS_7D:-4}"
QUIET=0
STATE_DIR=""
MAX_CLOCK_OFFSET="${MAX_CLOCK_OFFSET:-2}"

while [ $# -gt 0 ]; do
    case "$1" in
        --quiet) QUIET=1; shift ;;
        --state-dir) STATE_DIR="${2:?--state-dir needs a path}"; shift 2 ;;
        -h|--help) sed -n '2,18p' "$0"; exit 0 ;;
        *) echo "unknown option: $1" >&2; exit 2 ;;
    esac
done

issues=()
say() { [ "$QUIET" -eq 1 ] || printf '%s\n' "$*"; }
issue() { issues+=("$1"); say "FAIL: $1"; }

# Clock sanity: a backwards or unsynchronised clock can make stale evidence look
# fresh or hide a missed run. This is drift detection, not attestation.
check_time() {
    local sync offset value
    sync="$(timedatectl show -p NTPSynchronized --value 2>/dev/null || true)"
    case "$sync" in
        yes|1) ;;
        "" ) : ;;
        *) issue "time-not-synchronized" ;;
    esac
    if command -v chronyc >/dev/null 2>&1; then
        value="$(chronyc tracking 2>/dev/null | awk '/System time/ {print $3; exit}')"
        if [ -n "$value" ]; then
            awk -v v="$value" -v max="$MAX_CLOCK_OFFSET" \
                'BEGIN { x = v < 0 ? -v : v; exit (x > max) ? 1 : 0 }' \
                || issue "time-offset=${value}s"
        fi
    fi
}

check_time

if [ -n "$STATE_DIR" ]; then
    mkdir -p "$STATE_DIR"
    high_file="$STATE_DIR/clock-high-water"
    now_epoch="$(date -u +%s)"
    if [ -r "$high_file" ]; then
        high="$(cat "$high_file" 2>/dev/null || echo 0)"
        if [ "$high" -gt 0 ] && [ "$now_epoch" -lt $(( high - 300 )) ]; then
            issue "time-backwards=$(date -u -d "@$now_epoch" +%FT%TZ)"
        fi
    fi
    if [ ! -r "$high_file" ] || [ "$now_epoch" -gt "$(cat "$high_file" 2>/dev/null || echo 0)" ]; then
        printf '%s\n' "$now_epoch" > "$high_file"
    fi
fi

if ! command -v systemctl >/dev/null 2>&1; then
    say "systemd not available; skipping"
    exit 2
fi
if ! systemctl cat ocr-db-integrity.timer >/dev/null 2>&1; then
    say "database-integrity timer is not installed"
    exit 2
fi
if [ ! -r "$STATE_FILE" ]; then
    issue "integrity-state-missing"
else
    # shellcheck disable=SC1090
    . "$STATE_FILE"
fi

# 1. Enabled, active, not masked.
systemctl is-enabled --quiet ocr-db-integrity.timer || issue "integrity-timer-disabled"
systemctl is-active --quiet ocr-db-integrity.timer || issue "integrity-timer-inactive"
[ "$(systemctl show ocr-db-integrity.timer -p LoadState --value 2>/dev/null)" = "loaded" ] \
    || issue "integrity-timer-not-loaded"
if systemctl is-enabled ocr-db-integrity.timer 2>/dev/null | grep -q masked; then
    issue "integrity-timer-masked"
fi

# 2. Unit files and wrapper still match the installed hashes.
check_hash() {
    local path="$1" expected="$2" label="$3"
    local actual
    if [ ! -r "$path" ]; then
        issue "integrity-${label}-missing"
        return
    fi
    actual="$(sha256sum "$path" 2>/dev/null | awk '{print $1}')"
    [ "$actual" = "$expected" ] || issue "integrity-${label}-modified"
}

[ -n "${WRAPPER_SHA256:-}" ] && check_hash "${WRAPPER_PATH:-/usr/local/lib/ocr/db-integrity-check.sh}" "$WRAPPER_SHA256" wrapper
[ -n "${SERVICE_SHA256:-}" ] && check_hash "$(systemctl show ocr-db-integrity.service -p FragmentPath --value)" "$SERVICE_SHA256" service
[ -n "${TIMER_SHA256:-}" ] && check_hash "$(systemctl show ocr-db-integrity.timer -p FragmentPath --value)" "$TIMER_SHA256" timer

# A release can change the wrapper without touching the installed copy. That
# leaves the host silently running old code, so compare the installed wrapper
# with the checkout that produced it when the checkout is still present.
if [ -n "${PLATFORM_DIR:-}" ] && [ -r "$PLATFORM_DIR/scripts/db-integrity-check.sh" ]; then
    source_sha="$(sha256sum "$PLATFORM_DIR/scripts/db-integrity-check.sh" 2>/dev/null | awk '{print $1}')"
    installed_sha="$(sha256sum "${WRAPPER_PATH:-/usr/local/lib/ocr/db-integrity-check.sh}" 2>/dev/null | awk '{print $1}')"
    [ "$source_sha" = "$installed_sha" ] || issue "integrity-wrapper-stale"
fi

# 3. A drop-in can silently replace ExecStart without touching the unit file.
dropins="$(systemctl show ocr-db-integrity.service ocr-db-integrity.timer -p DropInPaths --value 2>/dev/null | tr '\n' ' ')"
[ -z "${dropins// /}" ] || issue "integrity-unit-dropin"

exec_start="$(systemctl show ocr-db-integrity.service -p ExecStart --value 2>/dev/null)"
case "$exec_start" in
    *"${WRAPPER_PATH:-/usr/local/lib/ocr/db-integrity-check.sh}"*) ;;
    *) issue "integrity-execstart-mismatch" ;;
esac

# 4. Last run is recent, and the service succeeded.
trigger="$(systemctl show ocr-db-integrity.timer -p LastTriggerUSec --value 2>/dev/null)"
if [ -z "$trigger" ] || [ "$trigger" = "n/a" ]; then
    issue "integrity-never-ran"
else
    epoch="$(date -u -d "$trigger" +%s 2>/dev/null || echo 0)"
    if [ "$epoch" -le 0 ]; then
        issue "integrity-unreadable-trigger"
    elif [ "$epoch" -gt $(( $(date -u +%s) + 300 )) ]; then
        issue "time-future-trigger"
    else
        age_h=$(( ( $(date -u +%s) - epoch ) / 3600 ))
        [ "$age_h" -le "$MAX_HOURS" ] || issue "integrity-age=${age_h}h"
    fi
fi

result="$(systemctl show ocr-db-integrity.service -p Result --value 2>/dev/null)"
[ "$result" = "success" ] || issue "integrity-last-result=${result:-unknown}"

# 5. Evidence still exists and has not been cleared. Deleting the evidence is a
#    cheap way to hide a failed check.
EVIDENCE_DIR="${EVIDENCE_DIR:-/var/lib/ocr-integrity}"
if [ ! -d "$EVIDENCE_DIR" ]; then
    issue "integrity-evidence-missing"
else
    newest="$(find "$EVIDENCE_DIR" -maxdepth 1 -name '*.checksum.json' -printf '%T@\n' 2>/dev/null | sort -nr | head -1)"
    if [ -z "$newest" ]; then
        issue "integrity-evidence-empty"
    else
        age_h=$(( ( $(date -u +%s) - ${newest%.*} ) / 3600 ))
        [ "$age_h" -le "$MAX_HOURS" ] || issue "integrity-evidence-age=${age_h}h"
        if [ "${newest%.*}" -gt $(( $(date -u +%s) + 300 )) ]; then
            issue "integrity-evidence-future"
        fi
    fi
    # Names carry a UTC stamp. A duplicate or decreasing stamp means the files
    # were replayed or restored, not produced by consecutive daily runs.
    prev=""
    ordered=1
    for f in $(find "$EVIDENCE_DIR" -maxdepth 1 -name '*.checksum.json' -printf '%f\n' 2>/dev/null | sort); do
        stamp="${f##*-}"
        stamp="${stamp%%.*}"
        if [ -n "$prev" ] && { [ "$stamp" = "$prev" ] || [[ "$stamp" < "$prev" ]]; }; then
            ordered=0
        fi
        prev="$stamp"
    done
    [ "$ordered" -eq 1 ] || issue "integrity-evidence-order"
    recent="$(find "$EVIDENCE_DIR" -maxdepth 1 -name '*.checksum.json' -mtime -7 2>/dev/null | wc -l)"
    [ "$recent" -ge "$MIN_RUNS_7D" ] || issue "integrity-runs-7d=${recent}"
fi

if [ "${#issues[@]}" -eq 0 ]; then
    say "OK: database-integrity timer, units, and evidence are intact"
    exit 0
fi
if [ "$QUIET" -eq 1 ]; then
    printf '%s\n' "${issues[*]}"
fi
exit 1
