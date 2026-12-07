#!/usr/bin/env python3
"""Export the OpenGRC training-to-control map.

OpenGRC owns the control catalogue. This script reads OpenCyberRange's proposed
mapping (``platform/backend/app/data/opengrc-control-map.yaml``), joins each
control to lab metadata and the competency contracts, and writes a versioned
JSON document that contains no learner data.

Usage:
    python scripts/export-opengrc-training-map.py
    python scripts/export-opengrc-training-map.py --check
    python scripts/export-opengrc-training-map.py --output /tmp/map.json
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
LABS = ROOT / "platform" / "labs"
CONTROL_MAP = ROOT / "platform" / "backend" / "app" / "data" / "opengrc-control-map.yaml"
CONTRACTS = ROOT / "platform" / "backend" / "app" / "data" / "competency-contracts.yaml"
TRACK_ALIASES = ROOT / "platform" / "backend" / "app" / "services" / "track_aliases.py"
OUTPUT = ROOT / "platform" / "backend" / "app" / "data" / "opengrc-training-map.json"

SCHEMA = 1
LEVELS = ("beginner", "intermediate", "advanced", "expert")
COVERAGE_LEVELS = ("beginner", "intermediate", "advanced")

# Only these fields leave the platform. Adding a field here is a boundary
# decision, not a formatting choice.
LAB_FIELDS = (
    "slug",
    "title",
    "track",
    "track_slug",
    "difficulty",
    "minutes",
    "competency_ids",
    "evidence_types",
    "deep_link",
)


class MappingError(RuntimeError):
    """The mapping references content that does not exist."""


def _load_track_aliases():
    spec = importlib.util.spec_from_file_location("ocr_track_aliases", TRACK_ALIASES)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _track_slug(track: str) -> str:
    # "Software Security" has an alias; "Beginning Cybersecurity" does not, so
    # normalise spaces after the alias lookup.
    return _load_track_aliases().canonical_track_slug(track).replace(" ", "-")


def _load_labs() -> dict[str, dict]:
    index: dict[str, dict] = {}
    for path in sorted(LABS.rglob("lab.yaml")):
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        except (OSError, yaml.YAMLError) as exc:
            raise MappingError(f"cannot read {path}: {exc}") from exc
        if not isinstance(data, dict):
            raise MappingError(f"{path} did not parse as a mapping")
        index[path.parent.name] = {
            "data": data,
            "track": path.parent.parent.name,
        }
    return index


def _load_contracts() -> dict[str, list[dict]]:
    try:
        raw = yaml.safe_load(CONTRACTS.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError) as exc:
        raise MappingError(f"cannot read {CONTRACTS}: {exc}") from exc
    labs = raw.get("labs") or {}
    return {
        str(slug): [
            {"id": str(item.get("id")), "weight": item.get("weight")}
            for item in (entry or {}).get("competency_ids") or []
            if isinstance(item, dict) and item.get("id")
        ]
        for slug, entry in labs.items()
    }


def _lab_entry(slug: str, index: dict[str, dict], contracts: dict[str, list[dict]]) -> dict:
    found = index.get(slug)
    if found is None:
        raise MappingError(f"mapping references unknown lab: {slug}")
    data = found["data"]
    track = found["track"]
    evidence = [
        str(item)
        for item in (data.get("evidence_required") or [])
        # The flag is the solvability check, not governance evidence.
        if str(item).strip().lower() != "flag"
    ]
    return {
        "slug": slug,
        "title": str(data.get("title") or slug),
        "track": track,
        "track_slug": _track_slug(track),
        "difficulty": str(data.get("difficulty") or "unknown"),
        "minutes": data.get("estimated_time"),
        "competency_ids": contracts.get(slug, []),
        "evidence_types": evidence,
        "deep_link": f"/exercises/{_track_slug(track)}",
    }


def build_map() -> dict:
    raw = yaml.safe_load(CONTROL_MAP.read_text(encoding="utf-8")) or {}
    controls = raw.get("controls") or []
    if not isinstance(controls, list) or not controls:
        raise MappingError("opengrc-control-map.yaml has no controls")

    index = _load_labs()
    contracts = _load_contracts()
    rendered: list[dict] = []
    seen_ids: set[str] = set()
    used_labs: set[str] = set()

    for control in controls:
        if not isinstance(control, dict):
            raise MappingError("each control must be a mapping")
        control_id = str(control.get("id") or "").strip()
        if not control_id:
            raise MappingError("control without an id")
        if control_id in seen_ids:
            raise MappingError(f"duplicate control id: {control_id}")
        seen_ids.add(control_id)

        slugs = [str(item) for item in (control.get("labs") or [])]
        if not slugs:
            raise MappingError(f"{control_id} lists no labs")
        if len(slugs) != len(set(slugs)):
            raise MappingError(f"{control_id} lists a lab twice")

        labs = [_lab_entry(slug, index, contracts) for slug in slugs]
        used_labs.update(slugs)
        levels: dict[str, list[dict]] = {level: [] for level in LEVELS}
        for lab in labs:
            difficulty = lab["difficulty"]
            bucket = difficulty if difficulty in levels else "unknown"
            levels.setdefault(bucket, []).append(lab)

        present = {level for level in COVERAGE_LEVELS if levels.get(level)}
        if levels.get("expert"):
            present.add("advanced")
        missing = [level for level in COVERAGE_LEVELS if level not in present]

        rendered.append(
            {
                "id": control_id,
                "name": str(control.get("name") or control_id),
                "goal": str(control.get("goal") or ""),
                "levels": {level: levels.get(level, []) for level in LEVELS},
                "levels_missing": missing,
                "lab_count": len(labs),
            }
        )

    return {
        "schema": SCHEMA,
        "source": CONTROL_MAP.relative_to(ROOT).as_posix(),
        "status": str(raw.get("status") or "proposal"),
        "catalogue_owner": str(raw.get("catalogue_owner") or "OpenGRC"),
        "proposed_by": str(raw.get("proposed_by") or "OpenCyberRange"),
        "catalogue": {"labs": len(index)},
        "controls": rendered,
        "coverage": {
            "controls": len(rendered),
            "controls_with_all_levels": sum(
                1 for control in rendered if not control["levels_missing"]
            ),
            "controls_with_gaps": sum(
                1 for control in rendered if control["levels_missing"]
            ),
            "unique_labs": len(used_labs),
        },
        "boundary": {
            "contains_learner_rows": False,
            "contains_flags": False,
            "contains_submission_content": False,
        },
    }


def render(document: dict) -> str:
    return json.dumps(document, indent=2, sort_keys=False) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail when the output is stale")
    parser.add_argument("--output", help="write here instead of the default path")
    args = parser.parse_args()

    try:
        document = build_map()
    except MappingError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    rendered = render(document)
    target = Path(args.output) if args.output else OUTPUT

    if args.check:
        current = target.read_text(encoding="utf-8") if target.is_file() else ""
        if current != rendered:
            print(f"FAIL: {target.relative_to(ROOT)} is stale; run the exporter", file=sys.stderr)
            return 1
        print(
            f"OK: {target.relative_to(ROOT)} current "
            f"({document['coverage']['controls']} controls, "
            f"{document['coverage']['unique_labs']} labs)"
        )
        return 0

    target.write_text(rendered, encoding="utf-8", newline="\n")
    print(
        f"wrote {target.relative_to(ROOT)} "
        f"({document['coverage']['controls']} controls, "
        f"{document['coverage']['unique_labs']} labs, "
        f"{document['coverage']['controls_with_gaps']} with level gaps)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
