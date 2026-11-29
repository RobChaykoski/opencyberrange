"""Per-course data contract and learner consent (Release 6.5).

A course publishes one contract version; a learner consents to that version and
chooses a data mode. The endpoints are deliberately small: read the contract,
publish a new version, read/choose/withdraw consent. Enforcement on evidence
reads and exports lands in the next slice.
"""

from __future__ import annotations

import json

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api_errors import api_error
from app.auth import get_current_active_user
from app.database import get_db
from app.models import Course, CourseEnrollment, CourseDataContract, User
from app.services.course_data_contract import (
    MODES,
    active_consent,
    current_contract,
    record_consent,
    withdraw_consent,
)

router = APIRouter()

STAFF_ROLES = {"instructor", "institution_admin", "admin"}


class ContractIn(BaseModel):
    version: str = Field(..., min_length=1, max_length=16)
    supported_modes: list[str] = Field(default_factory=lambda: ["A"])
    default_mode: str = "A"
    required_processing: list[str] = Field(
        default_factory=lambda: ["grading", "platform_security"]
    )
    optional_processing: list[str] = Field(default_factory=list)
    unsupported_consequences: dict[str, str] = Field(default_factory=dict)


class ConsentIn(BaseModel):
    contract_version: str = Field(..., min_length=1, max_length=16)
    mode: str = Field(..., min_length=1, max_length=1)
    purposes: dict[str, str] = Field(default_factory=dict)


class WithdrawIn(BaseModel):
    purpose: str | None = Field(None, max_length=32)


def validate_contract(payload: ContractIn) -> list[str]:
    errors: list[str] = []
    if not payload.supported_modes:
        errors.append("supported_modes cannot be empty")
    unknown = [mode for mode in payload.supported_modes if mode not in MODES]
    if unknown:
        errors.append(f"unknown mode(s): {', '.join(unknown)}")
    if payload.default_mode not in payload.supported_modes:
        errors.append("default_mode must be a supported mode")
    if not payload.required_processing:
        errors.append("required_processing cannot be empty")
    stray = [mode for mode in payload.unsupported_consequences if mode not in MODES]
    if stray:
        errors.append(f"unsupported_consequences names unknown mode(s): {', '.join(stray)}")
    return errors


def validate_consent(payload: ConsentIn, contract: CourseDataContract) -> list[str]:
    supported = json.loads(contract.supported_modes_json or "[]")
    errors: list[str] = []
    if payload.mode not in supported:
        errors.append(
            f"mode {payload.mode} is not supported by this course; "
            f"supported: {', '.join(supported) or 'none'}"
        )
    if not isinstance(payload.purposes, dict):
        errors.append("purposes must be an object")
    return errors


def _course(db: Session, course_id: int) -> Course:
    course = db.query(Course).filter(Course.id == course_id).first()
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    return course


def _staff(user: User, course: Course) -> bool:
    return user.role in STAFF_ROLES or course.instructor_id == user.id


def _enrolled(db: Session, course_id: int, user_id: int) -> bool:
    return (
        db.query(CourseEnrollment)
        .filter(
            CourseEnrollment.course_id == course_id,
            CourseEnrollment.user_id == user_id,
        )
        .first()
        is not None
    )


@router.get("/{course_id}/data-contract")
def get_data_contract(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    course = _course(db, course_id)
    if not _staff(current_user, course) and not _enrolled(
        db, course_id, current_user.id
    ):
        raise HTTPException(status_code=404, detail="Course not found")
    contract = current_contract(db, course_id)
    if contract is None:
        raise api_error(
            404,
            "course_data_contract_missing",
            "This course has not published a data contract yet.",
        )
    return {
        "id": contract.id,
        "course_id": contract.course_id,
        "version": contract.version,
        "supported_modes": json.loads(contract.supported_modes_json or "[]"),
        "default_mode": contract.default_mode,
        "required_processing": json.loads(contract.required_processing_json or "[]"),
        "optional_processing": json.loads(contract.optional_processing_json or "[]"),
        "unsupported_consequences": json.loads(
            contract.unsupported_consequences_json or "{}"
        ),
        "published_at": contract.published_at.isoformat()
        if contract.published_at
        else None,
    }


@router.post("/{course_id}/data-contract", status_code=201)
def publish_data_contract(
    course_id: int,
    payload: ContractIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    course = _course(db, course_id)
    if not _staff(current_user, course):
        raise HTTPException(status_code=403, detail="Only course staff may publish a contract")
    errors = validate_contract(payload)
    if errors:
        raise api_error(400, "course_data_contract_invalid", "; ".join(errors))
    existing = (
        db.query(CourseDataContract)
        .filter(
            CourseDataContract.course_id == course_id,
            CourseDataContract.version == payload.version,
        )
        .first()
    )
    if existing is not None:
        raise api_error(
            409,
            "course_data_contract_version_exists",
            "That contract version already exists; publish a new version.",
        )
    contract = CourseDataContract(
        institution_id=getattr(course, "institution_id", "default") or "default",
        course_id=course_id,
        version=payload.version,
        supported_modes_json=json.dumps(payload.supported_modes),
        default_mode=payload.default_mode,
        required_processing_json=json.dumps(payload.required_processing),
        optional_processing_json=json.dumps(payload.optional_processing),
        unsupported_consequences_json=json.dumps(payload.unsupported_consequences),
    )
    db.add(contract)
    db.commit()
    db.refresh(contract)
    return {"id": contract.id, "course_id": course_id, "version": contract.version}


@router.get("/{course_id}/consent")
def get_my_consent(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    course = _course(db, course_id)
    if not _enrolled(db, course_id, current_user.id) and not _staff(current_user, course):
        raise HTTPException(status_code=404, detail="Course not found")
    consent = active_consent(db, current_user.id, course_id)
    contract = current_contract(db, course_id)
    return {
        "course_id": course_id,
        "contract": {
            "version": contract.version if contract else None,
            "supported_modes": json.loads(contract.supported_modes_json or "[]")
            if contract
            else [],
            "default_mode": contract.default_mode if contract else "A",
        },
        "consent": {
            "contract_version": consent.contract_version,
            "mode": consent.mode,
            "purposes": json.loads(consent.purposes_json or "{}"),
            "granted_at": consent.granted_at.isoformat(),
            "withdrawn_at": consent.withdrawn_at.isoformat()
            if consent.withdrawn_at
            else None,
        }
        if consent
        else None,
    }


@router.put("/{course_id}/consent")
def put_my_consent(
    course_id: int,
    payload: ConsentIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not _enrolled(db, course_id, current_user.id):
        raise HTTPException(status_code=403, detail="Enrolment is required")
    contract = current_contract(db, course_id)
    if contract is None:
        raise api_error(
            409,
            "course_data_contract_missing",
            "This course has not published a data contract yet.",
        )
    if payload.contract_version != contract.version:
        raise api_error(
            409,
            "course_data_contract_version_changed",
            "The course contract has a newer version; review it before consenting.",
        )
    errors = validate_consent(payload, contract)
    if errors:
        raise api_error(400, "learner_consent_invalid", "; ".join(errors))
    consent = record_consent(
        db,
        learner_id=current_user.id,
        course_id=course_id,
        contract_version=payload.contract_version,
        mode=payload.mode,
        purposes=payload.purposes,
        institution_id=getattr(contract, "institution_id", "default") or "default",
    )
    db.commit()
    return {
        "course_id": course_id,
        "mode": consent.mode,
        "purposes": json.loads(consent.purposes_json or "{}"),
        "granted_at": consent.granted_at.isoformat(),
    }


@router.post("/{course_id}/consent/withdraw")
def withdraw_my_consent(
    course_id: int,
    payload: WithdrawIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    consent = active_consent(db, current_user.id, course_id)
    if consent is None:
        raise api_error(404, "learner_consent_missing", "No consent to withdraw.")
    event = withdraw_consent(db, consent, purpose=payload.purpose)
    db.commit()
    return {"course_id": course_id, "withdrawn": True, "event_id": event.id}
