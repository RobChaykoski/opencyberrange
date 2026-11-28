"""Learner evidence submissions for labs that assess the reasoning.

The automated ``test.steps`` check proves the sample is solvable. This router
collects the artifact a human grades (notebook, timeline, findings, detection
rule, ATT&CK mapping), so a valid flag and a complete assessment stay separate
outcomes.

Which sections are required comes from the lab's own ``lab.yaml``
(``evidence_required`` and ``analyst_finding_required``); no new lab schema
keys are introduced here. The ``labs`` table has no column for either field,
so the file is the only source until the sync job stores them.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

import yaml
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api_errors import api_error
from app.auth import get_current_active_user
from app.database import get_db
from app.models import Lab, LabSession, LabSubmission, User
from app.routers.curriculum import _is_lab_visible, get_accessible_exclusive_lab_ids

router = APIRouter()

# API field name -> ORM column. The JSON columns stay canonical JSON text.
_COLUMNS = {
    "notebook": "notebook_json",
    "timeline": "timeline_json",
    "findings": "findings_json",
    "detection_text": "detection_text",
    "attack_mapping": "attack_mapping_json",
}
_JSON_FIELDS = ("notebook", "timeline", "findings", "attack_mapping")
_CONTENT_FIELDS = tuple(_COLUMNS)

# lab.yaml ``evidence_required`` values -> the submission field they gate.
# These are the section names in docs/LAB-SUBMISSION-OBJECT.md. Anything else
# in the list (notably ``flag``, the solvability check) is ignored here.
_EVIDENCE_SECTIONS = {
    "artifact": "notebook",
    "interpretation": "notebook",
    "report": "notebook",
    "timeline": "timeline",
    "detection_rule": "detection_text",
    "attack_mapping": "attack_mapping",
}


def _now() -> datetime:
    # Columns are naive UTC timestamps, matching the rest of the schema.
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _labs_dir() -> Path:
    """Resolve the labs tree the same way the exercise tester does.

    ``LABS_DIR`` is the read-only mount in deployment; the repo-relative
    fallback keeps the tester and this router working in development.
    """
    labs_dir = Path(os.environ.get("LABS_DIR", "/labs"))
    if not labs_dir.exists():
        labs_dir = Path(__file__).resolve().parents[3] / "labs"
    return labs_dir


def _load_lab_yaml(lab_slug: str) -> dict:
    """Read the lab's lab.yaml, with the exercise tester's error contract.

    Returns {} on a missing, unreadable, or unparseable file so one bad
    lab.yaml cannot fail the submission API.
    """
    for candidate in _labs_dir().rglob(f"{lab_slug}/lab.yaml"):
        try:
            data = yaml.safe_load(candidate.read_text(encoding="utf-8")) or {}
        except (OSError, yaml.YAMLError):
            continue
        return data if isinstance(data, dict) else {}
    return {}


@lru_cache(maxsize=512)
def _lab_requirements(lab_slug: str) -> tuple[bool, tuple[str, ...], tuple[str, ...]]:
    """Return (notebook_required, required_sections, report_questions)."""
    data = _load_lab_yaml(lab_slug)
    if not data:
        # No readable lab.yaml. Fall back to the notebook so a submitted
        # attempt cannot be empty; a lab that opts in always defines it.
        return True, ("notebook",), ()

    declared = data.get("evidence_required") or []
    if isinstance(declared, str):
        declared = [declared]
    sections: list[str] = []
    for item in declared:
        section = _EVIDENCE_SECTIONS.get(str(item).strip().lower())
        if section and section not in sections:
            sections.append(section)

    notebook_required = bool(data.get("analyst_finding_required")) or "notebook" in sections
    if notebook_required and "notebook" not in sections:
        sections.insert(0, "notebook")

    questions = data.get("report_questions") or []
    if not isinstance(questions, list):
        questions = []
    return (
        notebook_required,
        tuple(sections),
        tuple(str(question) for question in questions),
    )


def _json_text(value: Any, field: str) -> str | None:
    """Store a JSON-capable field as canonical text.

    Accepts either a JSON value from the client or an already-serialized
    string (the columns are text) and rejects a malformed string with 400.
    """
    if value is None:
        return None
    if isinstance(value, str):
        if not value.strip():
            return None
        try:
            json.loads(value)
        except ValueError:
            raise api_error(
                400, "submission_json_invalid", f"{field} must be valid JSON."
            ) from None
        return value
    try:
        return json.dumps(value)
    except (TypeError, ValueError):
        raise api_error(
            400, "submission_json_invalid", f"{field} must be valid JSON."
        ) from None


def _json_value(text: str | None) -> Any:
    """Parse a stored JSON column, never raising on legacy/corrupt text."""
    if not text:
        return None
    try:
        return json.loads(text)
    except ValueError:
        return text


def _filled(text: str | None) -> bool:
    return bool(text and text.strip() not in ("", "null", "{}", "[]"))


class SubmissionIn(BaseModel):
    """Draft payload. Omitted fields are left untouched on update."""

    verdict: str | None = Field(None, max_length=64)
    confidence: Literal["low", "medium", "high"] | None = None
    session_id: int | None = Field(None, ge=1)
    notebook: Any | None = None
    timeline: Any | None = None
    findings: Any | None = None
    detection_text: str | None = Field(None, max_length=20000)
    attack_mapping: Any | None = None


def _visible_lab(db: Session, user: User, lab_id: int) -> Lab:
    """Resolve a lab the caller may work on.

    The Lab model has no tenant column, so isolation is the existing lab
    visibility rule (active plus public, or assigned to one of the caller's
    courses). The submission row itself is always scoped to ``user.id``, so a
    learner can never read another learner's artifact.
    """
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if lab is None:
        raise api_error(404, "lab_not_found", "Exercise not found.")
    accessible = get_accessible_exclusive_lab_ids(db, user.id)
    if not _is_lab_visible(lab, user, accessible, course_context=True):
        raise api_error(403, "lab_not_available", "Exercise is not available.")
    return lab


def _my_submission(db: Session, user: User, lab: Lab) -> LabSubmission | None:
    return (
        db.query(LabSubmission)
        .filter(LabSubmission.user_id == user.id, LabSubmission.lab_id == lab.id)
        .first()
    )


def _payload(lab: Lab, row: LabSubmission) -> dict:
    notebook_required, sections, questions = _lab_requirements(lab.slug)
    payload = {
        "id": row.id,
        "lab_id": row.lab_id,
        "session_id": row.session_id,
        "status": row.status,
        "verdict": row.verdict,
        "confidence": row.confidence,
        "detection_text": row.detection_text,
        "attempt_count": row.attempt_count,
        "submitted_at": row.submitted_at,
        "graded_at": row.graded_at,
        "score": row.score,
        "feedback": row.feedback,
        "required_sections": list(sections),
        "notebook_required": notebook_required,
        "report_questions": list(questions),
    }
    for field in _JSON_FIELDS:
        payload[field] = _json_value(getattr(row, _COLUMNS[field]))
    return payload


def _check_session(db: Session, user: User, lab: Lab, session_id: int | None) -> None:
    if session_id is None:
        return
    session = db.query(LabSession).filter(LabSession.id == session_id).first()
    if session is None or session.user_id != user.id or session.lab_id != lab.id:
        raise api_error(
            400,
            "submission_session_invalid",
            "session_id must be one of your runs of this exercise.",
        )


def _validate_for_submit(lab: Lab, row: LabSubmission) -> None:
    _notebook_required, sections, _questions = _lab_requirements(lab.slug)
    missing = [name for name in sections if not _filled(getattr(row, _COLUMNS[name]))]
    if missing:
        raise api_error(
            400,
            "submission_incomplete",
            "Required sections are empty: " + ", ".join(missing),
        )
    if not any(_filled(getattr(row, _COLUMNS[name])) for name in _CONTENT_FIELDS):
        raise api_error(
            400,
            "submission_empty",
            "A submission needs at least one of: " + ", ".join(_CONTENT_FIELDS),
        )


@router.get("/labs/{lab_id}/submission")
async def get_my_submission(
    lab_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """The caller's draft or result for this exercise."""
    lab = _visible_lab(db, current_user, lab_id)
    row = _my_submission(db, current_user, lab)
    if row is None:
        raise api_error(404, "submission_not_found", "No submission found.")
    return _payload(lab, row)


@router.put("/labs/{lab_id}/submission")
async def save_my_submission(
    lab_id: int,
    payload: SubmissionIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Create or update the caller's draft. A graded row is immutable."""
    lab = _visible_lab(db, current_user, lab_id)
    row = _my_submission(db, current_user, lab)
    if row is not None and row.status == "graded":
        raise api_error(
            409, "submission_graded", "This submission is graded and cannot be edited."
        )

    _check_session(db, current_user, lab, payload.session_id)

    values = payload.model_dump(exclude_unset=True)
    if row is None:
        row = LabSubmission(user_id=current_user.id, lab_id=lab.id, status="draft")
        db.add(row)

    if "verdict" in values:
        row.verdict = (values["verdict"] or "").strip() or None
    if "confidence" in values:
        row.confidence = values["confidence"]
    if "session_id" in values:
        row.session_id = values["session_id"]
    if "detection_text" in values:
        text = (values["detection_text"] or "").strip()
        row.detection_text = text or None
    for field in _JSON_FIELDS:
        if field in values:
            setattr(row, _COLUMNS[field], _json_text(values[field], field))

    # Editing after a submit starts the next attempt; the submit endpoint is
    # what increments attempt_count.
    if row.status == "submitted":
        row.status = "draft"

    db.commit()
    db.refresh(row)
    return _payload(lab, row)


@router.post("/labs/{lab_id}/submission/submit")
async def submit_my_submission(
    lab_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Validate the required sections and mark the submission as submitted."""
    lab = _visible_lab(db, current_user, lab_id)
    row = _my_submission(db, current_user, lab)
    if row is None:
        raise api_error(404, "submission_not_found", "No submission found.")
    if row.status == "graded":
        raise api_error(
            409, "submission_graded", "This submission is graded and cannot be resubmitted."
        )

    _validate_for_submit(lab, row)

    row.status = "submitted"
    row.submitted_at = _now()
    row.attempt_count = (row.attempt_count or 0) + 1
    db.commit()
    db.refresh(row)
    return _payload(lab, row)
