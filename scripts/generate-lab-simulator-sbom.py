#!/usr/bin/env python3
"""Generate the CycloneDX SBOM for the shared ready-labs simulator image.

Every one of the 82 December 2026 ready-lab exercises builds `sim` from
`platform/labs/_shared/simulator/Dockerfile` (Python 3.11 slim, standard
library only). The About page serves this SBOM with the backend, frontend, and
topology-node SBOMs.

Usage:
    python scripts/generate-lab-simulator-sbom.py
    python scripts/generate-lab-simulator-sbom.py --check
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import uuid
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
VERSIONS = ROOT / "versions.yaml"
DOCKERFILE = ROOT / "platform" / "labs" / "_shared" / "simulator" / "Dockerfile"
APP_PY = ROOT / "platform" / "labs" / "_shared" / "simulator" / "app.py"
OUT = ROOT / "platform" / "backend" / "app" / "data" / "about" / "sbom" / "ready-labs-simulator.cdx.json"


def build() -> str:
    versions = yaml.safe_load(VERSIONS.read_text(encoding="utf-8")) or {}
    platform = versions.get("platform") or {}
    version = str(platform.get("version", ""))
    release_date = str(platform.get("date", ""))
    dockerfile_text = DOCKERFILE.read_text(encoding="utf-8")
    match = re.search(r"^FROM\s+(\S+)", dockerfile_text, re.MULTILINE | re.IGNORECASE)
    base = match.group(1) if match else ""
    base_name, _, digest = base.partition("@")
    app_sha = hashlib.sha256(APP_PY.read_bytes()).hexdigest()
    dockerfile_sha = hashlib.sha256(DOCKERFILE.read_bytes()).hexdigest()
    bom = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.6",
        "serialNumber": f"urn:uuid:{uuid.uuid5(uuid.NAMESPACE_URL, f'https://opencyberrange.local/sbom/ready-labs-simulator/{version}')}",
        "version": 1,
        "metadata": {
            "timestamp": f"{release_date}T00:00:00Z" if release_date else "1970-01-01T00:00:00Z",
            "tools": [
                {
                    "vendor": "SWOCTS",
                    "name": "generate-lab-simulator-sbom.py",
                    "version": "1.0.0",
                }
            ],
            "component": {
                "type": "application",
                "bom-ref": "ready-labs-simulator",
                "name": "SWOCTS Cyber Range ready-labs simulator",
                "version": version,
                "description": "Deterministic offline HTTP simulator used by the 82 December 2026 ready-labs exercises.",
                "properties": [
                    {"name": "swec:source", "value": "platform/labs/_shared/simulator"},
                    {"name": "swec:appSha256", "value": app_sha},
                    {"name": "swec:dockerfileSha256", "value": dockerfile_sha},
                ],
            },
        },
        "components": [
            {
                "type": "container",
                "bom-ref": f"container-{base_name}",
                "name": base_name or "python:3.11-slim",
                "version": "3.11-slim",
                "description": "Base image for the ready-labs simulator; Python standard library only.",
                "properties": [
                    {"name": "swec:baseImageDigest", "value": digest or "unrecorded"},
                    {"name": "swec:licence", "value": "PSF-2.0 plus Debian package licences"},
                ],
            }
        ],
        "dependencies": [
            {
                "ref": "ready-labs-simulator",
                "dependsOn": [f"container-{base_name}"],
            }
        ],
    }
    return json.dumps(bom, indent=2, ensure_ascii=False) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = build()
    if args.check:
        try:
            current = OUT.read_text(encoding="utf-8")
        except OSError:
            current = ""
        if current != text:
            print(f"SBOM is stale: {OUT.relative_to(ROOT)}")
            print("Run: python scripts/generate-lab-simulator-sbom.py")
            return 1
        print("OK: ready-labs simulator SBOM is current")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
