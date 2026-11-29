"""Campaign endpoints against a real database (skipped without TEST_DATABASE_URL)."""

from __future__ import annotations

import pytest

from app.models import Lab

CAMPAIGN = "linux-exposure-to-response"
LAB_SLUGS = (
    "linux-1-1-ssh-service-detection",
    "linux-2-5-ssh-history-analysis",
    "linux-2-1-ssh-basic-login",
)


@pytest.fixture()
def campaign_labs(db_session):
    """The manifest names production labs; create rows only if the DB lacks them."""
    created: list[int] = []
    for slug in LAB_SLUGS:
        if db_session.query(Lab).filter(Lab.slug == slug).first() is None:
            lab = Lab(
                name=slug,
                slug=slug,
                description="Created by the campaign API test",
                compose_file="services: {}\n",
                is_active=True,
                visibility="public",
            )
            db_session.add(lab)
            db_session.commit()
            created.append(lab.id)
    yield
    for lab_id in created:
        db_session.query(Lab).filter(Lab.id == lab_id).delete()
    db_session.commit()


def test_unknown_campaign_is_404(client, auth_headers):
    resp = client.get("/api/campaigns/not-a-campaign", headers=auth_headers)
    assert resp.status_code == 404
    assert resp.headers["X-Error-Code"] == "campaign_not_found"


def test_start_accept_state_question_and_access(
    client, auth_headers, campaign_labs
):
    started = client.post(f"/api/campaigns/{CAMPAIGN}/start", headers=auth_headers)
    assert started.status_code == 201
    assert started.json()["status"] == "active"

    second = client.post(f"/api/campaigns/{CAMPAIGN}/start", headers=auth_headers)
    assert second.json()["id"] == started.json()["id"]

    artifact = client.post(
        f"/api/campaigns/{CAMPAIGN}/artifacts",
        headers=auth_headers,
        json={
            "artifact_type": "asset_record",
            "competency": "NET-031",
            "source_lab": "linux-1-1-ssh-service-detection",
            "payload": {"host": "10.10.10.5"},
        },
    )
    assert artifact.status_code == 201

    state = client.put(
        f"/api/campaigns/{CAMPAIGN}/state",
        headers=auth_headers,
        json={"entity": "asset", "field": "hostname", "value": "target-01"},
    )
    assert state.status_code == 200
    assert state.json()["value"] == "target-01"

    question = client.post(
        f"/api/campaigns/{CAMPAIGN}/questions",
        headers=auth_headers,
        json={
            "question": "Which service accepts the leaked credential?",
            "created_by_lab": "linux-2-5-ssh-history-analysis",
            "resolution_lab": "linux-2-1-ssh-basic-login",
            "required_evidence": ["authentication_result"],
        },
    )
    assert question.status_code == 201

    resolved = client.post(
        f"/api/campaigns/{CAMPAIGN}/questions/{question.json()['id']}/resolve",
        headers=auth_headers,
        json={"status": "resolved"},
    )
    assert resolved.json()["status"] == "resolved"

    access = client.get(
        f"/api/campaigns/{CAMPAIGN}/labs/linux-1-1-ssh-service-detection/access",
        headers=auth_headers,
    )
    assert access.status_code == 200
    assert "allowed" in access.json()
    assert "missing" in access.json()

    instance = client.get(f"/api/campaigns/{CAMPAIGN}/instance", headers=auth_headers)
    body = instance.json()
    assert body["state"]["asset.hostname"] == "target-01"
    assert body["artifacts"][0]["artifact_type"] == "asset_record"
    assert body["questions"][0]["status"] == "resolved"


def test_artifact_from_another_campaign_is_rejected(client, auth_headers):
    client.post(f"/api/campaigns/{CAMPAIGN}/start", headers=auth_headers)
    resp = client.post(
        f"/api/campaigns/{CAMPAIGN}/artifacts",
        headers=auth_headers,
        json={"artifact_type": "asset_record", "source_lab": "pytest-not-in-campaign"},
    )
    assert resp.status_code == 400
    assert resp.headers["X-Error-Code"] == "campaign_lab_not_in_campaign"


def test_completion_requires_every_competency(client, auth_headers):
    client.post(f"/api/campaigns/{CAMPAIGN}/start", headers=auth_headers)
    resp = client.post(f"/api/campaigns/{CAMPAIGN}/complete", headers=auth_headers)
    assert resp.status_code == 409
    assert resp.headers["X-Error-Code"] == "campaign_incomplete"


def test_cohort_is_staff_only(client, auth_headers):
    resp = client.get(f"/api/campaigns/{CAMPAIGN}/cohort", headers=auth_headers)
    assert resp.status_code == 403


def test_endpoints_require_authentication(client):
    assert client.get(f"/api/campaigns/{CAMPAIGN}/instance").status_code == 401
    assert client.get("/api/campaigns").status_code == 401
