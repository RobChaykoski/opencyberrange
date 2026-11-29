"""Research request rules and clean-room eligibility (Release 6.5).

A dataset is allowed only when the institution approves the request for the
course and every included learner approves individually. The request itself
names the fields and exclusions; the export copies nothing else.
"""

from __future__ import annotations

import json

from sqlalchemy.orm import Session

from app.models import ResearchApproval, ResearchRequest

ACCESS_MODELS = frozenset({"clean_room", "deidentified_extract"})
DECISIONS = frozenset({"pending", "approved", "declined"})


def parse_list(value) -> list[str]:
    if isinstance(value, list):
        return [str(item) for item in value]
    try:
        parsed = json.loads(value or "[]")
    except (TypeError, ValueError):
        return []
    return [str(item) for item in parsed] if isinstance(parsed, list) else []


def approved_fields(request: ResearchRequest) -> list[str]:
    """The fields the request may copy: data fields minus exclusions."""
    fields = parse_list(request.data_fields_json)
    excluded = set(parse_list(request.excluded_fields_json))
    return [field for field in fields if field not in excluded]


def validate_request(request: ResearchRequest) -> list[str]:
    errors: list[str] = []
    fields = parse_list(request.data_fields_json)
    excluded = parse_list(request.excluded_fields_json)
    courses = parse_list(request.courses_json)
    if not fields:
        errors.append("data_fields cannot be empty")
    overlap = sorted(set(fields) & set(excluded))
    if overlap:
        errors.append(f"fields cannot be both included and excluded: {', '.join(overlap)}")
    if not courses:
        errors.append("a research request must name at least one course")
    if request.access_model not in ACCESS_MODELS:
        errors.append(f"unknown access_model: {request.access_model}")
    if request.retention_months is None or int(request.retention_months) <= 0:
        errors.append("retention_months must be positive")
    if not str(request.ethics_reference or "").strip():
        errors.append("ethics_reference is required")
    return errors


def institution_approved(db: Session, request_id: int, course_id: int) -> bool:
    return (
        db.query(ResearchApproval)
        .filter(
            ResearchApproval.request_id == request_id,
            ResearchApproval.course_id == course_id,
            ResearchApproval.actor_type == "institution",
            ResearchApproval.decision == "approved",
        )
        .first()
        is not None
    )


def learner_approved(
    db: Session, request_id: int, course_id: int, learner_id: int
) -> bool:
    return (
        db.query(ResearchApproval)
        .filter(
            ResearchApproval.request_id == request_id,
            ResearchApproval.course_id == course_id,
            ResearchApproval.actor_type == "learner",
            ResearchApproval.actor_id == learner_id,
            ResearchApproval.decision == "approved",
        )
        .first()
        is not None
    )


def dataset_allowed(
    db: Session,
    request: ResearchRequest,
    course_id: int,
    learner_ids: list[int],
) -> bool:
    """The institution approved the course and every learner approved."""
    if not institution_approved(db, request.id, course_id):
        return False
    return all(
        learner_approved(db, request.id, course_id, learner_id)
        for learner_id in learner_ids
    )
