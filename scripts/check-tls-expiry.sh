#!/usr/bin/env bash
# Report the TLS certificate served by a host and fail before it expires.
#
# Usage:
#   check-tls-expiry.sh [--host 127.0.0.1] [--port 443] [--servername NAME]
#                       [--warn-days 30] [--fail-days 14]
#
# Exit: 0 valid, 1 expiring within --warn-days, 2 expired/unreachable.
set -euo pipefail

HOST="127.0.0.1"
PORT="443"
SERVERNAME=""
WARN_DAYS=30
FAIL_DAYS=14

while [[ $# -gt 0 ]]; do
    case "$1" in
        --host) HOST="${2:?}"; shift 2 ;;
        --port) PORT="${2:?}"; shift 2 ;;
        --servername) SERVERNAME="${2:?}"; shift 2 ;;
        --warn-days) WARN_DAYS="${2:?}"; shift 2 ;;
        --fail-days) FAIL_DAYS="${2:?}"; shift 2 ;;
        -h|--help)
            sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'
            exit 0
            ;;
        *) echo "Unknown option: $1" >&2; exit 2 ;;
    esac
done

command -v openssl >/dev/null 2>&1 || { echo "ERROR: openssl is required" >&2; exit 2; }

connect=(-connect "${HOST}:${PORT}")
if [ -n "$SERVERNAME" ]; then
    connect+=(-servername "$SERVERNAME")
fi

cert=$(echo | openssl s_client "${connect[@]}" 2>/dev/null | openssl x509 -noout -subject -issuer -enddate 2>/dev/null || true)
if [ -z "$cert" ]; then
    echo "ERROR: no certificate from ${HOST}:${PORT}" >&2
    exit 2
fi

end=$(printf '%s\n' "$cert" | sed -n 's/^notAfter=//p')
subject=$(printf '%s\n' "$cert" | sed -n 's/^subject=//p')
issuer=$(printf '%s\n' "$cert" | sed -n 's/^issuer=//p')

end_epoch=$(date -d "$end" +%s 2>/dev/null || date -j -f '%b %d %H:%M:%S %Y %Z' "$end" +%s 2>/dev/null || true)
if [ -z "$end_epoch" ]; then
    echo "ERROR: could not parse certificate expiry: $end" >&2
    exit 2
fi
now_epoch=$(date +%s)
days=$(( (end_epoch - now_epoch) / 86400 ))

echo "host:     ${HOST}:${PORT}"
echo "subject:  ${subject}"
echo "issuer:   ${issuer}"
echo "expires:  ${end} (${days} day(s))"
if [ "$subject" = "$issuer" ]; then
    echo "note:     self-signed certificate"
fi

if [ "$days" -lt 0 ]; then
    echo "ERROR: certificate has expired" >&2
    exit 2
fi
if [ "$days" -lt "$FAIL_DAYS" ]; then
    echo "ERROR: certificate expires in ${days} day(s), below the ${FAIL_DAYS}-day threshold" >&2
    exit 2
fi
if [ "$days" -lt "$WARN_DAYS" ]; then
    echo "WARN: certificate expires in ${days} day(s), below the ${WARN_DAYS}-day warning threshold"
    exit 1
fi

echo "OK: certificate is valid for ${days} more day(s)"
