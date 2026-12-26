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
    pending = [
        slug
        for slug, contract in contracts.items()
        if contract.get("review_status") != "reviewed"
    ]
    assert summary["total"] == len(contracts)
    assert summary["reviewed"] + summary["pending"] == summary["total"]
    assert summary["coverage_percent"] == round(
        (summary["reviewed"] / summary["total"]) * 100, 1
    )
    assert summary["pending"] == len(pending)


def test_release6_audit_has_no_structural_mapping_gaps():
    audit = release6_audit()
    contracts = load_contracts().get("labs") or {}
    assert audit["labs"]["total"] == len(contracts)
    assert audit["labs"]["contracts"] == len(contracts)
    assert audit["labs"]["missing_contract"] == []
    assert audit["labs"]["missing_competencies"] == []
    assert audit["labs"]["unknown_competencies"] == []
    assert audit["labs"]["bad_weights"] == []
    assert audit["quiz_pathways"]["total"] == 11
    assert audit["quiz_pathways"]["mapped"] == 11
    assert audit["quiz_pathways"]["unmapped"] == []
    assert audit["exercise_quizzes"]["without_contract"] == []
    assert audit["structural_gaps"] is False
    # Foundation is ready only when every contract carries a signed review.
    assert audit["foundation_ready"] is (audit["labs"]["pending_review"] == 0)
    assert audit["capstones"]["status"] == "role_profile_capstones"
    assert audit["capstones"]["objects"] == audit["capstones"]["mapped"] > 0
    assert audit["badges"]["status"] == "explicit_competency_lists"
    assert audit["badges"]["individually_mapped"] is True
    assert audit["badges"]["mapped"] == audit["badges"]["total"] > 0
    # Every object category is mapped when the lab contracts are reviewed.
    assert audit["release_6_ready"] is (audit["foundation_ready"] and audit["structural_gaps"] is False)


def test_review_packet_names_the_contract_and_the_checklist():
    packet = build_review_packet("ai-1-1-prompt-injection-basics")
    assert "# Contract review: ai-1-1-prompt-injection-basics" in packet
    assert "AI-001" in packet
    assert "Review checklist" in packet
    assert "does not change the contract" in packet


def test_pending_contracts_filter_by_track():
    contracts = load_contracts().get("labs") or {}
    expected = sorted(
        slug
        for slug, contract in contracts.items()
        if contract.get("review_status") != "reviewed"
    )
    assert sorted(row["slug"] for row in pending_contracts()) == expected
    for track in {contract.get("track") for contract in contracts.values()}:
        expected_track = sorted(
            slug
            for slug, contract in contracts.items()
            if contract.get("review_status") != "reviewed"
            and contract.get("track") == track
        )
        assert sorted(
            row["slug"] for row in pending_contracts(track)
        ) == expected_track


def test_track_counts_add_up():
    summary = coverage_summary()
    assert sum(item["total"] for item in summary["tracks"]) == summary["total"]
    assert sum(item["pending"] for item in summary["tracks"]) == summary["pending"]


def test_pending_labs_are_limited_and_labelled():
    summary = coverage_summary()
    expected = sorted(
        slug
        for slug, contract in (load_contracts().get("labs") or {}).items()
        if contract.get("review_status") != "reviewed"
    )
    assert [item["slug"] for item in summary["pending_labs"]] == expected[:25]
    for item in summary["pending_labs"]:
        assert item["track"] and item["status"]

