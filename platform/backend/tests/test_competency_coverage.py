"""Competency coverage reports the Release 6 review backlog from data."""

from app.services.competency_contract import load_contracts
from app.services.competency_coverage import (
    build_review_packet,
    coverage_summary,
    pending_contracts,
    release6_audit,
)


def test_coverage_summary_matches_the_contracts():
    summary = coverage_summary()
    contracts = load_contracts().get("labs") or {}
    assert summary["total"] == len(contracts)
    assert summary["reviewed"] + summary["pending"] == summary["total"]
    assert summary["coverage_percent"] == 100.0
    assert summary["pending"] == 0


def test_release6_audit_has_no_structural_mapping_gaps():
    audit = release6_audit()
    contracts = load_contracts().get("labs") or {}
    assert audit["labs"]["total"] == len(contracts)
    assert audit["labs"]["contracts"] == len(contracts)
    assert audit["labs"]["missing_contract"] == []
    assert audit["labs"]["missing_competencies"] == []
    assert audit["labs"]["unknown_competencies"] == []
    assert audit["labs"]["bad_weights"] == []
    assert audit["quiz_pathways"]["total"] == 9
    assert audit["quiz_pathways"]["mapped"] == 9
    assert audit["quiz_pathways"]["unmapped"] == []
    assert audit["exercise_quizzes"]["without_contract"] == []
    assert audit["structural_gaps"] is False
    assert audit["foundation_ready"] is True  # every contract carries a signed review
    assert audit["release_6_ready"] is False


def test_review_packet_names_the_contract_and_the_checklist():
    packet = build_review_packet("ai-1-1-prompt-injection-basics")
    assert "# Contract review: ai-1-1-prompt-injection-basics" in packet
    assert "AI-001" in packet
    assert "Review checklist" in packet
    assert "does not change the contract" in packet


def test_pending_contracts_filter_by_track():
    # Every contract is reviewed, so no track has a backlog.
    assert pending_contracts("AI") == []
    assert pending_contracts() == []


def test_track_counts_add_up():
    summary = coverage_summary()
    assert sum(item["total"] for item in summary["tracks"]) == summary["total"]
    assert sum(item["pending"] for item in summary["tracks"]) == summary["pending"]


def test_pending_labs_are_limited_and_labelled():
    summary = coverage_summary()
    assert summary["pending_labs"] == []

