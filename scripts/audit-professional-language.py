#!/usr/bin/env python3
"""Advisory scan for genre language in lab metadata.

    python scripts/audit-professional-language.py --summary
    python scripts/audit-professional-language.py --fail-on 5

Reads each lab.yaml and checks the learner-facing fields for gamified or genre
language that the professional scenario standard asks us to rewrite. This is a
migration tracker, not a hard gate yet: run it, fix the labs you touch, and
lower the count release by release.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
LABS = ROOT / "platform" / "labs"

FIELDS = ("title", "description", "scenario", "learning_outcomes", "category")
TERMS = {
    "pwn": "genre language; say assess or compromise",
    "pwned": "genre language",
    "root the box": "genre language",
    "hack the box": "genre language",
    "cyber warrior": "heroic framing",
    "ninja": "genre language",
    "l33t": "genre language",
    "leet": "genre language",
    "destroy": "asks for damage rather than evidence",
    "smash": "asks for damage rather than evidence",
    "game over": "game framing",
    "boss": "game framing",
}


def _text(row: dict) -> str:
    parts: list[str] = []
    for field in FIELDS:
        value = row.get(field)
        if isinstance(value, list):
            parts.extend(str(item) for item in value)
        elif value:
            parts.append(str(value))
    return "\n".join(parts)


def scan() -> dict[str, list[str]]:
    findings: dict[str, list[str]] = {}
    patterns = {term: re.compile(rf"\b{re.escape(term)}\b", re.I) for term in TERMS}
    for path in sorted(LABS.rglob("lab.yaml")):
        try:
            row = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError:
            continue
        text = _text(row)
        hits = [term for term, pattern in patterns.items() if pattern.search(text)]
        if hits:
            findings[path.parent.name] = hits
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", action="store_true")
    parser.add_argument(
        "--fail-on",
        type=int,
        default=0,
        help="return non-zero when more than this many labs match (0 = never)",
    )
    args = parser.parse_args()

    findings = scan()
    for slug, terms in findings.items():
        print(f"{slug}: {', '.join(sorted(set(terms)))}")
    print(f"professional language: {len(findings)} lab(s) with genre language")

    if args.fail_on and len(findings) > args.fail_on:
        print(
            f"FAIL: {len(findings)} labs exceed the allowance of {args.fail_on}",
            file=sys.stderr,
        )
        return 1
    if args.summary and not findings:
        print("OK: no genre language found in learner-facing lab fields")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
