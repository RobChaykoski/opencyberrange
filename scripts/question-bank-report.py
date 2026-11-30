#!/usr/bin/env python3
"""Report every question the platform can ask and its review state.

Reads the same aggregator the admin view uses. Run it after adding content to
see the new questions, their source, and what still needs a human review.

Usage:
    python scripts/question-bank-report.py
    python scripts/question-bank-report.py --institution default
    python scripts/question-bank-report.py --json
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "platform" / "backend"))

from app.database import SessionLocal
from app.services import question_bank


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--institution", default="default")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    db = SessionLocal()
    try:
        data = question_bank.all_questions(db, args.institution)
    finally:
        db.close()

    summary = data["summary"]
    banks: dict[tuple[str, str], dict] = defaultdict(
        lambda: {"total": 0, "reviewed": 0, "unreviewed": 0, "flagged": 0}
    )
    for question in data["questions"]:
        row = banks[(question["source"], question["source_label"])]
        row["total"] += 1
        status = question["review"]["status"]
        row[status] = row.get(status, 0) + 1

    if args.json:
        print(json.dumps({"summary": summary, "banks": [
            {"source": source, "label": label, **counts}
            for (source, label), counts in sorted(banks.items())
        ]}, indent=2))
        return 0

    print("Question bank")
    print("=" * 40)
    print(f"total {summary['total']} · reviewed {summary['reviewed']} · "
          f"unreviewed {summary['unreviewed']} · flagged {summary['flagged']}")
    print("by source: " + ", ".join(
        f"{source} {count}" for source, count in sorted(summary["by_source"].items())
    ))
    print(f"authored with the answer first: {summary['correct_first']} "
          "(the API shuffles per learner)")
    print()
    for (source, label), counts in sorted(banks.items()):
        print(
            f"{source:14} {label[:48]:48} "
            f"{counts['total']:3} total  {counts['reviewed']:3} reviewed  "
            f"{counts['unreviewed']:3} unreviewed  {counts['flagged']:3} flagged"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
