#!/usr/bin/env python3
"""Check that docs/COUNTS.md matches the lab tree.

Adding a lab used to require editing four tests, the counts page, the scope
page, the outcomes file, and the review queue. The tests now compare sources
(labs vs contracts vs manifests) instead of a pinned number; this gate is the
one place that pins the published counts.

Usage:
    python scripts/check-lab-counts.py --check
    python scripts/check-lab-counts.py --write
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
LABS = ROOT / "platform" / "labs"
MANIFESTS = ROOT / "platform" / "tester" / "manifests"
CONTRACTS = ROOT / "platform" / "backend" / "app" / "data" / "competency-contracts.yaml"
COUNTS = ROOT / "docs" / "COUNTS.md"

ROW_RE = re.compile(r"^\|\s*(?P<label>[^|]+?)\s*\|\s*\*\*(?P<value>\d+)\*\*\s*\|")


def _lab_docs() -> list[dict]:
    docs = []
    for path in LABS.rglob("lab.yaml"):
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        except (OSError, yaml.YAMLError):
            continue
        docs.append(data if isinstance(data, dict) else {})
    return docs


def compute() -> dict[str, int]:
    labs = _lab_docs()
    slugs = {path.parent.name for path in LABS.rglob("lab.yaml")}
    manifests = len(list(MANIFESTS.glob("*.yaml")))
    contracts = yaml.safe_load(CONTRACTS.read_text(encoding="utf-8")) or {}
    with_workbook = sum(1 for lab in labs if str(lab.get("workbook") or "").strip())
    public = sum(
        1 for lab in labs if (lab.get("visibility") or "public") == "public"
    )
    course = sum(1 for lab in labs if (lab.get("visibility") or "") == "course")
    tracks = {
        path.name
        for path in LABS.iterdir()
        if path.is_dir() and not path.name.startswith("_")
    }
    return {
        "Lab definitions": len(labs),
        "Unique lab slugs": len(slugs),
        "Tester manifests": manifests,
        "Competency contracts": len(contracts.get("labs") or {}),
        "Labs with a workbook link": with_workbook,
        "Labs without a workbook link": len(labs) - with_workbook,
        "Public catalogue labs": public,
        "Course-scoped labs": course,
        "Tracks": len(tracks),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="verify the page (default)")
    mode.add_argument("--write", action="store_true", help="update the page")
    args = parser.parse_args()

    expected = compute()
    lines = COUNTS.read_text(encoding="utf-8").splitlines()
    seen: set[str] = set()
    mismatches: list[tuple[str, int, int]] = []

    for index, line in enumerate(lines):
        match = ROW_RE.match(line)
        if not match:
            continue
        label = match.group("label").strip()
        if label not in expected:
            continue
        seen.add(label)
        current = int(match.group("value"))
        want = expected[label]
        if current != want:
            mismatches.append((label, current, want))
            if args.write:
                lines[index] = line.replace(
                    f"**{current}**", f"**{want}**", 1
                )

    missing = sorted(set(expected) - seen)
    if missing:
        print(f"ERROR: COUNTS.md is missing rows: {', '.join(missing)}", file=sys.stderr)
        return 1

    if args.write:
        COUNTS.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"wrote {COUNTS.relative_to(ROOT)}")
        return 0

    if mismatches:
        print("FAILED: docs/COUNTS.md is stale", file=sys.stderr)
        for label, current, want in mismatches:
            print(f"  {label}: page {current}, tree {want}", file=sys.stderr)
        print("Run python scripts/check-lab-counts.py --write", file=sys.stderr)
        return 1

    print(f"OK: {len(seen)} computable count(s) match the lab tree")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
