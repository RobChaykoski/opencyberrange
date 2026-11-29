#!/usr/bin/env python3
"""Dispose of due evidence for one course, with a dry run by default.

    python scripts/retention-dispose.py --course-id 19
    python scripts/retention-dispose.py --course-id 19 --apply --note "2027 audit"

Policy resolution is in ``app/services/evidence_retention.py``. Legal holds and
program-policy artifacts are never selected. The run is recorded in
``retention_runs`` either way, so a preview is auditable.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "platform" / "backend"
sys.path.insert(0, str(BACKEND))

from app.database import SessionLocal
from app.services.evidence_retention import dispose
from sqlalchemy import text


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--course-id", type=int, required=True)
    parser.add_argument("--institution-id", default="default")
    parser.add_argument("--actor-id", type=int, default=None)
    parser.add_argument("--now", default=None, help="ISO timestamp for a replay")
    parser.add_argument("--note", default="")
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Delete the due rows. Without this flag the run only previews.",
    )
    args = parser.parse_args()

    now = datetime.fromisoformat(args.now) if args.now else None
    db = SessionLocal()
    try:
        if db.bind and db.bind.dialect.name == "postgresql":
            db.execute(
                text("select set_config('ocr.institution_id', :tenant, false)"),
                {"tenant": args.institution_id},
            )
        result = dispose(
            db,
            args.course_id,
            actor_id=args.actor_id,
            now=now,
            apply=args.apply,
            note=args.note,
        )
    finally:
        db.close()

    mode = "deleted" if args.apply else "would delete"
    print(
        f"course {args.course_id}: {mode} {result['evidence_deleted' if args.apply else 'evidence_due']} "
        f"evidence record(s); run {result['run_id']}"
    )
    if result["policy_counts"]:
        for policy, count in sorted(result["policy_counts"].items()):
            print(f"  {policy}: {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
