"""Research requests and the local clean room (Release 6.6).

A request names its fields and exclusions; the institution approves it per
course, each learner approves themselves, and only then can a clean-room session
open. The local session is the default. Sharing to an external enclave is a
separate, explicit action that needs its own configuration.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api_errors import api_error
from app.auth import get_current_active_user
from app.database import get_db
from app.models import ResearchApproval, ResearchRequest, User
from app.services import cleanroom
from app.services.research_requests import (
    parse_list,
    validate_request,
)

router = APIRouter()

STAFF_ROLES = {"instructor", "institution_admin", "admin"}
DECISIONS = {"approved", "declined"}


class RequestIn(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    investigator_name: str = Field(..., min_length=1, max_length=120)
    investigator_institution: str | None = Field(None, max_length=160)
    purpose: str = Field(..., min_length=1, max_length=2000)
    ethics_reference: str = Field(..., min_length=1, max_length=80)
    courses: list[int] = Field(default_factory=list)
    data_fields: list[str] = Field(default_factory=list)
    excluded_fields: list[str] = Field(default_factory=list)
    deidentification: str | None = Field(None, max_length=2000)
    retention_months: int = Field(24, ge=1, le=120)
    access_model: str = Field("clean_room", max_length=32)
    publication: str | None = Field(None, max_length=2000)
    withdrawal: str | None = Field(None, max_length=2000)


class ApprovalIn(BaseModel):
    course_id: int = Field(..., ge=1)
    decision: str = Field(..., max_length=16)
    note: str | None = Field(None, max_length=500)


class OpenIn(BaseModel):
    ttl_hours: int | None = Field(None, ge=1, le=168)


def _staff(user: User) -> bool:
    return user.role in STAFF_ROLES


def _request(db: Session, request_id: int, user: User) -> ResearchRequest:
    row = db.query(ResearchRequest).filter(ResearchRequest.id == request_id).first()
    if row is None:
        raise api_error(404, "research_request_not_found", "No such research request.")
    if user.role != "admin" and row.institution_id != getattr(
        user, "institution_id", "default"
    ):
        raise api_error(404, "research_request_not_found", "No such research request.")
    return row


@router.post("/requests", status_code=201)
def create_request(
    payload: RequestIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not _staff(current_user):
        raise api_error(403, "research_staff_only", "Course staff only.")
    row = ResearchRequest(
        institution_id=getattr(current_user, "institution_id", "default") or "default",
        title=payload.title,
        investigator_name=payload.investigator_name,
        investigator_institution=payload.investigator_institution,
        purpose=payload.purpose,
        ethics_reference=payload.ethics_reference,
        courses_json=json.dumps(payload.courses),
        data_fields_json=json.dumps(payload.data_fields),
        excluded_fields_json=json.dumps(payload.excluded_fields),
        deidentification=payload.deidentification,
        retention_months=payload.retention_months,
        access_model=payload.access_model,
        publication=payload.publication,
        withdrawal=payload.withdrawal,
        status="pending",
        created_by_id=current_user.id,
    )
    errors = validate_request(row)
    if errors:
        raise api_error(400, "research_request_invalid", "; ".join(errors))
    db.add(row)
    db.commit()
    db.refresh(row)
    return {
        "id": row.id,
        "status": row.status,
        "fields": parse_list(row.data_fields_json),
        "courses": parse_list(row.courses_json),
    }


@router.get("/requests")
def list_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not _staff(current_user):
        raise api_error(403, "research_staff_only", "Course staff only.")
    query = db.query(ResearchRequest)
    if current_user.role != "admin":
        query = query.filter(
            ResearchRequest.institution_id
            == (getattr(current_user, "institution_id", "default") or "default")
        )
    rows = query.order_by(ResearchRequest.id.desc()).all()
    return {
        "requests": [
            {
                "id": row.id,
                "title": row.title,
                "status": row.status,
                "access_model": row.access_model,
                "courses": parse_list(row.courses_json),
            }
            for row in rows
        ]
    }


@router.post("/requests/{request_id}/approvals")
def decide_approval(
    request_id: int,
    payload: ApprovalIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if payload.decision not in DECISIONS:
        raise api_error(
            400, "research_approval_invalid", "decision must be approved or declined"
        )
    row = _request(db, request_id, current_user)
    courses = [int(item) for item in parse_list(row.courses_json)]
    if payload.course_id not in courses:
        raise api_error(
            400, "research_course_not_in_request", "That course is not in the request."
        )

    if _staff(current_user):
        actor_type, actor_id = "institution", current_user.id
    else:
        actor_type, actor_id = "learner", current_user.id

    approval = (
        db.query(ResearchApproval)
        .filter(
            ResearchApproval.request_id == row.id,
            ResearchApproval.course_id == payload.course_id,
            ResearchApproval.actor_type == actor_type,
            *(
                ()
                if actor_type == "institution"
                else (ResearchApproval.actor_id == actor_id,)
            ),
        )
        .first()
    )
    if approval is None:
        approval = ResearchApproval(
            institution_id=row.institution_id,
            request_id=row.id,
            course_id=payload.course_id,
            actor_type=actor_type,
            actor_id=actor_id,
            decision=payload.decision,
            note=payload.note,
        )
        db.add(approval)
    else:
        approval.decision = payload.decision
        approval.note = payload.note
        approval.decided_at = datetime.now(timezone.utc).replace(tzinfo=None)

    if actor_type == "institution":
        approved_courses = {
            item.course_id
            for item in db.query(ResearchApproval)
            .filter(
                ResearchApproval.request_id == row.id,
                ResearchApproval.actor_type == "institution",
                ResearchApproval.decision == "approved",
            )
            .all()
        }
        approved_courses.add(payload.course_id if payload.decision == "approved" else -1)
        if set(courses) <= approved_courses:
            row.status = "approved"
        elif row.status == "approved":
            row.status = "pending"

    db.commit()
    return {
        "request_id": row.id,
        "request_status": row.status,
        "course_id": payload.course_id,
        "actor_type": actor_type,
        "decision": payload.decision,
    }


@router.post("/requests/{request_id}/cleanroom", status_code=201)
def open_cleanroom(
    request_id: int,
    payload: OpenIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not _staff(current_user):
        raise api_error(403, "research_staff_only", "Course staff only.")
    row = _request(db, request_id, current_user)
    existing = cleanroom.active_session(db, row)
    if existing is not None:
        return cleanroom.payload(existing)
    try:
        session = cleanroom.open_local(
            db, row, current_user.id, ttl_hours=payload.ttl_hours
        )
    except cleanroom.CleanroomError as exc:
        raise api_error(exc.status, exc.code, exc.message) from exc
    db.commit()
    return cleanroom.payload(session)


@router.get("/requests/{request_id}/cleanroom")
def cleanroom_status(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not _staff(current_user):
        raise api_error(403, "research_staff_only", "Course staff only.")
    row = _request(db, request_id, current_user)
    session = cleanroom.active_session(db, row)
    db.commit()
    return {"session": cleanroom.payload(session) if session else None}


@router.post("/requests/{request_id}/cleanroom/share")
def share_cleanroom(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not _staff(current_user):
        raise api_error(403, "research_staff_only", "Course staff only.")
    row = _request(db, request_id, current_user)
    session = cleanroom.active_session(db, row)
    if session is None:
        raise api_error(
            409, "cleanroom_not_open", "Open a clean-room session before sharing."
        )
    try:
        cleanroom.share_external(db, session)
    except cleanroom.CleanroomError as exc:
        raise api_error(exc.status, exc.code, exc.message) from exc
    db.commit()
    return cleanroom.payload(session)


@router.post("/requests/{request_id}/cleanroom/close")
def close_cleanroom(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not _staff(current_user):
        raise api_error(403, "research_staff_only", "Course staff only.")
    row = _request(db, request_id, current_user)
    session = cleanroom.active_session(db, row)
    if session is None:
        raise api_error(409, "cleanroom_not_open", "No clean-room session is open.")
    cleanroom.close(db, session)
    db.commit()
    return cleanroom.payload(session)
