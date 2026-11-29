"""Ticket and capacity rules (Release 7.3)."""

from __future__ import annotations

from app.services import campaigns as catalogue
from app.services.tickets import (
    acceptance_problem,
    available_tickets,
    balance,
    capacity_config,
)


def _manifest():
    return catalogue.campaign("linux-exposure-to-response")


def test_capacity_defaults_when_manifest_is_silent():
    config = capacity_config({})
    assert config["total"] == 6
    assert config["wip_limit"] == 2
    assert config["abandon_cooldown_hours"] == 24


def test_manifest_capacity_overrides_defaults():
    config = capacity_config({"capacity": {"total": 10, "wip_limit": 3}})
    assert config["total"] == 10
    assert config["wip_limit"] == 3
    assert config["abandon_cooldown_hours"] == 24


def test_balance_sums_deltas():
    assert balance(6, []) == 6
    assert balance(6, [-2, -1]) == 3
    assert balance(6, [-2, 2]) == 6


def test_available_tickets_name_missing_competencies():
    found = _manifest()
    entries = available_tickets(found, set(), set(), set())
    triage = next(item for item in entries if item["id"] == "triage-exposed-services")
    assert triage["accepting"] is False
    assert triage["missing"] == ["competency NET-031"]

    entries = available_tickets(found, set(), {"NET-031"}, set())
    triage = next(item for item in entries if item["id"] == "triage-exposed-services")
    assert triage["accepting"] is True


def test_taken_tickets_leave_the_board():
    found = _manifest()
    entries = available_tickets(found, {"triage-exposed-services"}, {"NET-031"}, set())
    assert all(item["id"] != "triage-exposed-services" for item in entries)


def test_competency_is_named_before_queue_or_budget():
    ticket = {"effort": 3, "required_competencies": ["LIN-005"]}
    problem = acceptance_problem(
        ticket, wip=2, wip_limit=2, remaining=1, competencies=set()
    )
    assert problem is not None
    assert problem.code == "ticket_competency_gate"
    assert problem.status == 403
    assert "LIN-005" in problem.message


def test_wip_limit_refuses_before_capacity():
    ticket = {"effort": 3, "required_competencies": ["NET-031"]}
    problem = acceptance_problem(
        ticket, wip=2, wip_limit=2, remaining=1, competencies={"NET-031"}
    )
    assert problem is not None
    assert problem.code == "ticket_wip_limit"


def test_capacity_exhaustion_names_the_shortfall():
    ticket = {"effort": 3, "required_competencies": ["NET-031"]}
    problem = acceptance_problem(
        ticket, wip=1, wip_limit=2, remaining=2, competencies={"NET-031"}
    )
    assert problem is not None
    assert problem.code == "ticket_capacity_exhausted"
    assert "3" in problem.message and "2" in problem.message


def test_acceptance_is_allowed_when_every_condition_holds():
    ticket = {"effort": 1, "required_competencies": ["NET-031"]}
    assert (
        acceptance_problem(
            ticket, wip=0, wip_limit=2, remaining=6, competencies={"NET-031"}
        )
        is None
    )


def test_manifest_tickets_fit_the_capacity_budget():
    found = _manifest()
    config = capacity_config(found)
    total_effort = sum(int(ticket["effort"]) for ticket in found["tickets"])
    assert total_effort <= config["total"]
