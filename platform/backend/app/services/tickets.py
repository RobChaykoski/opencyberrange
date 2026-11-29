"""Ticket queue and capacity ledger (Release 7.3).

Capacity is the learner's finite attention, not a timer. Accepting a ticket
reserves its effort at once; abandoning returns it only after the cooldown;
failure consumes it. Every change is a ledger row, so the balance can always be
rebuilt and explained.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.models import CampaignArtifact, CampaignEvent, CampaignInstance
from app.models import CampaignTicket, CapacityLedger

DEFAULT_CAPACITY = {"total": 6, "wip_limit": 2, "abandon_cooldown_hours": 24}


class TicketError(Exception):
    """A refusal with a stable code and a message that names the obstacle."""

    def __init__(self, code: str, message: str, status: int = 409) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def capacity_config(campaign: dict) -> dict:
    config = dict(DEFAULT_CAPACITY)
    for key, value in (campaign.get("capacity") or {}).items():
        if value is not None:
            config[key] = value
    return config


def find_ticket(campaign: dict, ticket_key: str) -> dict | None:
    for ticket in campaign.get("tickets") or []:
        if isinstance(ticket, dict) and str(ticket.get("id")) == str(ticket_key):
            return ticket
    return None


def balance(total: int, deltas: list[int]) -> int:
    return int(total) + sum(deltas)


def available_tickets(
    campaign: dict,
    accepted_keys: set[str],
    competencies: set[str],
    artifacts: set[str],
) -> list[dict]:
    """Tickets not yet accepted, with the conditions each one still misses."""
    out: list[dict] = []
    for ticket in campaign.get("tickets") or []:
        if not isinstance(ticket, dict):
            continue
        key = str(ticket.get("id") or "")
        if not key or key in accepted_keys:
            continue
        missing: list[str] = []
        for competency in ticket.get("required_competencies") or []:
            if str(competency) not in competencies:
                missing.append(f"competency {competency}")
        entry = {
            "id": key,
            "title": ticket.get("title"),
            "type": ticket.get("type"),
            "priority": ticket.get("priority", "medium"),
            "effort": ticket.get("effort"),
            "stage": ticket.get("stage"),
            "required_competencies": ticket.get("required_competencies") or [],
            "required_artifacts": ticket.get("required_artifacts") or [],
            "outputs": ticket.get("outputs") or [],
            "decoys": ticket.get("decoys") or [],
            "accepting": not missing,
            "missing": missing,
        }
        out.append(entry)
    return out


def acceptance_problem(
    ticket: dict,
    *,
    wip: int,
    wip_limit: int,
    remaining: int,
    competencies: set[str],
) -> TicketError | None:
    """Order matters: name the competency before the queue or the budget."""
    missing = [
        str(item)
        for item in ticket.get("required_competencies") or []
        if str(item) not in competencies
    ]
    if missing:
        return TicketError(
            "ticket_competency_gate",
            "Not yet demonstrated: " + ", ".join(missing),
            403,
        )
    if wip >= wip_limit:
        return TicketError(
            "ticket_wip_limit",
            f"You already hold {wip} of {wip_limit} tickets; finish one first.",
        )
    effort = int(ticket.get("effort") or 0)
    if effort > remaining:
        return TicketError(
            "ticket_capacity_exhausted",
            f"This ticket needs {effort} capacity; {remaining} remains.",
        )
    return None


def accepted_sets(db: Session, instance: CampaignInstance) -> tuple[set[str], set[str]]:
    rows = (
        db.query(CampaignArtifact)
        .filter(
            CampaignArtifact.instance_id == instance.id,
            CampaignArtifact.status == "accepted",
        )
        .all()
    )
    return (
        {row.artifact_type for row in rows},
        {row.competency for row in rows if row.competency},
    )


def summary(
    db: Session,
    instance: CampaignInstance,
    campaign: dict,
    *,
    now: datetime | None = None,
) -> dict:
    now = now or _now()
    config = capacity_config(campaign)
    rows = (
        db.query(CapacityLedger)
        .filter(CapacityLedger.instance_id == instance.id)
        .all()
    )
    deltas = [row.delta for row in rows if row.effective_at <= now]
    wip = (
        db.query(CampaignTicket)
        .filter(
            CampaignTicket.instance_id == instance.id,
            CampaignTicket.status == "accepted",
        )
        .count()
    )
    return {
        "total": config["total"],
        "wip_limit": config["wip_limit"],
        "abandon_cooldown_hours": config["abandon_cooldown_hours"],
        "remaining": balance(config["total"], deltas),
        "wip": wip,
        "pending_refunds": sum(
            row.delta
            for row in rows
            if row.delta > 0 and row.effective_at > now
        ),
    }


def _event(db: Session, instance: CampaignInstance, action: str, detail: dict) -> None:
    db.add(
        CampaignEvent(
            institution_id=instance.institution_id,
            instance_id=instance.id,
            action=action,
            detail_json=json.dumps(detail, sort_keys=True),
        )
    )


def accept(
    db: Session,
    instance: CampaignInstance,
    campaign: dict,
    ticket_key: str,
    *,
    origin_question_id: int | None = None,
) -> CampaignTicket:
    manifest = find_ticket(campaign, ticket_key)
    if manifest is None:
        raise TicketError(
            "ticket_not_found", f"No ticket named '{ticket_key}' in this campaign.", 404
        )
    existing = (
        db.query(CampaignTicket)
        .filter(
            CampaignTicket.instance_id == instance.id,
            CampaignTicket.ticket_key == ticket_key,
        )
        .first()
    )
    if existing is not None:
        raise TicketError(
            "ticket_already_accepted",
            f"'{ticket_key}' is already {existing.status}; it cannot be taken twice.",
        )

    _, competencies = accepted_sets(db, instance)
    state = summary(db, instance, campaign)
    problem = acceptance_problem(
        manifest,
        wip=state["wip"],
        wip_limit=state["wip_limit"],
        remaining=state["remaining"],
        competencies=competencies,
    )
    if problem is not None:
        raise problem

    ticket = CampaignTicket(
        institution_id=instance.institution_id,
        instance_id=instance.id,
        ticket_key=ticket_key,
        title=str(manifest.get("title") or ticket_key),
        ticket_type=str(manifest.get("type") or "investigation"),
        priority=str(manifest.get("priority") or "medium"),
        effort=int(manifest["effort"]),
        stage=manifest.get("stage"),
        status="accepted",
        origin_question_id=origin_question_id,
    )
    db.add(ticket)
    db.flush()
    db.add(
        CapacityLedger(
            institution_id=instance.institution_id,
            instance_id=instance.id,
            ticket_id=ticket.id,
            delta=-int(manifest["effort"]),
            reason="accepted",
            effective_at=_now(),
        )
    )
    _event(
        db,
        instance,
        "ticket_accepted",
        {"ticket": ticket_key, "effort": ticket.effort},
    )
    db.flush()
    return ticket


def complete(
    db: Session,
    instance: CampaignInstance,
    ticket: CampaignTicket,
    manifest: dict,
) -> CampaignTicket:
    artifacts, _ = accepted_sets(db, instance)
    missing = [
        str(item)
        for item in manifest.get("required_artifacts") or []
        if str(item) not in artifacts
    ]
    if missing:
        raise TicketError(
            "ticket_artifact_gate",
            "Accepted evidence still needed: " + ", ".join(missing),
        )
    ticket.status = "completed"
    ticket.outcome = "completed"
    ticket.closed_at = _now()
    _event(db, instance, "ticket_completed", {"ticket": ticket.ticket_key})
    db.flush()
    return ticket


def fail(
    db: Session,
    instance: CampaignInstance,
    ticket: CampaignTicket,
    reason: str | None = None,
) -> CampaignTicket:
    """Failure consumes the capacity the ticket used; nothing is refunded."""
    ticket.status = "failed"
    ticket.outcome = "failed"
    ticket.closed_at = _now()
    _event(
        db,
        instance,
        "ticket_failed",
        {"ticket": ticket.ticket_key, "reason": reason},
    )
    db.flush()
    return ticket


def abandon(
    db: Session,
    instance: CampaignInstance,
    ticket: CampaignTicket,
    campaign: dict,
) -> CampaignTicket:
    """Return the effort, but only once the cooldown has passed."""
    config = capacity_config(campaign)
    cooldown = int(config["abandon_cooldown_hours"])
    ticket.status = "abandoned"
    ticket.outcome = "abandoned"
    ticket.closed_at = _now()
    db.add(
        CapacityLedger(
            institution_id=instance.institution_id,
            instance_id=instance.id,
            ticket_id=ticket.id,
            delta=int(ticket.effort),
            reason="abandon_refund",
            effective_at=_now() + timedelta(hours=cooldown),
        )
    )
    _event(
        db,
        instance,
        "ticket_abandoned",
        {"ticket": ticket.ticket_key, "cooldown_hours": cooldown},
    )
    db.flush()
    return ticket


def payload(ticket: CampaignTicket) -> dict:
    return {
        "id": ticket.id,
        "ticket_key": ticket.ticket_key,
        "title": ticket.title,
        "type": ticket.ticket_type,
        "priority": ticket.priority,
        "effort": ticket.effort,
        "stage": ticket.stage,
        "status": ticket.status,
        "outcome": ticket.outcome,
        "accepted_at": ticket.accepted_at.isoformat()
        if ticket.accepted_at
        else None,
        "closed_at": ticket.closed_at.isoformat() if ticket.closed_at else None,
    }
