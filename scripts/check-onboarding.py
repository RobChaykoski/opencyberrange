#!/usr/bin/env python3
"""Verify the first-15-minutes onboarding surfaces exist.

    python scripts/check-onboarding.py --summary

Checks the front-end copy that answers the pre-arrival questions, the dashboard
call to action, the launch help panel, and the flag format. Time-to-complete and
comprehension are measured with the observer sheet in docs/FIRST-15-MINUTES.md.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "platform" / "frontend" / "src"

CHECKS = {
    SRC / "views" / "Login.vue": [
        "No experience required",
        "15 minutes",
        "Chrome, Edge, Firefox, or Safari",
        "What to know before you start",
    ],
    SRC / "views" / "StudentDashboard.vue": [
        "Take me to my first exercise",
        "About 15 minutes",
    ],
    SRC / "views" / "TrackDetail.vue": [
        "First time here?",
        "OCR{...}",
        "hostnames",
    ],
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", action="store_true")
    args = parser.parse_args()

    errors: list[str] = []
    checked = 0
    for path, phrases in CHECKS.items():
        if not path.is_file():
            errors.append(f"{path} is missing")
            continue
        text = path.read_text(encoding="utf-8")
        for phrase in phrases:
            checked += 1
            if phrase.lower() not in text.lower():
                errors.append(f"{path.name}: missing {phrase!r}")

    for error in errors:
        print(f"FAIL: {error}", file=sys.stderr)
    print(f"onboarding: {checked - len(errors)} of {checked} required phrase(s) present")
    if errors:
        return 1
    if args.summary:
        print("OK: the first-15-minutes onboarding surfaces are present")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
