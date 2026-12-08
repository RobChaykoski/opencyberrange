"""The restore drill must not fail on rows written after the backup.

`activity_events` is append-only, so a restore taken before the drill naturally
holds fewer rows than the live table. The drill has to accept that, and still
fail when the backup holds *more* rows than live, which would mean rows vanished
from production.

The test drives the real script with a stub `docker` on PATH, so it exercises
the comparison logic rather than asserting on its source text.
"""

from __future__ import annotations

import os
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts" / "restore-drill.sh"

pytestmark = pytest.mark.skipif(
    sys.platform == "win32", reason="exercises a bash script"
)

STUB = """#!/usr/bin/env bash
# Stub docker: answer the drill's psql counts, accept createdb/pg_restore/dropdb.
for arg in "$@"; do
  case "$arg" in
    createdb|pg_restore|dropdb) exit 0 ;;
  esac
done

db=""
for arg in "$@"; do
  case "$arg" in
    labdb_restore_drill_*) db="restored" ;;
    labdb) db="live" ;;
  esac
done
query="${!#}"
if [[ "$query" == *activity_events* ]]; then
  table=ACTIVITY
elif [[ "$query" == *users* ]]; then
  table=USERS
else
  echo 0
  exit 0
fi
if [ "$db" = "restored" ]; then
  eval "echo \\${STUB_RESTORED_$table:-0}"
else
  eval "echo \\${STUB_LIVE_$table:-0}"
fi
"""


def _run(tmp_path: Path, **counts: int) -> subprocess.CompletedProcess:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    stub = bin_dir / "docker"
    stub.write_text(STUB, encoding="utf-8")
    stub.chmod(0o755)

    backups = tmp_path / "backups"
    backups.mkdir(exist_ok=True)
    (backups / "ocr-backup-20261207-031501.dump").write_bytes(b"stub")

    env = {
        **os.environ,
        **{f"STUB_{key.upper()}": str(value) for key, value in counts.items()},
        "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
        "BACKUP_DIR": str(backups),
        "TABLES": "users activity_events",
    }
    return subprocess.run(
        ["bash", str(SCRIPT)], capture_output=True, text=True, env=env
    )


def test_append_only_table_may_lag_behind_live_without_failing(tmp_path):
    result = _run(
        tmp_path,
        live_users=50,
        restored_users=50,
        live_activity=100,
        restored_activity=90,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "ok (append-only)" in result.stdout
    assert "DRILL PASSED" in result.stdout


def test_backup_with_more_rows_than_live_still_fails(tmp_path):
    result = _run(
        tmp_path,
        live_users=50,
        restored_users=50,
        live_activity=100,
        restored_activity=120,
    )
    assert result.returncode == 1
    assert "MISMATCH" in result.stdout
    assert "DRILL FAILED" in result.stderr


def test_non_append_only_table_must_match_exactly(tmp_path):
    result = _run(
        tmp_path,
        live_users=50,
        restored_users=49,
        live_activity=100,
        restored_activity=90,
    )
    assert result.returncode == 1
    assert "MISMATCH" in result.stdout


def test_unreadable_count_fails_the_drill(tmp_path):
    result = _run(
        tmp_path,
        live_users=50,
        restored_users="not-a-number",
        live_activity=100,
        restored_activity=90,
    )
    assert result.returncode == 1
    assert "UNREADABLE" in result.stdout
