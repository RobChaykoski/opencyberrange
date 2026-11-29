"""Pure integrity helpers for competency contracts and signed reviews.

These functions read the taxonomy, the generated contracts, and the lab tree.
They deliberately do not import the database or the application settings, so an
offline release check can use the same hashing rules as the review service.
"""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

import yaml

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
TAXONOMY_FILE = DATA_DIR / "competency-taxonomy.yaml"
LABS_DIR = Path(__file__).resolve().parents[3] / "labs"
RELEVANT_SUFFIXES = {".yaml", ".yml", ".md"}


def sha(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def canonical(payload: dict) -> bytes:
    return json.dumps(
        payload, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")


@lru_cache(maxsize=1)
def taxonomy_entries() -> dict[str, dict]:
    with TAXONOMY_FILE.open(encoding="utf-8") as handle:
        taxonomy = yaml.safe_load(handle) or {}
    entries: dict[str, dict] = {}
    for domain in taxonomy.get("domains", []):
        for category in domain.get("categories", []):
            for competency in category.get("competencies", []):
                entries[str(competency["id"])] = {
                    "id": str(competency["id"]),
                    "name": competency.get("name"),
                    "definition": competency.get("definition"),
                }
    return entries


def taxonomy_hash_for(competency_ids) -> str:
    entries = taxonomy_entries()
    payload = {str(item): entries.get(str(item)) for item in sorted(set(competency_ids))}
    return sha(canonical(payload))


def strip_journey(raw: bytes) -> bytes:
    """Remove the top-level ``journey`` block from ``lab.yaml`` bytes.

    Journey metadata is platform routing, not assessed content. Removing it here
    keeps every other line of ``lab.yaml`` inside the signed hash while letting a
    lab join a campaign without staling the review that judged it.

    The block is removed with the single blank separator line that precedes it,
    so re-serialising is not involved and a file without the block is unchanged
    byte for byte.
    """
    text = raw.decode("utf-8")
    lines = text.splitlines(keepends=True)
    start = next(
        (i for i, line in enumerate(lines) if line.rstrip("\r\n") == "journey:"),
        None,
    )
    if start is None:
        return raw

    end = len(lines)
    for i in range(start + 1, len(lines)):
        line = lines[i]
        if line and not line[0].isspace() and line.strip() and not line.startswith("#"):
            end = i
            break

    # A block appended at the end of the file was introduced by a blank separator
    # line. A block inserted between two existing keys kept the blank line that
    # already separated them, so only the trailing case removes one.
    if end == len(lines) and start > 0 and not lines[start - 1].strip():
        start -= 1

    return "".join(lines[:start] + lines[end:]).encode("utf-8")


@lru_cache(maxsize=1024)
def lab_hash(slug: str) -> str:
    lab = next(
        (
            path.parent
            for path in LABS_DIR.rglob("lab.yaml")
            if path.parent.name == slug
        ),
        None,
    )
    if lab is None:
        raise FileNotFoundError(f"lab not found: {slug}")
    digest = hashlib.sha256()
    for path in sorted(lab.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in RELEVANT_SUFFIXES:
            continue
        parts = {part.lower() for part in path.parts}
        if "img" in parts or "images" in parts:
            continue
        digest.update(str(path.relative_to(lab)).replace("\\", "/").encode("utf-8"))
        raw = path.read_bytes()
        if path.name == "lab.yaml":
            raw = strip_journey(raw)
        digest.update(raw)
    manifest = LABS_DIR.parent / "tester" / "manifests" / f"{slug}.yaml"
    if manifest.is_file():
        digest.update(b"tester-manifest")
        digest.update(manifest.read_bytes())
    return digest.hexdigest()


def contract_snapshot(contract: dict) -> dict:
    """Return the signed fields of a generated contract.

    The order and membership match the review service's snapshot so a hash can
    be compared without loading the database. The review service normalises
    reliability values to strings and truncates free text; mirror that here or
    every signed review will hash differently from the offline gate (a numeric
    ``score`` was the original mismatch).
    """
    reliability = contract.get("assessment_reliability") or {}
    allowed_reliability = {
        "level",
        "score",
        "evidence_completeness",
        "determinism",
        "independent_validation",
        "rationale",
    }
    return {
        "competency_ids": [
            {
                "id": str(item.get("id")),
                "weight": float(item.get("weight") or 0),
            }
            for item in (contract.get("competency_ids") or [])
            if isinstance(item, dict)
        ],
        "evidence": [
            {
                "type": str(item.get("type")),
                "weight": float(item.get("weight") or 0),
                "source": str(item.get("source") or "")[:300] or None,
                "validation": str(item.get("validation") or "")[:80] or None,
            }
            for item in (contract.get("evidence") or [])
            if isinstance(item, dict)
        ],
        "assessment_reliability": {
            key: str(value)[:2000]
            for key, value in reliability.items()
            if key in allowed_reliability
        },
        "assessment_criteria": [
            str(item)[:500]
            for item in (contract.get("assessment_criteria") or [])
            if str(item).strip()
        ][:20],
    }


def snapshot_hash(contract: dict) -> str:
    return sha(canonical(contract_snapshot(contract)))
