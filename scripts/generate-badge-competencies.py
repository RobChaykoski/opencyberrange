#!/usr/bin/env python3
"""Generate explicit per-badge competency lists for level certificates.

A level badge is earned by completing every required exercise in a track level.
This script derives that badge's competency list from the reviewed lab
contracts of the labs in the level, so each badge carries an explicit,
reviewable competency mapping instead of only inheriting one implicitly.

Usage:
    python scripts/generate-badge-competencies.py
    python scripts/generate-badge-competencies.py --check
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "platform" / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

from app.services.lab_naming import parse_lab_slug  # noqa: E402

LABS = ROOT / "platform" / "labs"
CONTRACTS = BACKEND / "app" / "data" / "competency-contracts.yaml"
OUTPUT = BACKEND / "app" / "data" / "badge-competencies.yaml"


def load_yaml(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def build() -> dict:
    contracts = load_yaml(CONTRACTS).get("labs") or {}
    badges: dict[str, dict] = {}
    for path in sorted(LABS.rglob("lab.yaml")):
        slug = path.parent.name
        if slug not in contracts:
            continue
        track, level, _number = parse_lab_slug(slug)
        if not track or level is None:
            continue
        key = f"{track}:{level}"
        entry = badges.setdefault(
            key,
            {
                "track_slug": track,
                "level_number": int(level),
                "labs": [],
                "competencies": set(),
            },
        )
        entry["labs"].append(slug)
        for item in contracts[slug].get("competency_ids") or []:
            if isinstance(item, dict) and item.get("id"):
                entry["competencies"].add(str(item["id"]))
    rendered = {}
    for key in sorted(badges, key=lambda value: (badges[value]["track_slug"], badges[value]["level_number"])):
        entry = badges[key]
        rendered[key] = {
            "track_slug": entry["track_slug"],
            "level_number": entry["level_number"],
            "labs": sorted(entry["labs"]),
            "competencies": sorted(entry["competencies"]),
        }
    return {
        "version": "1.0",
        "generated_by": "scripts/generate-badge-competencies.py",
        "source": "platform/backend/app/data/competency-contracts.yaml",
        "note": (
            "Each entry is the explicit competency list for the level badge of "
            "that track and level, derived from the reviewed contracts of the "
            "labs in the level."
        ),
        "badges": rendered,
    }


def render(document: dict) -> str:
    return yaml.safe_dump(document, sort_keys=False, width=100)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if the file is stale")
    args = parser.parse_args()
    content = render(build())
    if args.check:
        if not OUTPUT.is_file() or OUTPUT.read_text(encoding="utf-8") != content:
            print(
                f"FAILED: {OUTPUT.relative_to(ROOT)} is stale; run python scripts/generate-badge-competencies.py",
                file=sys.stderr,
            )
            return 1
        count = len(build()["badges"])
        print(f"OK: {count} badge competency lists are current")
        return 0
    OUTPUT.write_text(content, encoding="utf-8")
    print(f"wrote {OUTPUT.relative_to(ROOT)} ({len(build()['badges'])} badges)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
