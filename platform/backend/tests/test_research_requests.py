"""Research request validation and field rules (Release 6.5)."""

from __future__ import annotations

from types import SimpleNamespace

from app.models.research import ResearchApproval, ResearchRequest
from app.services.research_requests import (
    ACCESS_MODELS,
    approved_fields,
    parse_list,
    validate_request,
)


def _request(**overrides):
    values = {
        "data_fields_json": '["competency_id", "assessment_level"]',
        "excluded_fields_json": '["learner_id"]',
        "courses_json": '["PILOT-EVID-01"]',
        "access_model": "clean_room",
        "retention_months": 24,
        "ethics_reference": "REB-2027-014",
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_models_are_registered():
    assert ResearchRequest.__tablename__ == "research_requests"
    assert ResearchApproval.__tablename__ == "research_approvals"


def test_approved_fields_removes_exclusions():
    request = _request(
        data_fields_json='["a", "b", "c"]',
        excluded_fields_json='["b"]',
    )
    assert approved_fields(request) == ["a", "c"]


def test_clean_room_is_the_supported_default():
    assert "clean_room" in ACCESS_MODELS
    assert "deidentified_extract" in ACCESS_MODELS


def test_valid_request_has_no_errors():
    assert validate_request(_request()) == []


def test_overlapping_fields_are_rejected():
    errors = validate_request(
        _request(
            data_fields_json='["a", "b"]',
            excluded_fields_json='["b"]',
        )
    )
    assert any("both included and excluded" in error for error in errors)


def test_request_needs_courses_ethics_and_a_positive_retention():
    errors = validate_request(
        _request(courses_json="[]", ethics_reference="", retention_months=0)
    )
    assert any("course" in error for error in errors)
    assert any("ethics_reference" in error for error in errors)
    assert any("retention_months" in error for error in errors)


def test_unknown_access_model_is_rejected():
    errors = validate_request(_request(access_model="export_everything"))
    assert any("access_model" in error for error in errors)


def test_parse_list_tolerates_text_and_garbage():
    assert parse_list('["a"]') == ["a"]
    assert parse_list(["a"]) == ["a"]
    assert parse_list(None) == []
    assert parse_list("not json") == []
