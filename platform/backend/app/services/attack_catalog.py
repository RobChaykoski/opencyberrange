"""Bundled MITRE ATT&CK Enterprise catalog for submission validation.

The platform already opens the ATT&CK Navigator for research, but the notebook
must not accept a made-up technique ID. The catalog is generated from the
official attack-stix-data release and committed so validation works offline.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CATALOG_FILE = DATA_DIR / "attack-techniques.yaml"


@lru_cache(maxsize=1)
def _catalog() -> dict:
    if not CATALOG_FILE.is_file():
        return {"tactics": {}, "techniques": {}}
    payload = yaml.safe_load(CATALOG_FILE.read_text(encoding="utf-8")) or {}
    return {
        "tactics": dict(payload.get("tactics") or {}),
        "techniques": dict(payload.get("techniques") or {}),
    }


def tactic_names() -> dict[str, str]:
    return dict(_catalog()["tactics"])


def techniques() -> dict[str, dict]:
    return dict(_catalog()["techniques"])


def catalog_payload() -> dict:
    """The shape the notebook uses for datalists and inline validation."""
    tactics = tactic_names()
    rows = []
    for technique_id, item in techniques().items():
        rows.append(
            {
                "id": technique_id,
                "name": str(item.get("name") or ""),
                "tactics": list(item.get("tactics") or []),
                "deprecated": bool(item.get("deprecated")),
            }
        )
    return {
        "framework": "MITRE ATT&CK Enterprise",
        "tactics": [
            {"id": key, "name": value} for key, value in sorted(tactics.items())
        ],
        "techniques": rows,
    }


def _normalise_technique(value: str) -> str:
    return str(value or "").strip().upper()


def _normalise_tactic(value: str) -> str:
    return str(value or "").strip()


def validate_attack_rows(rows: list[dict] | None) -> list[str]:
    """Return human-readable problems for the ATT&CK mapping rows."""
    errors: list[str] = []
    known_techniques = {key.upper() for key in techniques()}
    known_tactics = tactic_names()
    tactic_labels = {name.casefold(): key for key, name in known_tactics.items()}
    for index, row in enumerate(rows or [], start=1):
        if not isinstance(row, dict):
            continue
        technique = _normalise_technique(row.get("technique") or "")
        if technique and technique not in known_techniques:
            errors.append(
                f"ATT&CK row {index}: '{row.get('technique')}' is not a known "
                "MITRE ATT&CK Enterprise technique ID."
            )
        tactic = _normalise_tactic(row.get("tactic") or "")
        if tactic and tactic.casefold() not in tactic_labels and tactic not in known_tactics:
            errors.append(
                f"ATT&CK row {index}: '{row.get('tactic')}' is not a known "
                "ATT&CK tactic."
            )
    return errors
