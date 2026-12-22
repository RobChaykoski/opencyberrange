"""External learning opportunities and learner-supplied credentials.

The catalogue is curated reference data. Learners may record credentials they
earned outside the platform; these are self-reported supporting signals mapped
to career families and competencies, never verified platform evidence.
"""

from __future__ import annotations

from datetime import date
from typing import Optional
from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session

from app.auth import enforce_not_impersonating, get_current_active_user
from app.database import get_db
from app.models import ExternalCredential, User
from app.ratelimit import create_limiter
from app.services.learning_opportunities import (
    CREDENTIAL_TYPES,
    catalogue,
    credential_payload,
    credentials_for_user,
    mapping_for_credential,
)

router = APIRouter(dependencies=[Depends(enforce_not_impersonating)])
limiter = create_limiter()


def _clean_text(value: str | None, limit: int) -> str | None:
    if value is None:
        return None
    text = " ".join(str(value).strip().split())
    if len(text) > limit:
        raise ValueError(f"Must be at most {limit} characters")
    return text or None


def _clean_url(value: str | None) -> str | None:
    text = _clean_text(value, 500)
    if not text:
        return None
    parsed = urlsplit(text)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Enter an http or https URL")
    return text


class ExternalCredentialRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=160)
    issuer: str = Field(..., min_length=1, max_length=160)
    credential_type: str = Field(default="course", max_length=32)
    opportunity_id: Optional[str] = Field(default=None, max_length=80)
    subject: Optional[str] = Field(default=None, max_length=64)
    credential_id: Optional[str] = Field(default=None, max_length=160)
    credential_url: Optional[str] = Field(default=None, max_length=500)
    earned_at: Optional[date] = None
    expires_at: Optional[date] = None
    notes: Optional[str] = Field(default=None, max_length=2000)

    @field_validator("title", "issuer")
    @classmethod
    def _required_text(cls, value: str) -> str:
        cleaned = " ".join(str(value).strip().split())
        if not cleaned:
            raise ValueError("This field is required")
        return cleaned

    @field_validator("credential_type")
    @classmethod
    def _known_type(cls, value: str) -> str:
        cleaned = str(value or "course").strip().lower()
        if cleaned not in CREDENTIAL_TYPES:
            raise ValueError("Unknown credential type")
        return cleaned

    @field_validator("credential_url")
    @classmethod
    def _url(cls, value: str | None) -> str | None:
        return _clean_url(value)

    @field_validator("credential_id", "opportunity_id", "subject")
    @classmethod
    def _optional_text(cls, value: str | None) -> str | None:
        return _clean_text(value, 160)


def _validate_mapping(payload: ExternalCredentialRequest) -> dict:
    try:
        return mapping_for_credential(
            opportunity_id=payload.opportunity_id or None,
            subject=payload.subject or None,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


def _apply_payload(row: ExternalCredential, payload: ExternalCredentialRequest) -> ExternalCredential:
    if payload.expires_at and payload.earned_at and payload.expires_at < payload.earned_at:
        raise HTTPException(status_code=422, detail="Expiry date cannot precede the earned date")
    mapping = _validate_mapping(payload)
    row.title = payload.title
    row.issuer = payload.issuer
    row.credential_type = payload.credential_type
    row.opportunity_id = payload.opportunity_id or None
    row.subject = payload.subject or mapping.get("subject")
    row.credential_id = payload.credential_id
    row.credential_url = payload.credential_url
    row.earned_at = payload.earned_at
    row.expires_at = payload.expires_at
    row.notes = payload.notes
    return row


@router.get("/learning-opportunities", summary="Curated external learning opportunities")
def get_learning_opportunities(
    current_user: User = Depends(get_current_active_user),
):
    """Return the curated opportunities and starter-lab reference register."""
    return JSONResponse(
        content=catalogue(),
        headers={"Cache-Control": "no-store"},
    )


@router.get("/external-credentials", summary="Learner's external credentials")
@limiter.limit("60/minute")
def list_external_credentials(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Return only the signed-in learner's self-reported external credentials."""
    return JSONResponse(
        content={
            "credentials": credentials_for_user(db, current_user.id),
            "credential_types": list(CREDENTIAL_TYPES),
        },
        headers={"Cache-Control": "no-store"},
    )


@router.post("/external-credentials", status_code=201, summary="Record an external credential")
@limiter.limit("30/minute")
def create_external_credential(
    request: Request,
    payload: ExternalCredentialRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    row = _apply_payload(ExternalCredential(user_id=current_user.id), payload)
    db.add(row)
    db.commit()
    db.refresh(row)
    return JSONResponse(
        content=credential_payload(row),
        status_code=201,
        headers={"Cache-Control": "no-store"},
    )


def _owned_credential(db: Session, current_user: User, credential_id: int) -> ExternalCredential:
    row = (
        db.query(ExternalCredential)
        .filter(
            ExternalCredential.id == credential_id,
            ExternalCredential.user_id == current_user.id,
        )
        .first()
    )
    if row is None:
        raise HTTPException(status_code=404, detail="External credential not found")
    return row


@router.put("/external-credentials/{credential_id}", summary="Update an external credential")
@limiter.limit("30/minute")
def update_external_credential(
    request: Request,
    credential_id: int,
    payload: ExternalCredentialRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    row = _owned_credential(db, current_user, credential_id)
    _apply_payload(row, payload)
    db.commit()
    db.refresh(row)
    return JSONResponse(content=credential_payload(row), headers={"Cache-Control": "no-store"})


@router.delete("/external-credentials/{credential_id}", status_code=204, summary="Delete an external credential")
@limiter.limit("30/minute")
def delete_external_credential(
    request: Request,
    credential_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    row = _owned_credential(db, current_user, credential_id)
    db.delete(row)
    db.commit()
    # 204 responses must not carry a body or JSONResponse's "null" payload
    # makes uvicorn raise "Response content longer than Content-Length".
    return Response(status_code=204)
