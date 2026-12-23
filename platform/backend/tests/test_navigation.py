"""The Career GPS navigation contract.

Pure-function tests pin the semantics that make the contract trustworthy:
unmeasured is not zero, weights renormalise instead of a missing factor counting
as zero, a pivot leaves nothing lost, and the three territory states are
distinguishable.
"""

from __future__ import annotations

import pytest

from app.services import navigation


def _state(score, evidence=1, recent=0, domain="NET"):
    return {
        "id": f"{domain}-001",
        "name": "Example",
        "domain": domain,
        "score": score,
        "evidence": evidence,
        "recent": recent,
        "held": score is not None and score >= navigation.HELD_THRESHOLD,
        "territory": navigation._territory(score, evidence),
    }


ROLE = {
    "id": "soc-analyst",
    "title": "SOC Analyst",
    "critical_competencies": ["NET-001", "WIN-001", "TH-001"],
    "level_requirements": {"NET": "Gold", "WIN": "Silver", "TH": "Bronze"},
}
OTHER_ROLE = {
    "id": "threat-hunter",
    "title": "Threat Hunter",
    "critical_competencies": ["NET-001", "TH-001", "TH-002"],
    "level_requirements": {"NET": "Silver", "TH": "Gold"},
}


def test_overlap_is_evidence_weighted_partial_credit():
    states = {
        "NET-001": _state(80),
        "WIN-001": _state(40),
    }
    overlap = navigation.overlap_for(states, ROLE)

    # 80/100 credited for one, 40/100 for the other, nothing for the third.
    assert overlap["percent"] == pytest.approx(40.0, abs=0.1)
    # 40 is below the Bronze line, so it is partial rather than held.
    assert overlap["held"] == ["NET-001"]
    assert overlap["partial"] == ["WIN-001"]
    assert overlap["missing"] == ["TH-001"]


def test_distance_is_withheld_when_unmeasured():
    assert navigation.confidence_for(0) == "unmeasured"
    assert navigation.confidence_for(4) == "low"
    assert navigation.confidence_for(10) == "moderate"
    assert navigation.confidence_for(40) == "good"

    unmeasured = navigation.distance_for(0.0, "unmeasured")
    assert unmeasured["percent"] is None
    assert unmeasured["label"] == "unmeasured"
    assert unmeasured["reason"]

    measured = navigation.distance_for(66.0, "moderate")
    assert measured["percent"] == 34.0
    assert measured["label"] == "estimated"


def test_role_without_competencies_has_no_distance():
    result = navigation.overlap_for({}, {"critical_competencies": []})
    assert result["percent"] is None


def test_pivot_renormalises_instead_of_zeroing_a_missing_factor():
    states = {
        "NET-001": _state(90, evidence=3),
        "TH-001": _state(70, evidence=2),
    }
    pivot = navigation.pivot_for(states, None, ROLE)

    # No origin role, so path synergy is absent; the other three renormalise.
    assert pivot["factors"]["path_synergy"]["score"] is None
    assert pivot["weights_applied"]
    assert sum(pivot["weights_applied"].values()) == pytest.approx(1.0, abs=1e-3)
    # Recomputing by hand must match: the three weights are scaled up.
    expected = sum(
        navigation.PIVOT_WEIGHTS[name] / 0.85 * row["score"]
        for name, row in pivot["factors"].items()
        if row["score"] is not None
    )
    assert pivot["score"] == pytest.approx(expected, abs=0.1)


def test_pivot_banks_what_the_destination_does_not_need_and_loses_nothing():
    states = {
        "WIN-001": _state(90, evidence=4),
        "NET-001": _state(90, evidence=2),
    }
    pivot = navigation.pivot_for(states, ROLE, OTHER_ROLE)

    assert pivot["lost_percent"] == 0.0
    assert pivot["retained_percent"] == 100.0
    # WIN-001 is held but not required by the destination, so it is banked.
    assert "WIN-001" in pivot["banked"]
    assert pivot["banked_count"] == len(pivot["banked"])
    assert "WIN-001" not in pivot["reusable"]["competencies"]


def test_pivot_scores_a_neighbour_higher_than_an_unrelated_role():
    states = {"NET-001": _state(70, evidence=2), "TH-001": _state(70, evidence=2)}
    near = navigation.pivot_for(states, ROLE, OTHER_ROLE)
    far = navigation.pivot_for(
        states,
        ROLE,
        {
            "id": "grc-analyst",
            "title": "GRC Analyst",
            "critical_competencies": ["GRC-001", "GRC-002"],
            "level_requirements": {"GRC": "Gold"},
        },
    )
    assert near["factors"]["path_synergy"]["score"] > far["factors"]["path_synergy"]["score"]


def test_territory_separates_known_adjacent_and_unknown():
    assert navigation._territory(80, 2) == "known"
    assert navigation._territory(80, 1) == "adjacent"
    assert navigation._territory(30, 0) == "adjacent"
    assert navigation._territory(None, 0) == "unknown"


def test_evidence_tiers_describe_depth_without_changing_scores():
    assert navigation.evidence_tier_for(
        evidence=0, knowledge=False, clean_solves=0, advanced_labs=0, recent=0
    ) == "unseen"
    assert navigation.evidence_tier_for(
        evidence=0, knowledge=False, clean_solves=0, advanced_labs=0, recent=0,
        external_credit=True,
    ) == "interest"
    assert navigation.evidence_tier_for(
        evidence=0, knowledge=True, clean_solves=0, advanced_labs=0, recent=0
    ) == "knowledge"
    assert navigation.evidence_tier_for(
        evidence=1, knowledge=False, clean_solves=0, advanced_labs=0, recent=0
    ) == "practical"
    assert navigation.evidence_tier_for(
        evidence=2, knowledge=False, clean_solves=1, advanced_labs=0, recent=0
    ) == "applied"
    assert navigation.evidence_tier_for(
        evidence=3, knowledge=False, clean_solves=1, advanced_labs=0, recent=1
    ) == "operational"


def test_freshness_bands_are_labels_not_scores():
    from datetime import datetime, timezone

    now = datetime(2026, 12, 23, tzinfo=timezone.utc)
    assert navigation.freshness_for(None)["band"] == "unmeasured"
    assert navigation.freshness_for("2026-12-10T00:00:00", now)["band"] == "current"
    assert navigation.freshness_for("2026-10-01T00:00:00", now)["band"] == "aging"
    assert navigation.freshness_for("2025-01-01T00:00:00", now)["band"] == "stale"
    assert navigation.freshness_for("not-a-date", now)["band"] == "unmeasured"


def test_route_steps_name_a_lab_and_a_cost_for_each_gap():
    states = {"NET-001": _state(90), "WIN-001": _state(10)}
    route = navigation.route_for(states, ROLE, weekly_hours=3.5)

    assert route["gap_count"] == 2  # WIN-001 partial, TH-001 missing
    assert [step["order"] for step in route["steps"]] == [1, 2]
    assert route["duration"]["weeks"] >= 1
    assert route["duration"]["weeks_min"] <= route["duration"]["weeks"]
    assert route["duration"]["weeks_max"] >= route["duration"]["weeks"]
    # A route is a curriculum estimate, never a promise.
    assert route["duration"]["basis"] == "curriculum_estimate"


def test_contract_declares_calibration_unavailable_rather_than_guessing():
    # The block ships in every response, so the UI cannot invent a figure.
    assert navigation.CALIBRATION["available"] is False
    assert navigation.CALIBRATION["required_inputs"]
    assert "suppressed" in navigation.CALIBRATION["reason"]
    assert navigation.BIAS_CONTROLS["demographics"]
    assert navigation.BIAS_CONTROLS["popularity"]


@pytest.mark.db
def test_navigation_endpoint_is_consent_gated_and_returns_the_contract(client, db_session):
    import uuid

    from app.auth import get_password_hash
    from app.consent import service as consent_service
    from app.models import User

    suffix = uuid.uuid4().hex[:8]
    # Test-only login credential; security-delta: allow credential-like assignment
    password = "Navigation#Pass123"
    user = User(
        username=f"nav_{suffix}",
        email=f"nav_{suffix}@example.org",
        hashed_password=get_password_hash(password),
        is_active=True,
        is_approved=True,
        role="student",
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    login = client.post(
        "/api/auth/login", data={"username": user.username, "password": password}
    )
    assert login.status_code == 200, login.text
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    # Consent is not granted by default, so the evidence view is blocked.
    blocked = client.get("/api/navigation/position", headers=headers)
    assert blocked.status_code == 403
    assert blocked.headers.get("X-Consent-Status")
    assert client.get("/api/navigation/constellation", headers=headers).status_code == 403

    consent_service.grant(db_session, user.id, "cyber_gps")

    response = client.get("/api/navigation/position", headers=headers)
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["contract_version"] == "1.2"
    assert body["calibration"]["available"] is False
    # A learner with no evidence gets no fabricated distance.
    assert body["position"]["evidence_total"] == 0
    assert body["position"]["anchor_role"] is None
    for destination in body["destinations"]:
        assert destination["distance"]["label"] == "unmeasured"
        assert destination["distance"]["percent"] is None

    route = client.get("/api/navigation/route/soc-analyst", headers=headers)
    assert route.status_code == 200, route.text
    assert route.json()["route"]["role_id"] == "soc-analyst"
    assert route.json()["pivot"]["lost_percent"] == 0.0

    constellation = client.get("/api/navigation/constellation", headers=headers)
    assert constellation.status_code == 200, constellation.text
    graph = constellation.json()
    assert graph["contract_version"] == "1.2"
    assert graph["view"] == "constellation"
    assert graph["nodes"] and graph["roles"] and graph["edges"]
    assert {"x", "y", "z"} <= set(graph["nodes"][0])
    assert {"x", "y", "z"} <= set(graph["roles"][0])
    assert graph["summary"]["competencies"] == len(graph["nodes"])
    assert graph["summary"]["roles"] == len(graph["roles"])

    missing = client.get("/api/navigation/route/not-a-role", headers=headers)
    assert missing.status_code == 404
