#!/usr/bin/env bash
# Restore the newest backup into a scratch database and compare row counts.
#
# The live database is never modified. The scratch database is dropped on exit.
# Use this after installing or changing the backup timer, and before a release
# that includes a migration.
set -euo pipefail

BACKUP_DIR="${BACKUP_DIR:-$HOME/backups}"
DB_CONTAINER="${DB_CONTAINER:-ocr-db}"
DB_USER="${DB_USER:-labuser}"
DB_NAME="${DB_NAME:-labdb}"
TABLES="${TABLES:-users labs courses course_enrollments lab_completions achievements review_requests activity_events}"
# Rows written after the backup are expected in append-only tables, so the
# restore legitimately holds fewer rows than live. The reverse still fails: a
# backup with more rows than the live table means rows vanished from production.
APPEND_ONLY_TABLES="${APPEND_ONLY_TABLES:-activity_events}"

is_append_only() {
  case " $APPEND_ONLY_TABLES " in
    *" $1 "*) return 0 ;;
    *) return 1 ;;
  esac
}

is_count() {
  case "$1" in
    ''|*[!0-9]*) return 1 ;;
    *) return 0 ;;
  esac
}


DUMP="$(ls -t "$BACKUP_DIR"/ocr-backup-*.dump 2>/dev/null | head -1 || true)"
if [ -z "$DUMP" ]; then
  echo "ERROR: no ocr-backup-*.dump in $BACKUP_DIR" >&2
  exit 1
fi
echo "drill: restoring $DUMP"

SCRATCH="${DB_NAME}_restore_drill_$(date -u +%H%M%S)"
cleanup() { docker exec "$DB_CONTAINER" dropdb -U "$DB_USER" --if-exists "$SCRATCH" >/dev/null 2>&1 || true; }
trap cleanup EXIT

docker exec "$DB_CONTAINER" createdb -U "$DB_USER" "$SCRATCH"
docker exec -i "$DB_CONTAINER" pg_restore -U "$DB_USER" -d "$SCRATCH" --no-owner < "$DUMP" >/dev/null
echo "drill: restore complete, comparing counts"

failed=0
for table in $TABLES; do
  live=$(docker exec "$DB_CONTAINER" psql -U "$DB_USER" -d "$DB_NAME" -tAc "select count(*) from $table")
  restored=$(docker exec "$DB_CONTAINER" psql -U "$DB_USER" -d "$SCRATCH" -tAc "select count(*) from $table")
  if ! is_count "$live" || ! is_count "$restored"; then
    printf '  %-22s live=%s restored=%s UNREADABLE\n' "$table" "$live" "$restored"
    failed=1
  elif [ "$live" = "$restored" ]; then
    printf '  %-22s %8s ok\n' "$table" "$live"
  elif is_append_only "$table" && [ "$restored" -le "$live" ]; then
    printf '  %-22s live=%s restored=%s ok (append-only)\n' "$table" "$live" "$restored"
  else
    printf '  %-22s live=%s restored=%s MISMATCH\n' "$table" "$live" "$restored"
    failed=1
  fi
done
if [ "$failed" -ne 0 ]; then
  echo "DRILL FAILED" >&2
  exit 1
fi
echo "DRILL PASSED"
