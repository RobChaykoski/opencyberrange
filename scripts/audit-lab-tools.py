#!/usr/bin/env python3
"""Inventory lab tool requirements and check them against a desktop image.

Every lab may declare a ``tools:`` list. That list is the contract with the
learner: the workbook can use those tools, and the desktop image must provide
them. This script reports the inventory, the per-track coverage, and - with
``--image`` - which declared tools the image is actually missing.

Not every entry is a binary. ``browser``, ``terminal``, ``rangebox``, ``kali``,
``phone`` and ``cyberchef`` describe the desktop or a platform surface; ``zap``
and ``arkime`` are platform/target surfaces used through the browser. Those are
listed but not checked against the image.

Usage:
    python scripts/audit-lab-tools.py
    python scripts/audit-lab-tools.py --json
    python scripts/audit-lab-tools.py --image opencyberrange/rangebox:full
    python scripts/audit-lab-tools.py --image opencyberrange/rangebox:full --check
"""

from __future__ import annotations

import argparse
import json
import shlex
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
LABS = ROOT / "platform" / "labs"
CENTRAL_TOOLS = ROOT / "platform" / "backend" / "app" / "data" / "lab-tools.yaml"
BASELINE = ROOT / "docs" / "lab-tools-baseline.txt"

# Surfaces and concepts, not binaries in the desktop image.
NON_IMAGE = {
    "browser",
    "terminal",
    "rangebox",
    "kali",
    "phone",
    "cyberchef",
    "zap",
    "arkime",
}

# Shell snippets for tools whose command name differs from the metadata.
CHECKS = {
    "ghidra": ["sh", "-c", "command -v ghidra || command -v ghidraRun"],
    "java": ["sh", "-c", "command -v java"],
    "snap7": ["python3", "-c", "import snap7"],
    "oletools": ["python3", "-c", "import oletools"],
    "volatility3": ["sh", "-c", "command -v vol.py || python3 -c 'import volatility3'"],
}


def _central_tools() -> dict[str, list[str]]:
    try:
        raw = yaml.safe_load(CENTRAL_TOOLS.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError):
        return {}
    labs = raw.get("labs") or {}
    if not isinstance(labs, dict):
        return {}
    return {
        str(slug): [str(tool).strip() for tool in (tools or []) if str(tool).strip()]
        for slug, tools in labs.items()
    }


def inventory() -> dict:
    central = _central_tools()
    counts: Counter[str] = Counter()
    by_track: Counter[str] = Counter()
    labs_by_tool: dict[str, list[str]] = defaultdict(list)
    labs: list[str] = []
    missing_metadata: list[str] = []
    sources: Counter[str] = Counter()
    tracks: Counter[str] = Counter()
    for path in sorted(LABS.rglob("lab.yaml")):
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        except (OSError, yaml.YAMLError):
            continue
        if not isinstance(data, dict):
            continue
        slug = path.parent.name
        track = path.parent.parent.name
        labs.append(slug)
        tracks[track] += 1
        declared = [
            str(item).strip()
            for item in (data.get("tools") or [])
            if str(item).strip()
        ]
        tools = declared or central.get(slug, [])
        if not tools:
            missing_metadata.append(slug)
            continue
        sources["lab.yaml" if declared else "lab-tools.yaml"] += 1
        by_track[track] += 1
        for tool in tools:
            counts[tool] += 1
            labs_by_tool[tool].append(slug)
    return {
        "labs": len(labs),
        "labs_with_tools": len(labs) - len(missing_metadata),
        "labs_without_tools": len(missing_metadata),
        "sources": dict(sources),
        "unique_tools": len(counts),
        "tools": counts.most_common(),
        "by_track": by_track.most_common(),
        "tracks": tracks.most_common(),
        "labs_by_tool": {tool: sorted(slugs) for tool, slugs in labs_by_tool.items()},
        "missing_metadata": sorted(missing_metadata),
    }


def image_check(image: str, tools: list[str]) -> dict[str, bool]:
    checked = [tool for tool in tools if tool not in NON_IMAGE]
    if not checked:
        return {}
    lines = []
    for tool in checked:
        command = CHECKS.get(tool)
        if command:
            rendered = shlex.join(command)
        else:
            rendered = f"command -v {shlex.quote(str(tool))}"
        lines.append(
            f'if {rendered} >/dev/null 2>&1; then echo "{tool}|yes"; '
            f'else echo "{tool}|no"; fi'
        )
    script = "\n".join(lines) + "\n"
    result = subprocess.run(
        ["docker", "run", "--rm", "-i", "--entrypoint", "sh", image, "-s"],
        input=script,
        text=True,
        capture_output=True,
        check=False,
    )
    status: dict[str, bool] = {}
    for line in result.stdout.splitlines():
        if "|" in line:
            tool, value = line.split("|", 1)
            status[tool.strip()] = value.strip() == "yes"
    if not status:
        raise SystemExit(result.stderr.strip() or "image check produced no output")
    return status


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--image", default="")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--check-metadata", action="store_true")
    parser.add_argument("--update-baseline", action="store_true")
    args = parser.parse_args()

    data = inventory()
    metadata_missing = set(data["missing_metadata"])

    if args.update_baseline:
        BASELINE.write_text(
            "\n".join(sorted(metadata_missing)) + "\n", encoding="utf-8"
        )
        print(f"wrote {BASELINE} ({len(metadata_missing)} labs without tools)")
        return 0

    if args.check_metadata:
        try:
            baseline = {
                line.strip()
                for line in BASELINE.read_text(encoding="utf-8").splitlines()
                if line.strip()
            }
        except OSError:
            baseline = set()
        new = sorted(metadata_missing - baseline)
        retired = sorted(baseline - metadata_missing)
        print(
            f"labs without tools: {len(metadata_missing)} "
            f"(baseline {len(baseline)}, new {len(new)})"
        )
        if retired:
            print("retired from the baseline: " + ", ".join(retired))
        for slug in new:
            print(f"  NEW lab without tools metadata: {slug}")
        if new:
            return 1
        if not args.image:
            return 0

    status = image_check(args.image, [tool for tool, _ in data["tools"]]) if args.image else {}
    missing = sorted(tool for tool, present in status.items() if not present)

    if args.json:
        print(json.dumps({**data, "image": args.image, "image_status": status}, indent=2))
    else:
        print("Lab tool requirements")
        print("=" * 40)
        print(
            f"labs {data['labs']} · declare tools {data['labs_with_tools']} · "
            f"no tools metadata {data['labs_without_tools']} · "
            f"unique tools {data['unique_tools']}"
        )
        print(
            "metadata source: "
            + ", ".join(f"{source} {count}" for source, count in data["sources"].items())
        )
        print("labs with tools by track: " + ", ".join(
            f"{track} {count}" for track, count in data["by_track"]
        ))
        print("\ndeclared tools:")
        for tool, count in data["tools"]:
            note = " (surface)" if tool in NON_IMAGE else ""
            present = "" if tool not in status else (" ok" if status[tool] else " MISSING")
            print(f"  {tool:24} {count:3} labs{note}{present}")
        if args.image:
            print(f"\nimage {args.image}: {len(missing)} missing")
            for tool in missing:
                print(f"  MISSING {tool}: " + ", ".join(data["labs_by_tool"][tool]))
    if args.check and missing:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
