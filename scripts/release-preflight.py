#!/usr/bin/env python3
"""Release preflight: fail before a tag if the tree is not release-ready.

Checks, in order:

1. The index and working tree have no content changes (line endings excepted).
2. Version strings agree in versions.yaml, version.py, and package.json.
3. supply-chain.lock.json names the same release.
4. The lock verifies against the pinned release key and fingerprint.
5. The runtime integrity manifest regenerates byte-identical.
6. The CI run for HEAD has completed successfully (unless --skip-ci).

Run from the repository root before `git tag -s`:

    python scripts/release-preflight.py
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FINGERPRINT = "68A817762C831475F00DB54E775050A4C4921814"
KEY = "docs/release-signing-key.asc"
MANIFEST = "platform/backend/app/data/software-integrity.json"


def run(*args: str, capture: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        args,
        cwd=ROOT,
        capture_output=capture,
        text=True,
        check=False,
    )


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def check_clean_tree() -> None:
    if run("git", "diff", "--quiet").returncode != 0:
        fail("working tree has uncommitted content")
    if run("git", "diff", "--cached", "--quiet").returncode != 0:
        fail("index has staged changes")
    untracked = run("git", "ls-files", "--others", "--exclude-standard").stdout.strip()
    if untracked:
        fail(f"untracked files present:\n{untracked}")
    print("ok: tree is clean")


def check_versions() -> str:
    import yaml

    versions = yaml.safe_load((ROOT / "versions.yaml").read_text(encoding="utf-8"))
    platform = versions["platform"]["version"]
    release = versions["release"]["version"]
    development = versions["development"]["version"]
    if not (platform == release == development):
        fail(
            "versions.yaml disagrees with itself: "
            f"platform={platform} release={release} development={development}"
        )

    version_py = (ROOT / "platform/backend/app/version.py").read_text(encoding="utf-8")
    if f'APP_VERSION = "{platform}"' not in version_py:
        fail("platform/backend/app/version.py APP_VERSION does not match versions.yaml")

    package = json.loads(
        (ROOT / "platform/frontend/package.json").read_text(encoding="utf-8")
    )
    if package.get("version") != platform:
        fail("platform/frontend/package.json version does not match versions.yaml")

    print(f"ok: version {platform} agrees across files")
    return platform


def check_lock(version: str) -> None:
    lock = json.loads((ROOT / "supply-chain.lock.json").read_text(encoding="utf-8"))
    if lock.get("release") != version:
        fail(
            f"supply-chain.lock.json release is {lock.get('release')!r}, "
            f"expected {version!r}; run scripts/supply_chain.py --update"
        )

    result = run(
        sys.executable,
        "scripts/supply_chain.py",
        "--check",
        "--signature",
        "supply-chain.lock.json.asc",
        "--gpg-public-key",
        KEY,
        "--gpg-fingerprint",
        FINGERPRINT,
    )
    if result.returncode != 0:
        fail(f"supply-chain lock did not verify:\n{result.stdout}{result.stderr}")
    print("ok: lock names the release and verifies against the pinned key")


def check_manifest() -> None:
    result = run(sys.executable, "scripts/generate-integrity-manifest.py")
    if result.returncode != 0:
        fail(f"integrity manifest generation failed:\n{result.stdout}{result.stderr}")
    if run("git", "diff", "--quiet", "--", MANIFEST).returncode != 0:
        fail(
            f"{MANIFEST} was stale; it is now regenerated. Commit it and re-run."
        )
    print("ok: integrity manifest is current")


def check_ci() -> None:
    gh = run("gh", "run", "list", "--branch", "main", "--limit", "40",
             "--json", "databaseId,name,workflowName,headSha,status,conclusion")
    if gh.returncode != 0:
        fail(f"could not read CI status:\n{gh.stderr.strip()}")
    head = run("git", "rev-parse", "HEAD").stdout.strip()
    # Every gate that triggered for this commit must be green, not just CI.
    ignored = {"Dependabot Updates", "Publish documentation"}
    runs = [
        r
        for r in json.loads(gh.stdout)
        if r["headSha"] == head and r["workflowName"] not in ignored
    ]
    if not runs:
        fail("no workflow run found for HEAD; push the commit first")

    bad = [
        r
        for r in runs
        if r["status"] != "completed" or r["conclusion"] != "success"
    ]
    if bad:
        listing = "\n".join(
            f"  {r['workflowName']}: {r['status']}/{r['conclusion'] or 'pending'}"
            for r in bad
        )
        fail(f"gates are not green for HEAD:\n{listing}")

    names = ", ".join(sorted({r["workflowName"] for r in runs}))
    print(f"ok: all {len(runs)} triggered gate(s) are green ({names})")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-ci", action="store_true", help="skip the CI gate")
    args = parser.parse_args()

    check_clean_tree()
    version = check_versions()
    check_lock(version)
    check_manifest()
    if not args.skip_ci:
        check_ci()

    print("\npreflight passed: the tree is ready to tag")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
