#!/usr/bin/env python3
"""Report labs whose rotated flag is not the value the learner can find.

This is the command-line face of ``app.services.flag_rotation``, the same code
the launcher consults before seeding a session. Keeping one implementation
means the audit and the runtime cannot disagree: a lab that the audit calls
unsound is graded against its static flag, never against an unreachable seed.

Usage:
    python scripts/audit-flag-rotation.py
    python scripts/audit-flag-rotation.py --json
    python scripts/audit-flag-rotation.py --check   # exit 1 on a new finding
    python scripts/audit-flag-rotation.py --update-baseline

The known-unsound labs live in ``docs/flag-rotation-baseline.txt``. They are
safe at runtime, because the launcher grades their static value, but their
rotation contract is still wrong. ``--check`` fails only when a lab is unsound
and not already in the baseline, so a new defect cannot slip in and the existing
debt can be retired one lab at a time.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "docs" / "flag-rotation-baseline.txt"
sys.path.insert(0, str(ROOT / "platform" / "backend"))

from app.services.flag_rotation import inspect as inspect_lab
from app.services.flag_rotation import labs_root


def scan() -> list[dict]:
    results = []
    for lab_yaml in sorted(labs_root().rglob("lab.yaml")):
        rotation = inspect_lab(lab_yaml.parent)
        results.append(
            {
                "lab": lab_yaml.parent.name,
                "flag": rotation.flag,
                "mode": rotation.mode,
                "sound": rotation.sound,
                "findings": [
                    {
                        "kind": finding.kind,
                        "file": finding.file,
                        "line": finding.line,
                        "detail": finding.detail,
                    }
                    for finding in rotation.findings
                ],
            }
        )
    return results


def _baseline() -> set[str]:
    try:
        text = BASELINE.read_text(encoding="utf-8")
    except OSError:
        return set()
    return {
        line.strip()
        for line in text.splitlines()
        if line.strip() and not line.startswith("#")
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--update-baseline", action="store_true")
    args = parser.parse_args()

    results = scan()
    rotating = [item for item in results if item["mode"] != "none"]
    unsound = [item for item in results if not item["sound"]]
    known = _baseline()
    new = [item for item in unsound if item["lab"] not in known]
    retired = sorted(known - {item["lab"] for item in unsound})

    if args.update_baseline:
        BASELINE.write_text(
            "\n".join(sorted(item["lab"] for item in unsound)) + "\n",
            encoding="utf-8",
        )
        print(f"wrote {BASELINE} ({len(unsound)} labs)")
        return 0

    if args.json:
        print(json.dumps(
            {
                "labs": len(results),
                "rotating": len(rotating),
                "unsound": unsound,
                "new": new,
                "retired": retired,
            },
            indent=2,
        ))
    else:
        print("Flag rotation audit")
        print("=" * 40)
        print(
            f"labs: {len(results)}; rotating: {len(rotating)}; "
            f"unsound: {len(unsound)} (known {len(known)}, new {len(new)})"
        )
        for item in unsound:
            marker = "NEW" if item["lab"] not in known else "known"
            print(f"\n[{marker}] {item['lab']}  ({item['mode']}, {item['flag']})")
            for row in item["findings"]:
                where = f"{row['file']}:{row['line']}" if row["line"] else row["file"]
                print(f"   {where}  {row['kind']}")
                print(f"      {row['detail']}")
        if retired:
            print("\nretired from the baseline (now sound): " + ", ".join(retired))
    if args.check and new:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

