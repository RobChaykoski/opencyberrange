#!/usr/bin/env python3
"""Verify the beginner-help coverage contract.

    python scripts/check-beginner-help.py --summary

Checks that the learner guide answers the six questions every beginner has
before their first lab, that each answer is substantive, and that the key term
for the answer is present. See docs/BEGINNER-HELP-COVERAGE.md.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "docs" / "LEARNER-COURSE-GUIDE.md"

# heading -> (required term, minimum non-empty lines, why)
SECTIONS = {
    "Where the terminal is": ("terminal", 2, "names the terminal in the desktop"),
    "Which machine to use": ("desktop", 2, "says it is the browser desktop"),
    "Where commands are entered": ("terminal", 2, "says commands go in the terminal"),
    "Where lab hostnames come from": ("hostname", 2, "points at the briefing"),
    "What a flag looks like": ("OCR{", 2, "shows the flag format"),
    "Where flag submission happens": ("Flag", 2, "names the submission surface"),
}


def sections(text: str) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    current: str | None = None
    for line in text.splitlines():
        if line.startswith("### "):
            current = line[4:].strip()
            found[current] = []
        elif line.startswith("## "):
            current = None
        elif current is not None:
            found[current].append(line)
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", action="store_true")
    args = parser.parse_args()

    if not GUIDE.is_file():
        print(f"FAIL: {GUIDE} is missing", file=sys.stderr)
        return 1
    found = sections(GUIDE.read_text(encoding="utf-8"))
    errors: list[str] = []

    for heading, (term, minimum, why) in SECTIONS.items():
        body = found.get(heading)
        if body is None:
            errors.append(f"missing section: {heading} ({why})")
            continue
        text = "\n".join(body).strip()
        lines = [line for line in text.splitlines() if line.strip()]
        if len(lines) < minimum:
            errors.append(f"{heading}: answer is too short ({len(lines)} line(s))")
        if term.lower() not in text.lower():
            errors.append(f"{heading}: does not mention {term!r}")

    for error in errors:
        print(f"FAIL: {error}", file=sys.stderr)
    print(
        f"beginner help: {len(SECTIONS) - len(errors)} of {len(SECTIONS)} "
        f"question(s) covered"
    )
    if errors:
        return 1
    if args.summary:
        print("OK: the learner guide answers every beginner question")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
