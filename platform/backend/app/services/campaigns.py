"""Load campaign manifests, the journey registry, and a lab's journey block."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
REGISTRY_FILE = DATA_DIR / "journey-registry.yaml"
CAMPAIGNS_DIR = DATA_DIR / "campaigns"
LABS_DIR = Path(__file__).resolve().parents[3] / "labs"


def _load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


@lru_cache(maxsize=1)
def registry() -> dict:
    return _load(REGISTRY_FILE)


@lru_cache(maxsize=1)
def campaigns() -> dict[str, dict]:
    out = {}
    if CAMPAIGNS_DIR.is_dir():
        for path in sorted(CAMPAIGNS_DIR.glob("*.yaml")):
            payload = _load(path)
            if payload.get("id"):
                out[str(payload["id"])] = payload
    return out


def campaign(campaign_id: str) -> dict | None:
    return campaigns().get(str(campaign_id))


def stage(campaign_id: str, stage_id: str) -> dict | None:
    found = campaign(campaign_id)
    if not found:
        return None
    return next(
        (item for item in found.get("stages") or [] if str(item.get("id")) == stage_id),
        None,
    )


@lru_cache(maxsize=512)
def lab_journey(slug: str) -> dict | None:
    for path in LABS_DIR.rglob("lab.yaml"):
        if path.parent.name != slug:
            continue
        data = _load(path)
        journey = data.get("journey")
        return journey if isinstance(journey, dict) else None
    return None


def artifact_types() -> set[str]:
    return {str(item) for item in registry().get("artifact_types") or []}


def competency_ids() -> set[str]:
    taxonomy = _load(DATA_DIR / "competency-taxonomy.yaml")
    ids: set[str] = set()
    for domain in taxonomy.get("domains") or []:
        for category in domain.get("categories") or []:
            for competency in category.get("competencies") or []:
                if competency.get("id"):
                    ids.add(str(competency["id"]))
    return ids
