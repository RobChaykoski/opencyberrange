#!/usr/bin/env python3
"""Tally human verification runs recorded in docs/human-verification.yaml.

A run is evidence only when a real person reached the exercise's correct flag.
The tally separates:

* coverage - how many labs a human has actually finished, and by whom;
* the pilot gate - fresh eyes completing exercise one in fifteen minutes or
  less without help, on a first correct submission;
* defects - runs where the platform refused a correct flag or the lab failed.

Usage:
    python scripts/human-verification.py
    python scripts/human-verification.py --check
    python scripts/human-verification.py --json
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "docs" / "human-verification.yaml"
LABS = ROOT / "platform" / "labs"
KINDS = {"author", "staff", "fresh_eyes"}
HELP = {"none", "self_serve", "staff"}
GATE_MINUTES = 15
GATE_TARGET = 10


def load() -> list[dict]:
    data = yaml.safe_load(LEDGER.read_text(encoding="utf-8")) or {}
    return list(data.get("runs") or [])


def validate(runs: list[dict]) -> list[str]:
    errors = []
    seen = set()
    lab_slugs = {path.parent.name for path in LABS.rglob("lab.yaml")}
    for run in runs:
        run_id = str(run.get("id") or "")
        if not run_id:
            errors.append("a run has no id")
        elif run_id in seen:
            errors.append(f"{run_id}: duplicate id")
        seen.add(run_id)
        try:
            date.fromisoformat(str(run.get("date")))
        except ValueError:
            errors.append(f"{run_id}: date must be YYYY-MM-DD")
        if run.get("kind") not in KINDS:
            errors.append(f"{run_id}: kind must be one of {sorted(KINDS)}")
        if run.get("help") not in HELP:
            errors.append(f"{run_id}: help must be one of {sorted(HELP)}")
        if not isinstance(run.get("minutes"), int) and run.get("minutes") is not None:
            errors.append(f"{run_id}: minutes must be an integer or null")
        elif isinstance(run.get("minutes"), int) and run["minutes"] < 0:
            errors.append(f"{run_id}: minutes must be non-negative")
        if not run.get("person"):
            errors.append(f"{run_id}: person is required")
        if run.get("lab") not in lab_slugs:
            errors.append(f"{run_id}: unknown lab {run.get('lab')!r}")
    return errors


def tally(runs: list[dict]) -> dict:
    people = {run["person"] for run in runs}
    labs = {run["lab"] for run in runs}
    kinds = Counter(run["kind"] for run in runs)
    gate_pass = [
        run for run in runs
        if run["kind"] == "fresh_eyes"
        and run.get("completed")
        and run.get("first_flag_correct")
        and run.get("help") == "none"
        and (run.get("minutes") if run.get("minutes") is not None else 999) <= GATE_MINUTES
    ]
    defects = [
        run for run in runs
        if run.get("issues") or not run.get("completed")
    ]
    return {
        "runs": len(runs),
        "people": len(people),
        "labs": len(labs),
        "kinds": dict(kinds),
        "gate_pass": len(gate_pass),
        "gate_target": GATE_TARGET,
        "gate_met": len(gate_pass) >= GATE_TARGET,
        "defects": len(defects),
        "defect_runs": [run["id"] for run in defects],
        "fresh_eyes": [run["id"] for run in runs if run["kind"] == "fresh_eyes"],
        "author_only_labs": sorted(
            labs - {run["lab"] for run in runs if run["kind"] != "author"}
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    runs = load()
    errors = validate(runs)
    result = tally(runs)

    if args.json:
        print(json.dumps({"tally": result, "errors": errors}, indent=2))
    else:
        print("Human verification")
        print("=" * 40)
        print(
            f"runs: {result['runs']}; people: {result['people']}; "
            f"labs: {result['labs']}"
        )
        print(
            "kinds: " + ", ".join(
                f"{kind} {count}" for kind, count in sorted(result["kinds"].items())
            )
        )
        print(
            f"pilot gate: {result['gate_pass']}/{result['gate_target']} "
            f"fresh-eyes runs within {GATE_MINUTES} minutes, no help"
        )
        print(f"defects recorded: {result['defects']}"
              + (f" ({', '.join(result['defect_runs'])})" if result["defect_runs"] else ""))
        if result["author_only_labs"]:
            print(f"labs verified only by their author: {len(result['author_only_labs'])}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
    if args.check and errors:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
