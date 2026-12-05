#!/usr/bin/env python3
"""Fail a commit when a staged covered file no longer matches the lock.

`supply_chain.py --check` hashes the working tree, which is right for CI but
wrong for a pre-commit hook (it would flag unrelated unstaged edits). This
checks the index instead: for every staged file under a covered directory, the
blob that will be committed must match the lock's hash.

Usage:
    python scripts/check-lock-staged.py
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "supply-chain.lock.json"
COVERED = (
    "platform/backend/app/",
    "platform/backend/alembic/",
    "platform/frontend/src/",
)


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=False)


def main() -> int:
    staged = git("diff", "--cached", "--name-only", "--diff-filter=ACMR").stdout.splitlines()
    covered = [p for p in staged if p.startswith(COVERED)]
    if not covered:
        return 0

    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    locked = {name: entry.get("sha256") for name, entry in (lock.get("files") or {}).items()}

    problems: list[str] = []
    for path in covered:
        blob = subprocess.run(
            ["git", "cat-file", "blob", f":{path}"],
            cwd=ROOT,
            capture_output=True,
        )
        if blob.returncode != 0:
            problems.append(f"cannot read staged blob: {path}")
            continue
        digest = hashlib.sha256(blob.stdout).hexdigest()
        expected = locked.get(path)
        if expected is None:
            problems.append(f"new covered file not in lock: {path}")
        elif expected != digest:
            problems.append(f"stale lock entry: {path}")

    if not problems:
        return 0

    print("supply-chain lock does not match the staged tree:")
    for problem in problems:
        print(f"  - {problem}")
    print()
    print("Fix:")
    print("  python scripts/supply_chain.py --update")
    print("  python scripts/generate-integrity-manifest.py")
    print("  python scripts/supply_chain.py --update")
    print("  gpg --detach-sign --armor supply-chain.lock.json")
    print("  git add supply-chain.lock.json supply-chain.lock.json.asc \\")
    print("          platform/backend/app/data/software-integrity.json")
    return 1


if __name__ == "__main__":
    sys.exit(main())
