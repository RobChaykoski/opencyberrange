#!/usr/bin/env python3
"""Regenerate the bundled MITRE ATT&CK Enterprise catalog.

The submission notebook validates technique IDs offline. This script pulls the
official attack-stix-data release and writes a compact, deterministic YAML file:

    python scripts/update-attack-catalog.py
    python scripts/update-attack-catalog.py --source /path/enterprise-attack.json

The generated file is committed and included in the supply-chain lock.
"""

from __future__ import annotations

import argparse
import json
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "platform" / "backend" / "app" / "data" / "attack-techniques.yaml"
SOURCE_URL = (
    "https://raw.githubusercontent.com/mitre-attack/attack-stix-data/"
    "master/enterprise-attack/enterprise-attack.json"
)


def load_source(source: str) -> dict:
    if source.startswith("http://") or source.startswith("https://"):
        with urllib.request.urlopen(source, timeout=180) as response:
            return json.loads(response.read().decode("utf-8"))
    return json.loads(Path(source).read_text(encoding="utf-8"))


def build(data: dict) -> dict:
    objects = data.get("objects", [])

    tactics = {}
    for obj in objects:
        if obj.get("type") != "x-mitre-tactic":
            continue
        shortname = obj.get("x_mitre_shortname")
        if shortname:
            tactics[shortname] = obj.get("name")

    techniques = {}
    for obj in objects:
        if obj.get("type") != "attack-pattern" or obj.get("revoked"):
            continue
        attack_id = None
        url = None
        for ref in obj.get("external_references") or []:
            external_id = str(ref.get("external_id") or "")
            if ref.get("source_name") == "mitre-attack" and external_id.startswith("T"):
                attack_id = external_id
                url = ref.get("url")
                break
        if not attack_id:
            continue
        techniques[attack_id] = {
            "name": obj.get("name") or "",
            "tactics": [
                phase.get("phase_name")
                for phase in obj.get("kill_chain_phases") or []
                if phase.get("phase_name")
            ],
            "deprecated": bool(obj.get("x_mitre_deprecated")),
            "url": url
            or f"https://attack.mitre.org/techniques/{attack_id.replace('.', '/')}/",
        }

    return {
        "framework": "MITRE ATT&CK Enterprise",
        "source": "https://github.com/mitre-attack/attack-stix-data",
        "tactics": dict(sorted(tactics.items())),
        "techniques": dict(sorted(techniques.items())),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=SOURCE_URL)
    args = parser.parse_args()

    payload = build(load_source(args.source))
    OUTPUT.write_text(
        yaml.safe_dump(payload, sort_keys=False, allow_unicode=True, width=1000),
        encoding="utf-8",
    )
    print(
        f"wrote {OUTPUT} ({len(payload['tactics'])} tactics, "
        f"{len(payload['techniques'])} techniques)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
