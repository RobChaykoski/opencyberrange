"""Campaign state models and unlock evaluation (Release 7.2)."""

from __future__ import annotations

from app.models.campaign import (
    CampaignArtifact,
    CampaignEvent,
    CampaignInstance,
    CampaignQuestion,
    CampaignState,
)
from app.services.campaign_state import evaluate_unlocks


def test_campaign_tables_are_registered():
    assert CampaignInstance.__tablename__ == "campaign_instances"
    assert CampaignArtifact.__tablename__ == "campaign_artifacts"
    assert CampaignState.__tablename__ == "campaign_state"
    assert CampaignEvent.__tablename__ == "campaign_events"
    assert CampaignQuestion.__tablename__ == "campaign_questions"


def _journey():
    return {
        "consumes": [
            {"artifact_type": "asset_record", "competency": "NET-031", "required": True},
            {"artifact_type": "timeline", "required": False},
        ],
        "unlocks": {
            "all_of": [
                {"artifact_type": "asset_record", "status": "accepted"},
                {"competency": "NET-031", "minimum_level": "demonstrated"},
            ]
        },
    }


def test_all_conditions_met():
    allowed, reasons = evaluate_unlocks(
        _journey(), {"asset_record"}, {"NET-031"}
    )
    assert allowed is True
    assert reasons == []


def test_missing_artifact_and_competency_are_explained():
    allowed, reasons = evaluate_unlocks(_journey(), set(), set())
    assert allowed is False
    assert any("asset_record" in reason for reason in reasons)
    assert any("NET-031" in reason for reason in reasons)


def test_optional_consumes_are_ignored():
    allowed, reasons = evaluate_unlocks(
        _journey(), {"asset_record"}, {"NET-031"}
    )
    assert allowed is True
    assert all("timeline" not in reason for reason in reasons)


def test_any_of_needs_one_alternative():
    journey = {
        "consumes": [],
        "unlocks": {
            "any_of": [
                {"artifact_type": "asset_record"},
                {"artifact_type": "configuration_assessment"},
            ]
        },
    }
    allowed, reasons = evaluate_unlocks(journey, {"configuration_assessment"}, set())
    assert allowed is True
    assert reasons == []

    allowed, reasons = evaluate_unlocks(journey, set(), set())
    assert allowed is False
    assert any("alternatives" in reason for reason in reasons)
