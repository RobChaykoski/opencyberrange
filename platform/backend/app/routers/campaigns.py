"""Campaign endpoints for connected journeys (Release 7.2).

A learner starts one run of a campaign, accepts artifacts as labs are completed,
and reads back the state those labs left behind. Unlock checks answer *why* a
lab is closed, which is the point of the whole exercise.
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
from app.models import CampaignArtifact, CampaignInstance, CampaignQuestion, Lab, User
from app.models import EvidenceRecord
from app.services import campaigns as campaign_catalogue
from app.services.campaign_state import (
    accept_artifact,
    active_instance,
    evaluate_unlocks,
    open_question,
    resolve_question,
    set_state,
    start_instance,
    state_map,
)

router = APIRouter()

STAFF_ROLES = {"instructor", "institution_admin", "admin"}
ARTIFACT_STATUSES = {"submitted", "accepted", "rejected"}


class ArtifactIn(BaseModel):
    artifact_type: str = Field(..., min_length=1, max_length=64)
    competency: str | None = Field(None, max_length=32)
    source_lab: str | None = Field(None, min_length=1, max_length=150)
    evidence_id: int | None = None
    payload: dict = Field(default_factory=dict)


class StateIn(BaseModel):
    entity: str = Field(..., min_length=1, max_length=32)
    field: str = Field(..., min_length=1, max_length=64)
    value: str | None = Field(None, max_length=255)


class QuestionIn(BaseModel):
    question: str = Field(..., min_length=1, max_length=500)
    created_by_lab: str | None = Field(None, max_length=150)
    resolution_lab: str | None = Field(None, max_length=150)
    required_evidence: list[str] = Field(default_factory=list)


class ResolveIn(BaseModel):
    status: str = Field("resolved", max_length=16)


def validate_artifact(payload: ArtifactIn) -> list[str]:
    """Registry checks that do not touch the database."""
    errors: list[str] = []
    if payload.artifact_type not in campaign_catalogue.artifact_types():
        errors.append(f"unknown artifact type: {payload.artifact_type}")
    if payload.competency and payload.competency not in campaign_catalogue.competency_ids():
        errors.append(f"unknown competency: {payload.competency}")
    if len(json.dumps(payload.payload, sort_keys=True)) > 8000:
        errors.append("payload is larger than 8000 bytes; link evidence instead")
    return errors


def validate_state(payload: StateIn) -> list[str]:
    entities = campaign_catalogue.registry().get("state_entities") or {}
    fields = entities.get(payload.entity)
    if fields is None:
        return [f"unknown state entity: {payload.entity}"]
    if payload.field not in [str(item) for item in fields]:
        return [f"unknown field '{payload.field}' for entity '{payload.entity}'"]
    return []


def _campaign(campaign_id: str) -> dict:
    found = campaign_catalogue.campaign(campaign_id)
    if found is None:
        raise api_error(
            404,
            "campaign_not_found",
            f"No campaign named '{campaign_id}' is published.",
        )
    return found


def _campaign_labs(found: dict) -> dict[str, dict]:
    labs: dict[str, dict] = {}
    for stage in found.get("stages") or []:
        for slug in stage.get("labs") or []:
            labs[str(slug)] = stage
    return labs


def _staff(user: User) -> bool:
    return user.role in STAFF_ROLES


def _instance(
    db: Session, campaign_id: str, learner_id: int, *, required: bool = True
) -> CampaignInstance | None:
    instance = active_instance(db, learner_id, campaign_id)
    if instance is None and required:
        raise api_error(
            404,
            "campaign_not_started",
            "Start the campaign before recording progress.",
        )
    return instance


def _accepted(db: Session, instance: CampaignInstance) -> tuple[set[str], set[str]]:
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


def instance_payload(db: Session, instance: CampaignInstance) -> dict:
    artifacts = (
        db.query(CampaignArtifact)
        .filter(CampaignArtifact.instance_id == instance.id)
        .order_by(CampaignArtifact.id)
        .all()
    )
    questions = (
        db.query(CampaignQuestion)
        .filter(CampaignQuestion.instance_id == instance.id)
        .order_by(CampaignQuestion.id)
        .all()
    )
    return {
        "id": instance.id,
        "campaign_id": instance.campaign_id,
        "status": instance.status,
        "current_stage": instance.current_stage,
        "started_at": instance.started_at.isoformat() if instance.started_at else None,
        "completed_at": instance.completed_at.isoformat()
        if instance.completed_at
        else None,
        "state": state_map(db, instance),
        "artifacts": [
            {
                "id": row.id,
                "artifact_type": row.artifact_type,
                "competency": row.competency,
                "status": row.status,
                "source_lab_id": row.source_lab_id,
                "evidence_id": row.evidence_id,
                "accepted_at": row.accepted_at.isoformat()
                if row.accepted_at
                else None,
            }
            for row in artifacts
        ],
        "questions": [
            {
                "id": row.id,
                "question": row.question,
                "status": row.status,
                "required_evidence": json.loads(row.required_evidence_json or "[]"),
                "resolution_lab_id": row.resolution_lab_id,
                "resolved_at": row.resolved_at.isoformat()
                if row.resolved_at
                else None,
            }
            for row in questions
        ],
    }


@router.get("")
def list_campaigns(current_user: User = Depends(get_current_active_user)):
    """The campaign catalogue, with each stage and its labs."""
    return {
        "campaigns": [
            {
                "id": found.get("id"),
                "title": found.get("title"),
                "version": found.get("version"),
                "stages": [
                    {
                        "id": stage.get("id"),
                        "title": stage.get("title"),
                        "labs": stage.get("labs") or [],
                    }
                    for stage in found.get("stages") or []
                ],
                "completion": found.get("completion") or {},
                "persistent_state": found.get("persistent_state") or [],
            }
            for found in campaign_catalogue.campaigns().values()
        ]
    }


@router.get("/{campaign_id}")
def get_campaign(
    campaign_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    found = _campaign(campaign_id)
    instance = active_instance(db, current_user.id, campaign_id)
    if instance is not None:
        artifact_types, competencies = _accepted(db, instance)
    else:
        artifact_types, competencies = set(), set()
    return {
        "campaign": {
            "id": found.get("id"),
            "title": found.get("title"),
            "version": found.get("version"),
            "stages": found.get("stages") or [],
            "completion": found.get("completion") or {},
            "persistent_state": found.get("persistent_state") or [],
        },
        "instance": instance_payload(db, instance) if instance else None,
        "labs": campaign_catalogue.lab_rows(found, artifact_types, competencies),
    }


@router.post("/{campaign_id}/start", status_code=201)
def start_campaign(
    campaign_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    found = _campaign(campaign_id)
    first_stage = (found.get("stages") or [{}])[0].get("id")
    instance = start_instance(
        db,
        learner_id=current_user.id,
        campaign_id=campaign_id,
        institution_id=getattr(current_user, "institution_id", "default") or "default",
        current_stage=first_stage,
    )
    db.commit()
    db.refresh(instance)
    return instance_payload(db, instance)


@router.get("/{campaign_id}/instance")
def get_instance(
    campaign_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    _campaign(campaign_id)
    instance = _instance(db, campaign_id, current_user.id)
    return instance_payload(db, instance)


@router.post("/{campaign_id}/artifacts", status_code=201)
def record_artifact(
    campaign_id: str,
    payload: ArtifactIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    found = _campaign(campaign_id)
    instance = _instance(db, campaign_id, current_user.id)
    errors = validate_artifact(payload)
    if errors:
        raise api_error(400, "campaign_artifact_invalid", "; ".join(errors))

    lab_id = None
    if payload.source_lab:
        if payload.source_lab not in _campaign_labs(found):
            raise api_error(
                400,
                "campaign_lab_not_in_campaign",
                f"'{payload.source_lab}' is not a lab in this campaign.",
            )
        lab = db.query(Lab).filter(Lab.slug == payload.source_lab).first()
        if lab is None:
            raise api_error(404, "lab_not_found", "That lab does not exist.")
        lab_id = lab.id

    if payload.evidence_id is not None:
        evidence = (
            db.query(EvidenceRecord)
            .filter(EvidenceRecord.id == payload.evidence_id)
            .first()
        )
        if evidence is None or evidence.learner_id != current_user.id:
            raise api_error(
                404,
                "evidence_not_found",
                "No such evidence record for this learner.",
            )

    artifact = accept_artifact(
        db,
        instance,
        artifact_type=payload.artifact_type,
        competency=payload.competency,
        evidence_id=payload.evidence_id,
        source_lab_id=lab_id,
        payload=payload.payload,
    )
    db.commit()
    return {
        "id": artifact.id,
        "artifact_type": artifact.artifact_type,
        "competency": artifact.competency,
        "status": artifact.status,
    }


@router.put("/{campaign_id}/state")
def put_state(
    campaign_id: str,
    payload: StateIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    _campaign(campaign_id)
    instance = _instance(db, campaign_id, current_user.id)
    errors = validate_state(payload)
    if errors:
        raise api_error(400, "campaign_state_invalid", "; ".join(errors))
    row = set_state(
        db,
        instance,
        entity=payload.entity,
        field=payload.field,
        value=payload.value,
    )
    db.commit()
    return {
        "entity": row.entity,
        "field": row.field,
        "value": row.value,
        "updated_at": row.updated_at.isoformat() if row.updated_at else None,
    }


@router.post("/{campaign_id}/questions", status_code=201)
def create_question(
    campaign_id: str,
    payload: QuestionIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    found = _campaign(campaign_id)
    instance = _instance(db, campaign_id, current_user.id)
    known = _campaign_labs(found)
    ids: dict[str, int] = {}
    for slug in {payload.created_by_lab, payload.resolution_lab}:
        if not slug:
            continue
        if slug not in known:
            raise api_error(
                400,
                "campaign_lab_not_in_campaign",
                f"'{slug}' is not a lab in this campaign.",
            )
        lab = db.query(Lab).filter(Lab.slug == slug).first()
        if lab is None:
            raise api_error(404, "lab_not_found", "That lab does not exist.")
        ids[slug] = lab.id

    unknown = [
        item
        for item in payload.required_evidence
        if item not in campaign_catalogue.artifact_types()
    ]
    if unknown:
        raise api_error(
            400,
            "campaign_artifact_invalid",
            f"unknown artifact type(s): {', '.join(unknown)}",
        )

    row = open_question(
        db,
        instance,
        question=payload.question,
        created_by_lab_id=ids.get(payload.created_by_lab or ""),
        resolution_lab_id=ids.get(payload.resolution_lab or ""),
        required_evidence=payload.required_evidence,
    )
    db.commit()
    return {"id": row.id, "question": row.question, "status": row.status}


@router.post("/{campaign_id}/questions/{question_id}/resolve")
def resolve_campaign_question(
    campaign_id: str,
    question_id: int,
    payload: ResolveIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if payload.status not in {"resolved", "abandoned"}:
        raise api_error(
            400, "campaign_question_invalid", "status must be resolved or abandoned"
        )
    instance = _instance(db, campaign_id, current_user.id)
    row = (
        db.query(CampaignQuestion)
        .filter(
            CampaignQuestion.id == question_id,
            CampaignQuestion.instance_id == instance.id,
        )
        .first()
    )
    if row is None:
        raise api_error(404, "campaign_question_not_found", "No such question.")
    if row.status != "open":
        raise api_error(409, "campaign_question_closed", "That question is already closed.")
    resolve_question(db, row, status=payload.status)
    db.commit()
    return {"id": row.id, "status": row.status}


@router.get("/{campaign_id}/labs/{slug}/access")
def lab_access(
    campaign_id: str,
    slug: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Whether the learner may enter a lab, and every condition still missing."""
    found = _campaign(campaign_id)
    stages = _campaign_labs(found)
    if slug not in stages:
        raise api_error(
            404,
            "campaign_lab_not_found",
            f"'{slug}' is not part of this campaign.",
        )
    instance = active_instance(db, current_user.id, campaign_id)
    journey = campaign_catalogue.lab_journey(slug) or {}
    if instance is None:
        return {
            "lab": slug,
            "stage": stages[slug].get("id"),
            "allowed": False,
            "missing": ["start the campaign"],
        }
    artifact_types, competencies = _accepted(db, instance)
    allowed, reasons = evaluate_unlocks(journey, artifact_types, competencies)
    return {
        "lab": slug,
        "stage": stages[slug].get("id"),
        "allowed": allowed,
        "missing": reasons,
    }


@router.post("/{campaign_id}/complete")
def complete_campaign(
    campaign_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    found = _campaign(campaign_id)
    instance = _instance(db, campaign_id, current_user.id)
    required = {
        str(item)
        for item in (found.get("completion") or {}).get("required_competencies") or []
    }
    _, competencies = _accepted(db, instance)
    missing = sorted(required - competencies)
    if missing:
        raise api_error(
            409,
            "campaign_incomplete",
            "Missing demonstrated competencies: " + ", ".join(missing),
        )
    instance.status = "completed"
    instance.completed_at = datetime.now(timezone.utc).replace(tzinfo=None)
    db.commit()
    return {"id": instance.id, "status": instance.status}


@router.get("/{campaign_id}/cohort")
def campaign_cohort(
    campaign_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Instructor view: one row per learner run, no lab-level surveillance."""
    _campaign(campaign_id)
    if not _staff(current_user):
        raise api_error(403, "campaign_staff_only", "Course staff only.")
    query = db.query(CampaignInstance).filter(
        CampaignInstance.campaign_id == campaign_id
    )
    institution = getattr(current_user, "institution_id", None)
    if institution:
        query = query.filter(CampaignInstance.institution_id == institution)
    rows = query.order_by(CampaignInstance.id).all()
    return {
        "campaign_id": campaign_id,
        "instances": [
            {
                "id": row.id,
                "learner_id": row.learner_id,
                "status": row.status,
                "current_stage": row.current_stage,
                "artifacts": db.query(CampaignArtifact)
                .filter(CampaignArtifact.instance_id == row.id)
                .count(),
                "open_questions": db.query(CampaignQuestion)
                .filter(
                    CampaignQuestion.instance_id == row.id,
                    CampaignQuestion.status == "open",
                )
                .count(),
            }
            for row in rows
        ],
    }
