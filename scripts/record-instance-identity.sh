#!/usr/bin/env bash
# Record this host's deployment identity for the admin UI.
#
# The witness/collector is optional. This file is the local, authoritative
# record the UI reads to answer "which instance is this, and is it a failover?"
# It never probes a peer, never promotes a database, and never writes SQL.
#
# Usage:
#   sudo bash scripts/record-instance-identity.sh \
#       --node prod --environment production --role primary
#
#   sudo bash scripts/record-instance-identity.sh \
#       --node dev --environment production --role primary \
#       --expected-primary prod --mode failover \
#       --promoted-from prod --promoted-at 2026-12-06T18:45:00Z \
#       --note "Promoted after the production host failed to boot."
#
#   sudo bash scripts/record-instance-identity.sh --clear
#
# Without --mode, the mode is derived: a standby is "standby"; a primary whose
# node differs from --expected-primary is "failover"; otherwise "primary".
set -euo pipefail

IDENTITY_FILE="${OCR_INSTANCE_FILE:-/etc/ocr-ha/identity.json}"
NODE=""
ENVIRONMENT=""
ROLE=""
MODE=""
EXPECTED_PRIMARY=""
PROMOTED_AT=""
PROMOTED_FROM=""
NOTE=""
CLEAR=0

while [ $# -gt 0 ]; do
  case "$1" in
    --node) NODE="$2"; shift 2 ;;
    --environment) ENVIRONMENT="$2"; shift 2 ;;
    --role) ROLE="$2"; shift 2 ;;
    --mode) MODE="$2"; shift 2 ;;
    --expected-primary) EXPECTED_PRIMARY="$2"; shift 2 ;;
    --promoted-at) PROMOTED_AT="$2"; shift 2 ;;
    --promoted-from) PROMOTED_FROM="$2"; shift 2 ;;
    --note) NOTE="$2"; shift 2 ;;
    --clear) CLEAR=1; shift ;;
    -h|--help)
      sed -n '2,25p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
      exit 0
      ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done

if [ "$CLEAR" -eq 1 ]; then
  rm -f "$IDENTITY_FILE"
  echo "cleared $IDENTITY_FILE"
  exit 0
fi

case "$ROLE" in
  primary|standby) ;;
  *) echo "--role must be primary or standby" >&2; exit 2 ;;
esac
case "$MODE" in
  ""|primary|standby|failover) ;;
  *) echo "--mode must be primary, standby, or failover" >&2; exit 2 ;;
esac
[ -n "$NODE" ] || { echo "--node is required" >&2; exit 2; }

if [ -z "$MODE" ]; then
  if [ "$ROLE" = "standby" ]; then
    MODE="standby"
  elif [ -n "$EXPECTED_PRIMARY" ] && [ "$EXPECTED_PRIMARY" != "$NODE" ]; then
    MODE="failover"
  else
    MODE="primary"
  fi
fi

if [ "$MODE" = "failover" ] && [ -z "$PROMOTED_FROM" ]; then
  PROMOTED_FROM="$EXPECTED_PRIMARY"
fi
if [ "$MODE" = "failover" ] && [ -z "$PROMOTED_AT" ]; then
  PROMOTED_AT="$(date -u +%FT%TZ)"
fi

install -d -m 0750 "$(dirname "$IDENTITY_FILE")" 2>/dev/null || true

UMASK_BACKUP=$(umask)
umask 027
python3 - "$IDENTITY_FILE" "$NODE" "$ENVIRONMENT" "$ROLE" "$MODE" \
  "$EXPECTED_PRIMARY" "$PROMOTED_AT" "$PROMOTED_FROM" "$NOTE" <<'PY'
import json, os, sys, tempfile

path, node, environment, role, mode, expected, promoted_at, promoted_from, note = sys.argv[1:]
record = {
    "node": node,
    "environment": environment or None,
    "role": role,
    "mode": mode,
    "expected_primary": expected or None,
    "promoted_at": promoted_at or None,
    "promoted_from": promoted_from or None,
    "note": note or None,
}
record = {key: value for key, value in record.items() if value is not None}
directory = os.path.dirname(path) or "."
fd, temporary = tempfile.mkstemp(dir=directory, prefix=".identity-")
with os.fdopen(fd, "w", encoding="utf-8") as handle:
    json.dump(record, handle, indent=2, sort_keys=True)
    handle.write("\n")
os.replace(temporary, path)
PY
umask "$UMASK_BACKUP"

chmod 0640 "$IDENTITY_FILE" 2>/dev/null || true
echo "recorded $IDENTITY_FILE"
cat "$IDENTITY_FILE"
