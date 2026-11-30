#!/usr/bin/env python3
"""Pilot 2 funnel and gate.

Reads the platform's own records for exercise one (registration, launch, first
flag, completion, time on task, return, surveys, issues, support tickets) and
the fresh-eyes tally from ``docs/human-verification.yaml``.

Usage:
    python scripts/pilot-metrics.py
    python scripts/pilot-metrics.py --days 14 --lab linux-1-1-ssh-service-detection
    python scripts/pilot-metrics.py --json
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1] if "__file__" in globals() else Path.cwd()
for _candidate in (ROOT / "platform" / "backend", Path("/app")):
    if _candidate.is_dir() and str(_candidate) not in sys.path:
        sys.path.insert(0, str(_candidate))

from app.database import SessionLocal
from app.models import (
    FlagAttempt,
    JourneyTicket,
    Lab,
    LabCompletion,
    LabIssue,
    LabSession,
    SurveyResponse,
    User,
)
from sqlalchemy import func

FIRST_LAB = "linux-1-1-ssh-service-detection"
GATE_TARGET = 10
GATE_PASS = 8
GATE_MINUTES = 15


def _ledger(path: Path) -> dict:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError):
        return {"available": False, "fresh_eyes": 0, "passed": 0, "author": 0}
    runs = data.get("runs") or []
    fresh = [run for run in runs if run.get("kind") == "fresh_eyes"]
    passed = [
        run
        for run in fresh
        if run.get("completed")
        and run.get("first_flag_correct")
        and run.get("help") == "none"
        and (run.get("minutes") is not None)
        and run["minutes"] <= GATE_MINUTES
    ]
    return {
        "available": True,
        "runs": len(runs),
        "fresh_eyes": len(fresh),
        "passed": len(passed),
        "author": sum(1 for run in runs if run.get("kind") == "author"),
        "staff": sum(1 for run in runs if run.get("kind") == "staff"),
        "defects": sum(1 for run in runs if run.get("issues") or not run.get("completed")),
    }


def metrics(days: int, lab_slug: str, ledger_path: Path) -> dict:
    since = datetime.now(UTC).replace(tzinfo=None) - timedelta(days=days)
    db = SessionLocal()
    try:
        lab_id = (
            db.query(Lab.id).filter(Lab.slug == lab_slug).scalar()
        )
        student = User.role == "student"
        new_users = (
            db.query(func.count(User.id))
            .filter(User.created_at >= since, student)
            .scalar()
            or 0
        )
        launches = (
            db.query(func.count(LabSession.id))
            .filter(LabSession.lab_id == lab_id, LabSession.started_at >= since)
            .scalar()
            or 0
        )
        launch_users = (
            db.query(func.count(func.distinct(LabSession.user_id)))
            .filter(LabSession.lab_id == lab_id, LabSession.started_at >= since)
            .scalar()
            or 0
        )
        attempts = (
            db.query(func.count(FlagAttempt.id))
            .filter(FlagAttempt.lab_id == lab_id, FlagAttempt.attempted_at >= since)
            .scalar()
            or 0
        )
        attempt_users = (
            db.query(func.count(func.distinct(FlagAttempt.user_id)))
            .filter(FlagAttempt.lab_id == lab_id, FlagAttempt.attempted_at >= since)
            .scalar()
            or 0
        )
        completions = (
            db.query(func.count(LabCompletion.id))
            .filter(
                LabCompletion.lab_id == lab_id,
                LabCompletion.completed_at >= since,
            )
            .scalar()
            or 0
        )
        completion_users = (
            db.query(func.count(func.distinct(LabCompletion.user_id)))
            .filter(
                LabCompletion.lab_id == lab_id,
                LabCompletion.completed_at >= since,
            )
            .scalar()
            or 0
        )
        within_15 = (
            db.query(func.count(LabCompletion.id))
            .filter(
                LabCompletion.lab_id == lab_id,
                LabCompletion.completed_at >= since,
                LabCompletion.time_spent_minutes <= GATE_MINUTES,
            )
            .scalar()
            or 0
        )
        avg_minutes = (
            db.query(func.avg(LabCompletion.time_spent_minutes))
            .filter(
                LabCompletion.lab_id == lab_id,
                LabCompletion.completed_at >= since,
            )
            .scalar()
        )
        returned = (
            db.query(func.count())
            .select_from(
                db.query(LabCompletion.user_id)
                .filter(LabCompletion.completed_at >= since)
                .group_by(LabCompletion.user_id)
                .having(func.count(func.distinct(LabCompletion.lab_id)) >= 2)
                .subquery()
            )
            .scalar()
            or 0
        )
        surveys = (
            db.query(func.count(SurveyResponse.id))
            .filter(SurveyResponse.submitted_at >= since)
            .scalar()
            or 0
        )
        issue_rows = (
            db.query(LabIssue.status, func.count(LabIssue.id))
            .filter(LabIssue.created_at >= since)
            .group_by(LabIssue.status)
            .all()
        )
        support_rows = (
            db.query(JourneyTicket.status, func.count(JourneyTicket.id))
            .filter(
                JourneyTicket.ticket_type == "support",
                JourneyTicket.created_at >= since,
            )
            .group_by(JourneyTicket.status)
            .all()
        )
        return {
            "window_days": days,
            "lab": lab_slug,
            "funnel": {
                "new_students": new_users,
                "launches": launches,
                "launch_learners": launch_users,
                "flag_attempts": attempts,
                "flag_learners": attempt_users,
                "completions": completions,
                "completion_learners": completion_users,
                "within_15_minutes": within_15,
                "avg_minutes": round(float(avg_minutes), 1) if avg_minutes else None,
                "returned_for_second_lab": returned,
                "surveys": surveys,
            },
            "issues": {status: count for status, count in issue_rows},
            "support_tickets": {status: count for status, count in support_rows},
            "gate": _ledger(ledger_path),
        }
    finally:
        db.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--lab", default=FIRST_LAB)
    parser.add_argument("--ledger", default="docs/human-verification.yaml")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    data = metrics(args.days, args.lab, ROOT / args.ledger)
    if args.json:
        print(json.dumps(data, indent=2))
        return 0

    funnel = data["funnel"]
    gate = data["gate"]
    print(f"Pilot 2 metrics · {data['lab']} · last {args.days} days")
    print("=" * 56)
    print(f"new student accounts       {funnel['new_students']}")
    print(f"lab launches              {funnel['launches']} ({funnel['launch_learners']} learners)")
    print(f"first flag attempts       {funnel['flag_attempts']} ({funnel['flag_learners']} learners)")
    print(f"completions               {funnel['completions']} ({funnel['completion_learners']} learners)")
    print(f"within 15 minutes         {funnel['within_15_minutes']}")
    print(f"average time on task      {funnel['avg_minutes'] or 'n/a'} min")
    print(f"returned for a second lab {funnel['returned_for_second_lab']}")
    print(f"survey responses          {funnel['surveys']}")
    print(f"lab issues                {data['issues'] or 'none'}")
    print(f"support tickets           {data['support_tickets'] or 'none'}")
    if gate.get("available"):
        status = "PASS" if gate["passed"] >= GATE_PASS else "IN PROGRESS"
        print(
            f"gate (ledger)             {gate['passed']}/{GATE_TARGET} "
            f"fresh-eyes pass · {gate['fresh_eyes']} fresh-eyes runs · "
            f"{gate['author']} author · {gate['defects']} defects · {status}"
        )
    else:
        print("gate (ledger)             ledger not found")
    return 0


if __name__ == "__main__":
    sys.exit(main())
