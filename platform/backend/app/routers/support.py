"""Learner support tickets (Pilot 2).

``POST /api/support/requests`` is the "Stuck?" control: it files a journey
ticket of type ``support``, emails the operator, and returns the ticket key so
the learner knows the request exists. The admin queue claims and resolves it.
"""

from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks, Depends, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api_errors import api_error
from app.auth import get_current_active_user, get_current_admin_user
from app.database import SessionLocal, get_db
from app.models import User
from app.ratelimit import create_limiter
from app.services import journey_tickets

limiter = create_limiter()

learner = APIRouter()
admin = APIRouter()


class SupportIn(BaseModel):
    lab_slug: str = Field(..., min_length=1, max_length=150)
    step: str | None = Field(default=None, max_length=120)
    message: str = Field(..., min_length=10, max_length=2000)
    contact_email: str | None = Field(default=None, max_length=255)
    session_id: int | None = None
    journey_stage: str = Field(default="first-lab", max_length=64)


class ResolveIn(BaseModel):
    note: str = Field(default="", max_length=500)


def _notify(ticket_id: int) -> None:
    db = SessionLocal()
    try:
        journey_tickets.notify(db, ticket_id)
    finally:
        db.close()


@learner.post("/requests", status_code=201)
@limiter.limit("5/minute")
def create_support_request(
    request: Request,
    payload: SupportIn,
    background: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    try:
        row = journey_tickets.create_support(
            db,
            current_user,
            lab_slug=payload.lab_slug,
            step=payload.step,
            message=payload.message,
            contact_email=payload.contact_email,
            session_id=payload.session_id,
            journey_stage=payload.journey_stage,
        )
    except journey_tickets.JourneyTicketError as exc:
        raise api_error(exc.status, exc.code, exc.message) from exc
    background.add_task(_notify, row.id)
    return journey_tickets.payload(row)


@learner.get("/requests/mine")
def my_support_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return {
        "tickets": [
            journey_tickets.payload(row)
            for row in journey_tickets.mine(db, current_user)
        ]
    }


@admin.get("/requests")
def support_queue(
    status: str = "open",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    try:
        rows = journey_tickets.queue(
            db,
            getattr(current_user, "institution_id", None) or "default",
            status=status,
        )
    except journey_tickets.JourneyTicketError as exc:
        raise api_error(exc.status, exc.code, exc.message) from exc
    return {"tickets": [journey_tickets.payload(row) for row in rows]}


@admin.post("/requests/{ticket_id}/claim")
def claim_support_request(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    try:
        row = journey_tickets.claim(
            db,
            current_user,
            ticket_id,
            getattr(current_user, "institution_id", None) or "default",
        )
    except journey_tickets.JourneyTicketError as exc:
        raise api_error(exc.status, exc.code, exc.message) from exc
    return journey_tickets.payload(row)


@admin.post("/requests/{ticket_id}/resolve")
def resolve_support_request(
    ticket_id: int,
    payload: ResolveIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    try:
        row = journey_tickets.resolve(
            db,
            current_user,
            ticket_id,
            getattr(current_user, "institution_id", None) or "default",
            note=payload.note,
        )
    except journey_tickets.JourneyTicketError as exc:
        raise api_error(exc.status, exc.code, exc.message) from exc
    return journey_tickets.payload(row)
