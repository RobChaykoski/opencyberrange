"""Ticket board and capacity endpoints (Release 7.3).

The board shows what can be taken now and what each blocked ticket still needs.
Capacity is read from the ledger, never from a counter that can drift.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api_errors import api_error
from app.auth import get_current_active_user
from app.database import get_db
from app.models import CampaignInstance, CampaignTicket, User
from app.services import campaigns as campaign_catalogue
from app.services import tickets as ticket_service
from app.services.campaign_state import active_instance

router = APIRouter()


class AcceptIn(BaseModel):
    origin_question_id: int | None = None


class ReasonIn(BaseModel):
    reason: str | None = Field(None, max_length=200)


def _campaign(campaign_id: str) -> dict:
    found = campaign_catalogue.campaign(campaign_id)
    if found is None:
        raise api_error(
            404, "campaign_not_found", f"No campaign named '{campaign_id}' is published."
        )
    return found


def _instance(db: Session, campaign_id: str, user: User) -> CampaignInstance:
    instance = active_instance(db, user.id, campaign_id)
    if instance is None:
        raise api_error(
            404, "campaign_not_started", "Start the campaign before taking tickets."
        )
    return instance


def _ticket(
    db: Session, instance: CampaignInstance, ticket_key: str, *, open_only: bool
) -> CampaignTicket:
    ticket = (
        db.query(CampaignTicket)
        .filter(
            CampaignTicket.instance_id == instance.id,
            CampaignTicket.ticket_key == ticket_key,
        )
        .first()
    )
    if ticket is None:
        raise api_error(
            404, "ticket_not_accepted", f"'{ticket_key}' was never accepted."
        )
    if open_only and ticket.status != "accepted":
        raise api_error(
            409, "ticket_closed", f"'{ticket_key}' is already {ticket.status}."
        )
    return ticket


def _manifest(campaign: dict, ticket_key: str) -> dict:
    manifest = ticket_service.find_ticket(campaign, ticket_key)
    if manifest is None:
        raise api_error(
            404, "ticket_not_found", f"No ticket named '{ticket_key}' in this campaign."
        )
    return manifest


@router.get("/{campaign_id}/capacity")
def get_capacity(
    campaign_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    campaign = _campaign(campaign_id)
    instance = _instance(db, campaign_id, current_user)
    return ticket_service.summary(db, instance, campaign)


@router.get("/{campaign_id}/tickets")
def board(
    campaign_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    campaign = _campaign(campaign_id)
    instance = _instance(db, campaign_id, current_user)
    taken = (
        db.query(CampaignTicket)
        .filter(CampaignTicket.instance_id == instance.id)
        .order_by(CampaignTicket.id)
        .all()
    )
    artifact_types, competencies = ticket_service.accepted_sets(db, instance)
    return {
        "capacity": ticket_service.summary(db, instance, campaign),
        "available": ticket_service.available_tickets(
            campaign,
            {row.ticket_key for row in taken},
            competencies,
            artifact_types,
        ),
        "tickets": [ticket_service.payload(row) for row in taken],
    }


@router.post("/{campaign_id}/tickets/{ticket_key}/accept", status_code=201)
def accept_ticket(
    campaign_id: str,
    ticket_key: str,
    payload: AcceptIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    campaign = _campaign(campaign_id)
    instance = _instance(db, campaign_id, current_user)
    try:
        ticket = ticket_service.accept(
            db,
            instance,
            campaign,
            ticket_key,
            origin_question_id=payload.origin_question_id,
        )
    except ticket_service.TicketError as exc:
        raise api_error(exc.status, exc.code, exc.message) from exc
    db.commit()
    return ticket_service.payload(ticket)


@router.post("/{campaign_id}/tickets/{ticket_key}/complete")
def complete_ticket(
    campaign_id: str,
    ticket_key: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    campaign = _campaign(campaign_id)
    instance = _instance(db, campaign_id, current_user)
    ticket = _ticket(db, instance, ticket_key, open_only=True)
    manifest = _manifest(campaign, ticket_key)
    try:
        ticket_service.complete(db, instance, ticket, manifest)
    except ticket_service.TicketError as exc:
        raise api_error(exc.status, exc.code, exc.message) from exc
    db.commit()
    return ticket_service.payload(ticket)


@router.post("/{campaign_id}/tickets/{ticket_key}/fail")
def fail_ticket(
    campaign_id: str,
    ticket_key: str,
    payload: ReasonIn | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    _campaign(campaign_id)
    instance = _instance(db, campaign_id, current_user)
    ticket = _ticket(db, instance, ticket_key, open_only=True)
    ticket_service.fail(db, instance, ticket, reason=payload.reason if payload else None)
    db.commit()
    return ticket_service.payload(ticket)


@router.post("/{campaign_id}/tickets/{ticket_key}/abandon")
def abandon_ticket(
    campaign_id: str,
    ticket_key: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    campaign = _campaign(campaign_id)
    instance = _instance(db, campaign_id, current_user)
    ticket = _ticket(db, instance, ticket_key, open_only=True)
    ticket_service.abandon(db, instance, ticket, campaign)
    db.commit()
    return {
        "ticket": ticket_service.payload(ticket),
        "capacity": ticket_service.summary(db, instance, campaign),
    }
