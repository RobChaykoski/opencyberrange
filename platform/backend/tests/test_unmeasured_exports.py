"""Exports must show unmeasured evidence as a dash or a label, never as zero."""

from app.services.portfolio import _score_label
from app.services.profile_report import (
    competency_score_label,
    competency_transcript_rows,
    generate_profile_transcript,
)
from app.services.report_pdf import _pct


def test_pct_is_unmeasured_when_the_denominator_is_zero():
    assert _pct(0.0, 0) == "—"
    assert _pct(87.5, 0) == "—"


def test_pct_is_unmeasured_when_the_value_is_missing():
    assert _pct(None) == "—"
    assert _pct(None, 12) == "—"


def test_pct_still_formats_measured_values():
    assert _pct(0.0, 4) == "0.0% (n=4)"
    assert _pct(87.5) == "87.5%"


def test_portfolio_labels_a_missing_score_as_not_measured():
    assert _score_label(None) == "Not measured"
    assert _score_label(0) == "0"
    assert _score_label(42) == "42"


def test_transcript_competency_label_never_coerces_missing_to_zero():
    assert competency_score_label(None) == "Not measured"
    assert competency_score_label({"score": None}) == "Not measured"
    assert competency_score_label({"score": 0}) == "0"
    assert competency_score_label(
        {"score": 58.5, "level": {"label": "Practitioner"}, "provisional": True}
    ) == "58.5 (Practitioner - provisional)"
    assert competency_score_label(
        {"score": 72, "level": {"label": "Specialist"}, "provisional": False}
    ) == "72 (Specialist)"


def test_transcript_competency_rows_keep_unmeasured_domains_and_evidence_counts():
    profile = {
        "domains": [
            {
                "id": "NET",
                "label": "Networking",
                "categories": [
                    {
                        "id": "NET-CORE",
                        "label": "Core",
                        "competencies": [
                            {
                                "id": "NET-001",
                                "name": "OSI Model",
                                "evidence_count": 2,
                                "assessment": {"score": 64.0, "level": {"label": "Practitioner"}, "provisional": False},
                            },
                            {
                                "id": "NET-002",
                                "name": "TCP/IP Model",
                                "evidence_count": 0,
                                "assessment": {"score": None},
                            },
                        ],
                    }
                ],
            },
            {
                "id": "TH",
                "label": "Threat Hunting",
                "categories": [
                    {
                        "id": "TH-HUNT",
                        "label": "Hunting",
                        "competencies": [
                            {"id": "TH-003", "name": "Detection Engineering", "evidence_count": 0, "assessment": {"score": None}}
                        ],
                    }
                ],
            },
        ]
    }
    domains, evidenced = competency_transcript_rows(profile)
    assert domains[0] == {
        "domain": "Networking",
        "total": 2,
        "with_evidence": 1,
        "mean": "64.0 (1 scored)",
    }
    assert domains[1]["mean"] == "Not measured"
    assert [row["name"] for row in evidenced] == ["OSI Model"]
    assert evidenced[0]["score"] == "64.0 (Practitioner)"
    assert evidenced[0]["evidence"] == 2


def test_transcript_renders_with_and_without_competency_profile():
    summary = {
        "user": {"username": "learner", "display_name": "Test Learner", "email": "learner@example.org"},
        "totals": {"certificates": 0, "labs_completed": 0, "labs_total": 0, "progress_percent": 0, "achievements": 0},
        "certificates": [],
        "tracks": [],
        "completions": [],
        "achievements": [],
    }
    empty_profile = {
        "domains": [
            {
                "id": "NET",
                "label": "Networking",
                "categories": [
                    {
                        "id": "NET-CORE",
                        "label": "Core",
                        "competencies": [
                            {"id": "NET-001", "name": "OSI Model", "evidence_count": 0, "assessment": {"score": None}}
                        ],
                    }
                ],
            }
        ]
    }
    assert generate_profile_transcript(summary).startswith(b"%PDF")
    assert generate_profile_transcript(summary, "UTC", empty_profile).startswith(b"%PDF")
