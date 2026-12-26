#!/usr/bin/env python3
"""Build GitHub Release notes for a signed tag from CHANGELOG.md.

The release workflow runs this script after the tag, version, lock, and
manifest checks pass. It refuses to build notes unless the tag matches the
release in ``versions.yaml`` and has a matching ``## [version]`` section in
``CHANGELOG.md``. Standard install, upgrade, known-issue, and rollback links are
appended so every published release carries the same operating guidance.

Usage:
    python scripts/release_notes.py --tag v5.65.89
    python scripts/release_notes.py --tag v5.65.89 --output release-notes.md
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
REPO_URL = "https://github.com/RobChaykoski/opencyberrange"
TAG_RE = re.compile(r"^v(?P<version>\d+\.\d+\.\d+(?:[-.][0-9A-Za-z.]+)?)$")


def changelog_section(changelog: str, version: str) -> str:
    heading = re.search(rf"^## \[{re.escape(version)}\][^\n]*$", changelog, re.M)
    if not heading:
        raise ValueError(
            f"CHANGELOG.md has no '## [{version}]' section; add release notes before tagging"
        )
    rest = changelog[heading.end():]
    next_heading = re.search(r"^## \[", rest, re.M)
    if next_heading:
        rest = rest[:next_heading.start()]
    body = re.sub(r"\n---+\s*$", "", rest.strip()).strip()
    if not body:
        raise ValueError(f"CHANGELOG.md section for {version} is empty")
    return body


def release_notes(tag: str, root: Path = ROOT) -> str:
    match = TAG_RE.match(tag)
    if not match:
        raise ValueError(f"tag {tag!r} is not a vMAJOR.MINOR.PATCH tag")
    version = match.group("version")

    versions = yaml.safe_load((root / "versions.yaml").read_text(encoding="utf-8"))
    platform_version = str((versions.get("platform") or {}).get("version") or "")
    if platform_version != version:
        raise ValueError(
            f"tag {tag} does not match versions.yaml platform.version {platform_version!r}"
        )

    changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    body = changelog_section(changelog, version)

    return f"""## SWOCTS Cyber Range {version}

{body}

---

### Install or upgrade

- [Quick start]({REPO_URL}#quick-start) — verify the signed tag and supply-chain lock before running the installer.
- [Server deployment]({REPO_URL}/blob/main/Manual-Lite/00_Server_Deployment/02_Local_Deployment.md)
- [Upgrade and verify]({REPO_URL}/blob/main/Manual-Lite/00_Server_Deployment/07_Upgrade_And_Verify.md)

### Known issues

Open accepted risks and deferred findings are recorded in [TRACKED-EXCEPTIONS.md]({REPO_URL}/blob/main/docs/TRACKED-EXCEPTIONS.md). Report a problem through [SUPPORT.md]({REPO_URL}/blob/main/SUPPORT.md).

### Rollback

Tag rollback images before rebuilding and follow [Deployment runbook: rollback images]({REPO_URL}/blob/main/docs/DEPLOYMENT-RUNBOOK.md#rollback-images).

The signed tag, `supply-chain.lock.json`, and `versions.yaml` are authoritative for this release. Release history: [RELEASES.md]({REPO_URL}/blob/main/docs/RELEASES.md) · [CHANGELOG.md]({REPO_URL}/blob/main/CHANGELOG.md).
"""


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, OSError):
        pass

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", required=True, help="release tag, for example v5.65.89")
    parser.add_argument("--output", help="write notes to this file instead of stdout")
    args = parser.parse_args()

    try:
        notes = release_notes(args.tag)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.output:
        Path(args.output).write_text(notes, encoding="utf-8", newline="\n")
        print(f"wrote {args.output}")
    else:
        print(notes, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
