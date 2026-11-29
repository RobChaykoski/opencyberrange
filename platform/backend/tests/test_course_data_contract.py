"""Release 6.5 provenance helpers and the per-course consent rules."""

from __future__ import annotations

import json
from types import SimpleNamespace

from app.consent.models import ConsentEvent
from app.models.evidence import (
    IMMUTABLE_EVIDENCE_FIELDS,
    CourseDataContract,
    EvidenceRecord,
    LearnerConsent,
)
from app.routers.course_data import ContractIn, ConsentIn, validate_consent, validate_contract
from app.services.course_data_contract import (
    ESSENTIAL_PURPOSES,
    MODES,
    OPTIONAL_PURPOSES,
    parse_json,
    purpose_allowed,
)


def _consent(purposes: dict, withdrawn_at=None):
    return SimpleNamespace(
        purposes_json=json.dumps(purposes),
        withdrawn_at=withdrawn_at,
    )


def test_models_are_registered_with_the_expected_tables():
    assert EvidenceRecord.__tablename__ == "evidence_records"
    assert CourseDataContract.__tablename__ == "course_data_contracts"
    assert LearnerConsent.__tablename__ == "learner_consents"
    assert ConsentEvent.__tablename__ == "consent_events"


def test_evidence_provenance_columns_are_present_and_immutable():
    columns = {
        "course_id",
        "purpose",
        "sensitivity",
        "retention_policy",
        "destination_json",
        "data_mode",
    }
    for name in columns:
        assert hasattr(EvidenceRecord, name), name
        assert name in IMMUTABLE_EVIDENCE_FIELDS, name


def test_essential_purposes_do_not_need_consent():
    assert ESSENTIAL_PURPOSES <= {"grading", "platform_security", "legal_obligation"}
    for purpose in ESSENTIAL_PURPOSES:
        assert purpose_allowed(None, purpose) is True


def test_optional_purposes_require_an_explicit_grant():
    assert "portfolio_publication" in OPTIONAL_PURPOSES
    granted = _consent({"portfolio_publication": "granted"})
    declined = _consent({"portfolio_publication": "declined"})
    assert purpose_allowed(granted, "portfolio_publication") is True
    assert purpose_allowed(declined, "portfolio_publication") is False
    assert purpose_allowed(None, "portfolio_publication") is False


def test_withdrawn_consent_blocks_optional_but_not_essential():
    consent = _consent({"organizational_memory": "granted"}, withdrawn_at="2026-11-29")
    assert purpose_allowed(consent, "organizational_memory") is False
    assert purpose_allowed(consent, "grading") is True


def test_modes_are_exactly_a_b_c():
    assert MODES == ("A", "B", "C")


def test_parse_json_tolerates_text_objects_and_garbage():
    assert parse_json('{"a": 1}', {}) == {"a": 1}
    assert parse_json({"a": 1}, {}) == {"a": 1}
    assert parse_json(None, {}) == {}
    assert parse_json("not json", {}) == {}


def test_contract_validation_rejects_unknown_modes_and_bad_default():
    errors = validate_contract(
        ContractIn(
            version="1.0.0",
            supported_modes=["A", "Z"],
            default_mode="B",
            required_processing=["grading"],
        )
    )
    assert any("unknown mode" in error for error in errors)
    assert any("default_mode" in error for error in errors)


def test_contract_validation_accepts_a_supported_default():
    errors = validate_contract(
        ContractIn(
            version="1.0.0",
            supported_modes=["A", "B"],
            default_mode="B",
            required_processing=["grading"],
            unsupported_consequences={"C": "Ungraded attendance only."},
        )
    )
    assert errors == []


def test_consent_validation_rejects_an_unsupported_mode():
    contract = SimpleNamespace(supported_modes_json='["A", "B"]')
    errors = validate_consent(
        ConsentIn(contract_version="1.0.0", mode="C", purposes={}), contract
    )
    assert any("not supported" in error for error in errors)


def test_consent_validation_accepts_a_supported_mode():
    contract = SimpleNamespace(supported_modes_json='["A", "B"]')
    assert (
        validate_consent(
            ConsentIn(
                contract_version="1.0.0",
                mode="B",
                purposes={"portfolio_publication": "granted"},
            ),
            contract,
        )
        == []
    )
