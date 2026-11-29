#!/usr/bin/env python3
"""Validate connected-journey metadata in lab.yaml (Release 7.1).

    python scripts/validate-journeys.py --check
    python scripts/validate-journeys.py --summary

A lab without a ``journey`` block is a standalone lab and always passes. A lab
with one must name a campaign and stage from the registry, appear in that stage's
manifest, use known artifact types, competencies, state fields, and carry-forward
paths, and not create a cycle in the produce/consume graph.

Errors fail CI. The same functions are imported by the unit tests.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
LABS = ROOT / "platform" / "labs"
DATA = ROOT / "platform" / "backend" / "app" / "data"
REGISTRY = DATA / "journey-registry.yaml"
CAMPAIGNS = DATA / "campaigns"
TAXONOMY = DATA / "competency-taxonomy.yaml"


def load_yaml(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def load_registry() -> dict:
    return load_yaml(REGISTRY)


def load_campaigns() -> dict[str, dict]:
    campaigns = {}
    if CAMPAIGNS.is_dir():
        for path in sorted(CAMPAIGNS.glob("*.yaml")):
            payload = load_yaml(path)
            if payload.get("id"):
                campaigns[str(payload["id"])] = payload
    return campaigns


def load_taxonomy_ids() -> set[str]:
    payload = load_yaml(TAXONOMY)
    ids: set[str] = set()
    for domain in payload.get("domains") or []:
        for category in domain.get("categories") or []:
            for competency in category.get("competencies") or []:
                if competency.get("id"):
                    ids.add(str(competency["id"]))
    return ids


def validate_journey(
    slug: str,
    journey: dict,
    campaigns: dict[str, dict],
    registry: dict,
    taxonomy_ids: set[str],
) -> list[str]:
    errors: list[str] = []
    artifact_types = set(registry.get("artifact_types") or [])
    entities = registry.get("state_entities") or {}
    campaign_id = str(journey.get("campaign") or "")
    campaign = campaigns.get(campaign_id)
    if campaign is None:
        return [f"{slug}: unknown campaign {campaign_id!r}"]

    stage_id = str(journey.get("stage") or "")
    stage = next(
        (item for item in campaign.get("stages") or [] if str(item.get("id")) == stage_id),
        None,
    )
    if stage is None:
        return [f"{slug}: campaign {campaign_id!r} has no stage {stage_id!r}"]
    if slug not in [str(item) for item in stage.get("labs") or []]:
        errors.append(f"{slug}: not listed in stage {campaign_id}/{stage_id}")

    for kind in ("consumes", "produces"):
        for item in journey.get(kind) or []:
            if not isinstance(item, dict):
                continue
            artifact = str(item.get("artifact_type") or "")
            if artifact not in artifact_types:
                errors.append(f"{slug}: unknown {kind} artifact_type {artifact!r}")
            competency = item.get("competency")
            if competency and str(competency) not in taxonomy_ids:
                errors.append(f"{slug}: unknown competency {competency!r}")

    for change in journey.get("state_changes") or []:
        if not isinstance(change, dict):
            continue
        entity = str(change.get("entity") or "")
        field = str(change.get("field") or "")
        if entity not in entities:
            errors.append(f"{slug}: unknown state entity {entity!r}")
        elif field not in [str(item) for item in entities.get(entity) or []]:
            errors.append(f"{slug}: unknown state field {entity}.{field}")

    for path in journey.get("carry_forward") or []:
        entity, _, field = str(path).partition(".")
        if entity not in entities or field not in [
            str(item) for item in entities.get(entity) or []
        ]:
            errors.append(f"{slug}: unknown carry_forward path {path!r}")

    unlocks = journey.get("unlocks") or {}
    for branch in ("all_of", "any_of"):
        for condition in unlocks.get(branch) or []:
            if not isinstance(condition, dict):
                continue
            artifact = condition.get("artifact_type")
            if artifact and str(artifact) not in artifact_types:
                errors.append(f"{slug}: unlock references unknown artifact {artifact!r}")
            competency = condition.get("competency")
            if competency and str(competency) not in taxonomy_ids:
                errors.append(f"{slug}: unlock references unknown competency {competency!r}")
    return errors


def detect_cycles(journeys: dict[str, dict]) -> list[str]:
    """Return one message per produce/consume cycle."""
    produced: dict[str, set[str]] = {}
    consumed: dict[str, set[str]] = {}
    for slug, journey in journeys.items():
        produced[slug] = {
            str(item.get("artifact_type"))
            for item in journey.get("produces") or []
            if isinstance(item, dict)
        }
        consumed[slug] = {
            str(item.get("artifact_type"))
            for item in journey.get("consumes") or []
            if isinstance(item, dict) and item.get("required", True)
        }

    consumers: dict[str, set[str]] = {slug: set() for slug in journeys}
    for source, artifacts in produced.items():
        for target, needs in consumed.items():
            if source != target and artifacts & needs:
                consumers[source].add(target)

    visiting: set[str] = set()
    visited: set[str] = set()
    cycles: list[str] = []

    def walk(node: str, path: list[str]) -> None:
        if node in visiting:
            cycle = path[path.index(node) :] + [node]
            cycles.append(" -> ".join(cycle))
            return
        if node in visited:
            return
        visiting.add(node)
        for peer in consumers.get(node, set()):
            walk(peer, path + [node])
        visiting.discard(node)
        visited.add(node)

    for slug in journeys:
        walk(slug, [])
    return cycles


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--summary", action="store_true")
    args = parser.parse_args()

    campaigns = load_campaigns()
    registry = load_registry()
    taxonomy_ids = load_taxonomy_ids()
    if not campaigns:
        print("error: no campaign manifests found", file=sys.stderr)
        return 1

    journeys: dict[str, dict] = {}
    sequences: dict[tuple[str, str, int], str] = {}
    errors: list[str] = []
    for path in sorted(LABS.rglob("lab.yaml")):
        data = load_yaml(path)
        journey = data.get("journey")
        if not isinstance(journey, dict):
            continue
        slug = path.parent.name
        journeys[slug] = journey
        errors.extend(
            validate_journey(slug, journey, campaigns, registry, taxonomy_ids)
        )
        key = (
            str(journey.get("campaign")),
            str(journey.get("stage")),
            int(journey.get("sequence") or 0),
        )
        if key in sequences:
            errors.append(
                f"{slug}: sequence {key[2]} is already used by {sequences[key]} "
                f"in {key[0]}/{key[1]}"
            )
        else:
            sequences[key] = slug

    for cycle in detect_cycles(journeys):
        errors.append(f"cycle in produce/consume graph: {cycle}")

    for error in errors:
        print(f"FAIL: {error}", file=sys.stderr)

    if args.summary or args.check:
        print(
            f"journeys: {len(journeys)} connected lab(s), "
            f"{len(campaigns)} campaign(s), {len(errors)} error(s)"
        )
    if errors:
        return 1
    if args.check:
        print("OK: journey contract valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
