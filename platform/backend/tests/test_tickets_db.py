"""Ticket board and capacity against a real database (skipped without a test DB)."""

from __future__ import annotations

CAMPAIGN = "linux-exposure-to-response"


def _start(client, headers):
    resp = client.post(f"/api/campaigns/{CAMPAIGN}/start", headers=headers)
    assert resp.status_code == 201


def _artifact(client, headers, artifact_type, competency):
    resp = client.post(
        f"/api/campaigns/{CAMPAIGN}/artifacts",
        headers=headers,
        json={"artifact_type": artifact_type, "competency": competency},
    )
    assert resp.status_code == 201


def test_competency_gate_blocks_before_any_work(client, auth_headers):
    _start(client, auth_headers)
    resp = client.post(
        f"/api/campaigns/{CAMPAIGN}/tickets/triage-exposed-services/accept",
        headers=auth_headers,
        json={},
    )
    assert resp.status_code == 403
    assert resp.headers["X-Error-Code"] == "ticket_competency_gate"
    assert "NET-031" in resp.json()["detail"]


def test_accept_reserves_capacity_and_counts_toward_wip(client, auth_headers):
    _start(client, auth_headers)
    _artifact(client, auth_headers, "asset_record", "NET-031")

    resp = client.post(
        f"/api/campaigns/{CAMPAIGN}/tickets/triage-exposed-services/accept",
        headers=auth_headers,
        json={},
    )
    assert resp.status_code == 201
    assert resp.json()["status"] == "accepted"

    again = client.post(
        f"/api/campaigns/{CAMPAIGN}/tickets/triage-exposed-services/accept",
        headers=auth_headers,
        json={},
    )
    assert again.status_code == 409
    assert again.headers["X-Error-Code"] == "ticket_already_accepted"

    capacity = client.get(
        f"/api/campaigns/{CAMPAIGN}/capacity", headers=auth_headers
    ).json()
    assert capacity["remaining"] == 8
    assert capacity["wip"] == 1

    _artifact(client, auth_headers, "authentication_result", "NET-033")
    second = client.post(
        f"/api/campaigns/{CAMPAIGN}/tickets/validate-access-path/accept",
        headers=auth_headers,
        json={},
    )
    assert second.status_code == 201

    third = client.post(
        f"/api/campaigns/{CAMPAIGN}/tickets/escalate-through-suid/accept",
        headers=auth_headers,
        json={},
    )
    assert third.status_code == 403
    assert third.headers["X-Error-Code"] == "ticket_competency_gate"

    _artifact(client, auth_headers, "privilege_finding", "LIN-005")
    third = client.post(
        f"/api/campaigns/{CAMPAIGN}/tickets/escalate-through-suid/accept",
        headers=auth_headers,
        json={},
    )
    assert third.status_code == 409
    assert third.headers["X-Error-Code"] == "ticket_wip_limit"


def test_completion_needs_the_declared_artifact(client, auth_headers):
    _start(client, auth_headers)
    _artifact(client, auth_headers, "asset_record", "NET-031")
    client.post(
        f"/api/campaigns/{CAMPAIGN}/tickets/triage-exposed-services/accept",
        headers=auth_headers,
        json={},
    )

    blocked = client.post(
        f"/api/campaigns/{CAMPAIGN}/tickets/triage-exposed-services/complete",
        headers=auth_headers,
    )
    assert blocked.status_code == 409
    assert blocked.headers["X-Error-Code"] == "ticket_artifact_gate"
    assert "service_inventory" in blocked.json()["detail"]

    _artifact(client, auth_headers, "service_inventory", None)
    done = client.post(
        f"/api/campaigns/{CAMPAIGN}/tickets/triage-exposed-services/complete",
        headers=auth_headers,
    )
    assert done.status_code == 200
    assert done.json()["outcome"] == "completed"


def test_abandon_holds_the_refund_until_the_cooldown(client, auth_headers):
    _start(client, auth_headers)
    _artifact(client, auth_headers, "asset_record", "NET-031")
    client.post(
        f"/api/campaigns/{CAMPAIGN}/tickets/triage-exposed-services/accept",
        headers=auth_headers,
        json={},
    )
    abandoned = client.post(
        f"/api/campaigns/{CAMPAIGN}/tickets/triage-exposed-services/abandon",
        headers=auth_headers,
    )
    assert abandoned.status_code == 200
    capacity = abandoned.json()["capacity"]
    assert capacity["pending_refunds"] == 1
    assert capacity["remaining"] == 8
    assert capacity["wip"] == 0


def test_failure_consumes_capacity(client, auth_headers):
    _start(client, auth_headers)
    _artifact(client, auth_headers, "asset_record", "NET-031")
    client.post(
        f"/api/campaigns/{CAMPAIGN}/tickets/triage-exposed-services/accept",
        headers=auth_headers,
        json={},
    )
    failed = client.post(
        f"/api/campaigns/{CAMPAIGN}/tickets/triage-exposed-services/fail",
        headers=auth_headers,
        json={"reason": "print spooler lied"},
    )
    assert failed.status_code == 200
    assert failed.json()["outcome"] == "failed"

    capacity = client.get(
        f"/api/campaigns/{CAMPAIGN}/capacity", headers=auth_headers
    ).json()
    assert capacity["remaining"] == 8
    assert capacity["pending_refunds"] == 0
    assert capacity["wip"] == 0


def test_board_marks_blocked_tickets(client, auth_headers):
    _start(client, auth_headers)
    board = client.get(f"/api/campaigns/{CAMPAIGN}/tickets", headers=auth_headers)
    assert board.status_code == 200
    body = board.json()
    assert body["capacity"]["remaining"] == 9
    triage = next(
        item for item in body["available"] if item["id"] == "triage-exposed-services"
    )
    assert triage["accepting"] is False
    assert triage["missing"] == ["competency NET-031"]


def test_ticket_endpoints_require_authentication(client):
    assert client.get(f"/api/campaigns/{CAMPAIGN}/tickets").status_code == 401
    assert (
        client.post(
            f"/api/campaigns/{CAMPAIGN}/tickets/triage-exposed-services/accept",
            json={},
        ).status_code
        == 401
    )





