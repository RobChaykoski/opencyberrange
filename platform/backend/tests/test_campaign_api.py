"""Campaign API validation and catalogue behaviour (Release 7.2)."""

from __future__ import annotations

from app.routers.campaigns import ArtifactIn, StateIn, validate_artifact, validate_state
from app.services import campaigns as catalogue


def test_campaign_manifest_is_published():
    found = catalogue.campaign("linux-exposure-to-response")
    assert found is not None
    stage_ids = [stage["id"] for stage in found["stages"]]
    assert stage_ids[0] == "discover"
    assert stage_ids[-2:] == ["respond", "defend"]


def test_campaign_labs_are_declared_in_the_registry():
    known = catalogue.artifact_types()
    assert "asset_record" in known
    assert "security_finding" in known


def test_lab_journey_reads_the_first_stage_lab():
    journey = catalogue.lab_journey("linux-1-1-ssh-service-detection")
    assert journey is not None
    assert "consumes" in journey or "unlocks" in journey


def test_every_campaign_lab_is_connected():
    found = catalogue.campaign("linux-exposure-to-response")
    slugs = [
        slug for stage in found["stages"] for slug in stage.get("labs") or []
    ]
    assert len(slugs) == 19
    for slug in slugs:
        assert catalogue.lab_journey(slug) is not None, slug


def test_lab_rows_explain_each_lock():
    found = catalogue.campaign("linux-exposure-to-response")
    rows = catalogue.lab_rows(found, {"asset_record"}, {"NET-031"})
    assert len(rows) == 19

    first = next(item for item in rows if item["slug"] == "linux-1-1-ssh-service-detection")
    assert first["allowed"] is True
    assert first["missing"] == []

    later = next(item for item in rows if item["slug"] == "linux-4-3-three-hop-pivot")
    assert later["allowed"] is False
    assert any("attack_path" in reason for reason in later["missing"])


def test_defensive_follow_up_consumes_the_attack_evidence():
    journey = catalogue.lab_journey("network-12-2-firewall-policy-hardening")
    assert journey is not None
    consumed = {
        item.get("artifact_type") for item in journey.get("consumes") or []
    }
    assert {"detection_coverage", "attack_path"} <= consumed
    produced = {
        item.get("artifact_type") for item in journey.get("produces") or []
    }
    assert "remediation_plan" in produced


def test_unknown_artifact_type_is_rejected():
    errors = validate_artifact(ArtifactIn(artifact_type="not_a_real_artifact"))
    assert any("unknown artifact type" in error for error in errors)


def test_known_artifact_type_and_competency_are_accepted():
    errors = validate_artifact(
        ArtifactIn(artifact_type="asset_record", competency="NET-031")
    )
    assert errors == []


def test_unknown_competency_is_rejected():
    errors = validate_artifact(
        ArtifactIn(artifact_type="asset_record", competency="ZZZ-999")
    )
    assert any("unknown competency" in error for error in errors)


def test_oversized_payload_is_rejected():
    errors = validate_artifact(
        ArtifactIn(artifact_type="asset_record", payload={"blob": "x" * 9000})
    )
    assert any("larger than 8000 bytes" in error for error in errors)


def test_state_field_must_belong_to_entity():
    assert validate_state(StateIn(entity="asset", field="hostname")) == []
    errors = validate_state(StateIn(entity="asset", field="shoe_size"))
    assert any("shoe_size" in error for error in errors)


def test_unknown_state_entity_is_rejected():
    errors = validate_state(StateIn(entity="weather", field="temperature"))
    assert any("unknown state entity" in error for error in errors)
