"""Prebuilt consent statements and strict variable rendering."""

from __future__ import annotations

import pytest

from app.services import consent_statements


def test_statements_are_valid():
    assert consent_statements.validate() == []


def test_onboarding_statement_renders_with_defaults():
    rendered = consent_statements.render(
        "onboarding-survey",
        {
            "institution_name": "Example College",
            "contact": "the help desk",
        },
    )
    assert "OpenCyberRange" in rendered["body"]
    assert "Example College" in rendered["body"]
    assert "the help desk" in rendered["body"]
    assert "{" not in rendered["body"]
    assert rendered["requires_acknowledgement"] is True


def test_missing_variable_is_refused():
    with pytest.raises(ValueError) as excinfo:
        consent_statements.render("onboarding-survey", {"institution_name": "X"})
    assert "contact" in str(excinfo.value)


def test_unknown_statement_is_refused():
    with pytest.raises(ValueError):
        consent_statements.render("does-not-exist", {})


def test_research_consent_is_separate_and_names_its_approval():
    rendered = consent_statements.render(
        "formal-research",
        {
            "study_title": "Onboarding study",
            "investigator": "Dr Example",
            "institution_name": "Example University",
            "ethics_reference": "REB-2026-001",
            "contact": "research@example.edu",
        },
    )
    assert "REB-2026-001" in rendered["body"]
    assert "separate from your course" in rendered["body"]
    assert rendered["purpose"] == "research"


def test_every_statement_declares_its_variables():
    for row in consent_statements.statements():
        payload = consent_statements.payload(row)
        assert payload["variables"], payload["id"]
        assert all(item["name"] for item in payload["variables"])
