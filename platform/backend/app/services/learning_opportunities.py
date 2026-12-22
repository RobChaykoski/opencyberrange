"""Curated external learning opportunities and credential mapping.

This module reads ``app/data/learning-opportunities.yaml`` and maps curated
external resources, and the credentials learners record from them, to career
families, canonical track slugs, and competency taxonomy ids.

External resources are references only. Nothing is vendored or copied, and a
self-reported credential is a supporting signal rather than verified evidence.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CATALOGUE_FILE = DATA_DIR / "learning-opportunities.yaml"

CREDENTIAL_TYPES = (
    "course",
    "certification",
    "program",
    "practice",
    "degree",
    "training",
    "other",
)


@lru_cache(maxsize=1)
def _raw() -> dict:
    with CATALOGUE_FILE.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def load_catalogue() -> dict:
    """Return the validated raw catalogue (cached per process)."""
    data = _raw()
    if not data.get("version") or not data.get("subjects") or not data.get("opportunities"):
        raise RuntimeError("learning-opportunities.yaml is missing required sections")
    return data


def subject_map() -> dict[str, dict]:
    return dict(load_catalogue().get("subjects") or {})


def opportunity_map() -> dict[str, dict]:
    return {
        str(item["id"]): item
        for item in load_catalogue().get("opportunities") or []
        if item.get("id")
    }


def _merge_mapping(subject_keys: list[str]) -> dict:
    subjects = subject_map()
    families: list[str] = []
    tracks: list[str] = []
    competences: list[str] = []
    labels: list[str] = []
    summaries: list[str] = []
    topics: list[str] = []
    for key in subject_keys:
        spec = subjects.get(key)
        if not spec:
            continue
        labels.append(spec.get("label") or key.replace("-", " ").title())
        if spec.get("summary"):
            summaries.append(spec["summary"])
        for value in spec.get("career_family_keys") or []:
            if value not in families:
                families.append(value)
        for value in spec.get("track_slugs") or []:
            if value not in tracks:
                tracks.append(value)
        for value in spec.get("competency_ids") or []:
            if value not in competences:
                competences.append(value)
        for value in spec.get("starter_topics") or []:
            if value not in topics:
                topics.append(value)
    return {
        "subject_keys": list(dict.fromkeys(subject_keys)),
        "subject_labels": labels,
        "subject_summaries": summaries,
        "career_family_keys": families,
        "track_slugs": tracks,
        "competency_ids": competences,
        "starter_topics": topics,
    }


def _opportunity_row(item: dict) -> dict:
    mapping = _merge_mapping(list(item.get("subjects") or []))
    return {
        "id": item["id"],
        "title": item.get("title") or item["id"],
        "provider": item.get("provider"),
        "url": item.get("url"),
        "kind": item.get("kind"),
        "cost": item.get("cost"),
        "level": item.get("level"),
        "duration": item.get("duration"),
        "credential": item.get("credential"),
        "credential_type": item.get("credential_type"),
        "description": item.get("description"),
        "notes": item.get("notes"),
        "subjects": mapping["subject_keys"],
        "subject_labels": mapping["subject_labels"],
        "career_family_keys": mapping["career_family_keys"],
        "track_slugs": mapping["track_slugs"],
        "competency_ids": mapping["competency_ids"],
        "starter_topics": mapping["starter_topics"],
    }


def catalogue(*, family_key: str | None = None, subject_key: str | None = None) -> dict:
    """Return the public catalogue, optionally filtered to one mapping."""
    subjects = []
    for key, spec in subject_map().items():
        mapping = _merge_mapping([key])
        subjects.append(
            {
                "key": key,
                "label": spec.get("label") or key,
                "summary": spec.get("summary"),
                "career_family_keys": mapping["career_family_keys"],
                "track_slugs": mapping["track_slugs"],
                "competency_ids": mapping["competency_ids"],
                "starter_topics": mapping["starter_topics"],
            }
        )
    opportunities = []
    for item in load_catalogue().get("opportunities") or []:
        if not isinstance(item, dict) or not item.get("id"):
            continue
        row = _opportunity_row(item)
        if family_key and family_key not in row["career_family_keys"]:
            continue
        if subject_key and subject_key not in row["subjects"]:
            continue
        opportunities.append(row)
    starter_ideas = []
    for item in load_catalogue().get("starter_lab_ideas") or []:
        if not isinstance(item, dict) or not item.get("id"):
            continue
        if family_key:
            subject = subject_map().get(item.get("subject")) or {}
            if family_key not in (subject.get("career_family_keys") or []):
                continue
        if subject_key and item.get("subject") != subject_key:
            continue
        starter_ideas.append(dict(item))
    return {
        "version": load_catalogue().get("version"),
        "reviewed_at": load_catalogue().get("reviewed_at"),
        "status": load_catalogue().get("status"),
        "policy": load_catalogue().get("policy") or {},
        "subjects": subjects,
        "opportunities": opportunities,
        "starter_lab_ideas": starter_ideas,
    }


def family_opportunities(family_key: str) -> list[dict]:
    return catalogue(family_key=family_key)["opportunities"]


def subject_opportunities(subject_key: str) -> list[dict]:
    return catalogue(subject_key=subject_key)["opportunities"]


def mapping_for_credential(
    *,
    opportunity_id: str | None = None,
    subject: str | None = None,
) -> dict:
    """Resolve how a learner-recorded credential maps to the atlas and GPS.

    An opportunity gives its subject list. An explicit subject (for a custom
    credential, or to narrow an opportunity) wins when it is valid.
    """
    subjects = subject_map()
    if opportunity_id and opportunity_id not in opportunity_map():
        raise ValueError("Unknown learning opportunity")
    if subject and subject not in subjects:
        raise ValueError("Unknown subject")
    keys: list[str] = []
    if opportunity_id:
        item = opportunity_map()[opportunity_id]
        keys = list(item.get("subjects") or [])
    if subject:
        keys = [subject]
    if not keys:
        raise ValueError("A subject or learning opportunity is required")
    mapping = _merge_mapping(keys)
    mapping["opportunity_id"] = opportunity_id
    mapping["subject"] = subject or (keys[0] if len(keys) == 1 else keys[0])
    if opportunity_id:
        item = opportunity_map()[opportunity_id]
        mapping["opportunity"] = {
            "id": item["id"],
            "title": item.get("title"),
            "provider": item.get("provider"),
            "url": item.get("url"),
        }
    else:
        mapping["opportunity"] = None
    return mapping


def credential_payload(row) -> dict:
    """Serialize one ExternalCredential ORM row with its live mapping."""
    try:
        mapping = mapping_for_credential(
            opportunity_id=getattr(row, "opportunity_id", None),
            subject=getattr(row, "subject", None),
        )
    except ValueError:
        mapping = {
            "opportunity_id": getattr(row, "opportunity_id", None),
            "subject": getattr(row, "subject", None),
            "subject_keys": [],
            "subject_labels": [],
            "career_family_keys": [],
            "track_slugs": [],
            "competency_ids": [],
            "opportunity": None,
        }
    return {
        "id": row.id,
        "title": row.title,
        "issuer": row.issuer,
        "credential_type": row.credential_type,
        "subject": row.subject,
        "subject_label": (mapping.get("subject_labels") or [None])[0],
        "opportunity_id": row.opportunity_id,
        "opportunity": mapping.get("opportunity"),
        "credential_id": row.credential_id,
        "credential_url": row.credential_url,
        "earned_at": row.earned_at.isoformat() if row.earned_at else None,
        "expires_at": row.expires_at.isoformat() if row.expires_at else None,
        "verification": "self_reported",
        "career_family_keys": mapping.get("career_family_keys") or [],
        "track_slugs": mapping.get("track_slugs") or [],
        "competency_ids": mapping.get("competency_ids") or [],
        "created_at": row.created_at.isoformat() if getattr(row, "created_at", None) else None,
        "updated_at": row.updated_at.isoformat() if getattr(row, "updated_at", None) else None,
    }


def credentials_for_user(db, user_id: int) -> list[dict]:
    """Return the learner's serialized external credentials, newest first."""
    from app.models import ExternalCredential

    rows = (
        db.query(ExternalCredential)
        .filter(ExternalCredential.user_id == user_id)
        .order_by(
            ExternalCredential.earned_at.desc().nullslast(),
            ExternalCredential.id.desc(),
        )
        .all()
    )
    return [credential_payload(row) for row in rows]


def credentials_for_family(credentials: list[dict], family_key: str) -> list[dict]:
    return [
        row for row in credentials
        if family_key in (row.get("career_family_keys") or [])
    ]


def credentials_for_competency(credentials: list[dict], competency_id: str) -> list[dict]:
    return [
        row for row in credentials
        if competency_id in (row.get("competency_ids") or [])
    ]


def credential_matches_role(credential: dict, role: dict) -> bool:
    critical = set(role.get("critical_competencies") or [])
    mapped = set(credential.get("competency_ids") or [])
    if critical & mapped:
        return True
    if mapped:
        return False
    role_tracks = {str(item).lower() for item in role.get("tracks") or []}
    credential_tracks = {str(item).lower() for item in credential.get("track_slugs") or []}
    return bool(role_tracks & credential_tracks)


def credentials_for_role(credentials: list[dict], role: dict) -> list[dict]:
    return [row for row in credentials if credential_matches_role(row, role)]
