"""Connected-journey contract validation (Release 7.1)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SCRIPT = REPO / "scripts" / "validate-journeys.py"


def _module():
    spec = importlib.util.spec_from_file_location("validate_journeys", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


CAMPAIGNS = {
    "demo": {
        "id": "demo",
        "stages": [
            {"id": "discover", "labs": ["lab-a", "lab-b"]},
            {"id": "assess", "labs": ["lab-c"]},
        ],
    }
}
REGISTRY = {
    "artifact_types": ["asset_record", "configuration_assessment", "account_inventory"],
    "state_entities": {
        "asset": ["discovery_status", "ssh_assessment_status", "hostname"],
        "service": ["port", "product", "authentication_methods"],
        "identity": ["access_status", "group_membership"],
        "evidence": ["host_key_fingerprint"],
    },
}
TAXONOMY = {"NET-031", "NET-033", "LIN-005"}


def _journey(**overrides):
    value = {
        "campaign": "demo",
        "stage": "discover",
        "sequence": 1,
        "produces": [
            {"artifact_type": "asset_record", "competency": "NET-031"},
        ],
        "consumes": [],
        "state_changes": [
            {"entity": "asset", "field": "discovery_status", "value": "verified"}
        ],
        "unlocks": {
            "all_of": [{"artifact_type": "asset_record", "status": "accepted"}]
        },
        "carry_forward": ["asset.hostname", "service.port"],
        "reset_policy": {"infrastructure": "recreate", "campaign_state": "retain"},
    }
    value.update(overrides)
    return value


def _validate(slug, journey):
    module = _module()
    return module.validate_journey(slug, journey, CAMPAIGNS, REGISTRY, TAXONOMY)


def test_valid_journey_has_no_errors():
    assert _validate("lab-a", _journey()) == []


def test_unknown_artifact_is_rejected():
    errors = _validate(
        "lab-a",
        _journey(produces=[{"artifact_type": "unicorn", "competency": "NET-031"}]),
    )
    assert any("artifact_type" in error for error in errors)


def test_unknown_competency_is_rejected():
    errors = _validate(
        "lab-a",
        _journey(produces=[{"artifact_type": "asset_record", "competency": "NOPE-1"}]),
    )
    assert any("competency" in error for error in errors)


def test_unknown_state_field_is_rejected():
    errors = _validate(
        "lab-a",
        _journey(
            state_changes=[
                {"entity": "asset", "field": "made_up", "value": "x"}
            ]
        ),
    )
    assert any("state field" in error for error in errors)


def test_campaign_stage_must_list_the_lab():
    errors = _validate("lab-c", _journey())
    assert any("not listed" in error for error in errors)


def test_unknown_campaign_is_rejected():
    errors = _validate("lab-a", _journey(campaign="missing"))
    assert any("unknown campaign" in error for error in errors)


def test_produce_consume_cycle_is_detected():
    module = _module()
    journeys = {
        "lab-a": {
            "produces": [{"artifact_type": "asset_record"}],
            "consumes": [{"artifact_type": "configuration_assessment", "required": True}],
        },
        "lab-b": {
            "produces": [{"artifact_type": "configuration_assessment"}],
            "consumes": [{"artifact_type": "asset_record", "required": True}],
        },
    }
    cycles = module.detect_cycles(journeys)
    assert cycles


def test_optional_consumes_do_not_make_a_cycle():
    module = _module()
    journeys = {
        "lab-a": {
            "produces": [{"artifact_type": "asset_record"}],
            "consumes": [{"artifact_type": "configuration_assessment", "required": False}],
        },
        "lab-b": {
            "produces": [{"artifact_type": "configuration_assessment"}],
            "consumes": [{"artifact_type": "asset_record", "required": True}],
        },
    }
    assert module.detect_cycles(journeys) == []
