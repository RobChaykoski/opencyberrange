"""External learning opportunities, credential mapping, and GPS integration."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
import yaml
from pathlib import Path

from app.services import career_explorer, navigation
from app.services.cyber_gps import external_fit_boost
from app.services.learning_opportunities import (
    catalogue,
    credential_payload,
    load_catalogue,
    mapping_for_credential,
)

DATA = Path(__file__).resolve().parent.parent / "app" / "data"


def _taxonomy_ids() -> set[str]:
    data = yaml.safe_load((DATA / "competency-taxonomy.yaml").read_text(encoding="utf-8"))
    return {
        competency["id"]
        for domain in data.get("domains", [])
        for category in domain.get("categories", [])
        for competency in category.get("competencies", [])
    }


def test_catalogue_maps_to_real_families_tracks_and_competencies():
    data = load_catalogue()
    taxonomy = _taxonomy_ids()
    family_keys = {family["key"] for family in career_explorer.CAREER_FAMILIES}
    known_tracks = {
        "beginning-cybersecurity",
        "network",
        "linux",
        "windows",
        "web",
        "software-security",
        "osint",
        "forensics",
        "malware",
        "ot",
        "ai",
        "identity",
        "cloud",
        "grc",
        "space",
    }
    for subject in catalogue()["subjects"]:
        assert set(subject["career_family_keys"]) <= family_keys, subject["key"]
        assert set(subject["track_slugs"]) <= known_tracks, subject["key"]
        assert set(subject["competency_ids"]) <= taxonomy, subject["key"]
    opportunity_ids = {item["id"] for item in data["opportunities"]}
    for idea in data.get("starter_lab_ideas") or []:
        assert idea["subject"] in data["subjects"]
        assert set(idea.get("reference_opportunity_ids") or []) <= opportunity_ids
        assert set(idea.get("competency_ids") or []) <= taxonomy


def test_mapping_for_credential_uses_opportunity_or_explicit_subject():
    mapping = mapping_for_credential(opportunity_id="centri-mental-health")
    assert mapping["subject"] == "wellbeing"
    assert {"defensive", "leadership"} <= set(mapping["career_family_keys"])
    assert "PROF-004" in mapping["competency_ids"]

    custom = mapping_for_credential(subject="web-security")
    assert {"appsec", "offensive"} <= set(custom["career_family_keys"])
    assert "WEB-014" in custom["competency_ids"]

    assert credential_payload(
        SimpleNamespace(
            id=1,
            title="Mental Health in Cybersecurity",
            issuer="Centri",
            credential_type="course",
            subject="wellbeing",
            opportunity_id="centri-mental-health",
            credential_id=None,
            credential_url=None,
            earned_at=None,
            expires_at=None,
            created_at=None,
            updated_at=None,
        )
    )["verification"] == "self_reported"


def test_unknown_credentials_are_rejected():
    with pytest.raises(ValueError):
        mapping_for_credential(opportunity_id="does-not-exist")
    with pytest.raises(ValueError):
        mapping_for_credential(subject="not-a-subject")


def test_catalogue_contains_requested_external_resources():
    ids = {item["id"] for item in catalogue()["opportunities"]}
    for expected in (
        "centri-mental-health",
        "centri-free-courses",
        "portswigger-web-security-academy",
        "dark-reading-resources",
        "cyberstart-canada",
        "great-learning-free-cybersecurity",
    ):
        assert expected in ids


def _dna(**scores):
    keys = ("explorer", "builder", "tester", "defender", "investigator", "leader")
    return {
        "dimensions": [
            {"key": key, "label": key.title(), "class_name": key.title(),
             "tier": "Practitioner", "score": scores.get(key, 0)}
            for key in keys
        ],
        "affinities": [],
        "track_evidence": [],
        "track_recent": [],
        "category_evidence": [],
        "category_recent": [],
    }


def test_career_atlas_exposes_opportunities_and_mapped_credential_points():
    credential = credential_payload(
        SimpleNamespace(
            id=2,
            title="Introduction to OSINT",
            issuer="Centri",
            credential_type="course",
            subject="osint",
            opportunity_id="centri-intro-osint",
            credential_id=None,
            credential_url=None,
            earned_at=None,
            expires_at=None,
            created_at=None,
            updated_at=None,
        )
    )
    atlas = career_explorer.build_career_atlas(_dna(), external_credentials=[credential])
    intel = next(row for row in atlas["families"] if row["key"] == "intel")
    assert intel["practice_score"] == 0
    assert intel["external_credential_points"] == career_explorer.EXTERNAL_CREDENTIAL_POINTS
    assert intel["external_credential_count"] == 1
    assert intel["learning_opportunities"]
    assert any(op["id"] == "centri-intro-osint" for op in intel["learning_opportunities"])
    defensive = next(row for row in atlas["families"] if row["key"] == "defensive")
    assert any(op["id"] == "centri-mental-health" for op in defensive["learning_opportunities"])


def test_career_atlas_caps_external_credential_points():
    credentials = []
    for index in range(5):
        credentials.append({
            "id": index,
            "title": f"Course {index}",
            "issuer": "Example",
            "career_family_keys": ["intel"],
            "competency_ids": ["OSINT-001"],
        })
    atlas = career_explorer.build_career_atlas(_dna(), external_credentials=credentials)
    intel = next(row for row in atlas["families"] if row["key"] == "intel")
    assert intel["external_credential_points"] == career_explorer.EXTERNAL_CREDENTIAL_MAX


def test_navigation_external_credit_is_bounded_and_never_fakes_evidence():
    states = {
        "OSINT-001": {
            "id": "OSINT-001",
            "name": "Intelligence Lifecycle",
            "domain": "OSINT",
            "domain_label": "OSINT",
            "score": None,
            "level": None,
            "evidence": 0,
            "recent": 0,
            "held": False,
            "territory": "unknown",
        },
        "OSINT-002": {
            "id": "OSINT-002",
            "name": "Search Operator Usage",
            "domain": "OSINT",
            "domain_label": "OSINT",
            "score": 70,
            "level": "Practitioner",
            "evidence": 3,
            "recent": 1,
            "held": True,
            "territory": "known",
        },
    }
    credentials = [{
        "id": 1,
        "title": "Introduction to OSINT",
        "issuer": "Centri",
        "competency_ids": ["OSINT-001", "OSINT-002"],
    }]
    adjusted = navigation.apply_external_credentials(states, credentials)
    assert adjusted["OSINT-001"]["score"] == navigation.EXTERNAL_CREDIT
    assert adjusted["OSINT-001"]["evidence"] == 0
    assert adjusted["OSINT-001"]["held"] is False
    assert adjusted["OSINT-001"]["territory"] == "adjacent"
    assert adjusted["OSINT-001"]["external_credential_applied"] is True
    assert adjusted["OSINT-002"]["score"] == 70
    assert adjusted["OSINT-002"]["external_credential_applied"] is False
    assert states["OSINT-001"]["score"] is None


def test_cyber_gps_external_boost_is_bounded():
    assert external_fit_boost(0) == 0.0
    assert external_fit_boost(1) == 5.0
    assert external_fit_boost(2) == 10.0
    assert external_fit_boost(9) == 10.0


@pytest.mark.db
def test_external_credentials_endpoints_crud_and_ownership(client, auth_headers):
    created = client.post(
        "/api/profile/external-credentials",
        headers=auth_headers,
        json={
            "title": "Mental Health in Cybersecurity",
            "issuer": "Centri",
            "credential_type": "course",
            "opportunity_id": "centri-mental-health",
            "earned_at": "2026-12-20",
        },
    )
    assert created.status_code == 201, created.text
    body = created.json()
    assert body["verification"] == "self_reported"
    assert "defensive" in body["career_family_keys"]
    credential_id = body["id"]

    listed = client.get("/api/profile/external-credentials", headers=auth_headers)
    assert listed.status_code == 200
    assert any(row["id"] == credential_id for row in listed.json()["credentials"])

    updated = client.put(
        f"/api/profile/external-credentials/{credential_id}",
        headers=auth_headers,
        json={
            "title": "Mental Health in Cybersecurity",
            "issuer": "Centri",
            "credential_type": "course",
            "opportunity_id": "centri-mental-health",
            "subject": "wellbeing",
        },
    )
    assert updated.status_code == 200, updated.text

    bad_url = client.post(
        "/api/profile/external-credentials",
        headers=auth_headers,
        json={
            "title": "Bad",
            "issuer": "Example",
            "subject": "wellbeing",
            "credential_url": "javascript:alert(1)",
        },
    )
    assert bad_url.status_code == 422

    unknown = client.post(
        "/api/profile/external-credentials",
        headers=auth_headers,
        json={"title": "Bad", "issuer": "Example", "subject": "nope"},
    )
    assert unknown.status_code == 422

    deleted = client.delete(
        f"/api/profile/external-credentials/{credential_id}",
        headers=auth_headers,
    )
    assert deleted.status_code == 204
    missing = client.delete(
        f"/api/profile/external-credentials/{credential_id}",
        headers=auth_headers,
    )
    assert missing.status_code == 404
