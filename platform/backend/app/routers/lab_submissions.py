"""Learner evidence submissions for labs that assess the reasoning.

The automated ``test.steps`` check proves the sample is solvable. This router
collects the artifact a human grades (notebook, timeline, findings, detection
rule, ATT&CK mapping), so a valid flag and a complete assessment stay separate
outcomes.

Which sections are required comes from the lab's own ``lab.yaml``
(``evidence_required`` and ``analyst_finding_required``); no new lab schema
keys are introduced here. The ``labs`` table has no column for either field,
so the file is the only source until the sync job stores them.

The instructor queue and grading endpoints live on ``admin_router``. ``Lab``
has no tenant column, so grading scope derives from the course that assigns the
lab: a platform ``admin`` grades anything, an ``institution_admin`` grades
courses in their own institution, and an instructor grades only their own
courses.
"""

from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

import yaml
from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api_errors import api_error
from app.auth import get_current_active_user, get_current_reporting_user
from app.database import get_db
from app.models import (
    Course,
    CourseLabAssignment,
    Lab,
    LabSession,
    LabSubmission,
    User,
)
from app.routers.curriculum import _is_lab_visible, get_accessible_exclusive_lab_ids
from app.services.audit import AuditActions, log_admin_action
from app.services.evidence_adapters import record_submission_evidence

router = APIRouter()
admin_router = APIRouter()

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

# States the instructor queue shows. A draft is the learner's working copy, so
# it is neither listed nor gradeable.
_GRADABLE_STATUSES = ("submitted", "graded")

logger = logging.getLogger(__name__)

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

    # Assessments always require the analyst notebook, even when the lab.yaml
    # does not repeat the evidence requirement.
    from app.services.exam_mode import is_exam_lab

    if is_exam_lab(lab_slug):
        notebook_required = True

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


@lru_cache(maxsize=512)
def _lab_assessment_criteria(lab_slug: str) -> tuple[str, ...]:
    """Instructor rubric rows from the same lab.yaml the tester reads.

    ``assessment_criteria`` is authored as a list of plain statements in the
    lab files. The learner view only needs the same list so the exercise
    briefing and the grading queue describe one rubric, not two.
    """
    data = _load_lab_yaml(lab_slug)
    criteria = data.get("assessment_criteria") or []
    if not isinstance(criteria, list):
        criteria = [criteria]
    return tuple(str(item).strip() for item in criteria if str(item).strip())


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


class GradeIn(BaseModel):
    """Instructor grade. ``verdict_override`` corrects the learner's label."""

    score: int = Field(..., ge=0, le=100)
    feedback: str | None = Field(None, max_length=20000)
    verdict_override: str | None = Field(None, max_length=64)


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
    from app.services.attack_catalog import validate_attack_rows

    attack_rows = getattr(row, "attack_mapping_json", None)
    if isinstance(attack_rows, str):
        try:
            attack_rows = json.loads(attack_rows)
        except ValueError:
            attack_rows = []
    attack_errors = validate_attack_rows(
        attack_rows if isinstance(attack_rows, list) else []
    )
    if attack_errors:
        raise api_error(
            400,
            "submission_attack_mapping_invalid",
            " ".join(attack_errors[:4]),
        )


@router.get("/labs/attack-catalog")
async def get_attack_catalog(
    current_user: User = Depends(get_current_active_user),
):
    """MITRE ATT&CK Enterprise IDs and tactics for notebook validation."""
    from app.services.attack_catalog import catalog_payload

    return catalog_payload()


@router.get("/labs/{lab_id}/submission/requirements")
async def get_submission_requirements(
    lab_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """What the lab asks for, without creating the learner's draft row.

    The learner view calls this before rendering the form so a lab that only
    grades its flag does not show an empty notebook. It reads the same lab.yaml
    the submission object and the instructor queue use.
    """
    lab = _visible_lab(db, current_user, lab_id)
    notebook_required, sections, questions = _lab_requirements(lab.slug)
    return {
        "required_sections": list(sections),
        "notebook_required": notebook_required,
        "report_questions": list(questions),
        "assessment_criteria": list(_lab_assessment_criteria(lab.slug)),
    }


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


# ─── Instructor queue and grading ────────────────────────────────────────────


def _grades_lab(db: Session, user: User, lab_id: int) -> bool:
    """True when the caller may read and grade this lab's submissions.

    Course ownership is the authority because ``labs`` has no tenant column.
    Platform ``admin`` grades any submission; otherwise the lab must be
    assigned to a course the caller owns, or to a course in the caller's own
    institution for ``institution_admin``. This mirrors the answer-key reveal
    rule in ``routers/instructor.py`` and adds no new tenancy model.
    """
    if (getattr(user, "role", "") or "") == "admin":
        return True
    query = (
        db.query(CourseLabAssignment.id)
        .join(Course, Course.id == CourseLabAssignment.course_id)
        .filter(CourseLabAssignment.lab_id == lab_id)
    )
    if (getattr(user, "role", "") or "") == "institution_admin":
        query = query.filter(Course.institution_id == user.institution_id)
    else:
        query = query.filter(Course.instructor_id == user.id)
    return query.first() is not None


def _gradable_lab(db: Session, user: User, lab_id: int) -> Lab:
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if lab is None:
        raise api_error(404, "lab_not_found", "Exercise not found.")
    if not _grades_lab(db, user, lab_id):
        raise api_error(
            403,
            "submission_grading_denied",
            "You do not grade submissions for this exercise.",
        )
    return lab


def _grading_payload(lab: Lab, row: LabSubmission, learner: User | None) -> dict:
    payload = _payload(lab, row)
    payload.update(
        {
            "user_id": row.user_id,
            "username": learner.username if learner else None,
            "display_name": learner.display_name if learner else None,
        }
    )
    return payload


@admin_router.get("/labs/{lab_id}/submissions")
async def list_lab_submissions(
    lab_id: int,
    status: Literal["submitted", "graded"] | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_reporting_user),
):
    """Submitted and graded work for one lab the caller may grade.

    Drafts stay private to the learner. A caller without grading scope gets a
    403 rather than a filtered page, so the response never reveals how many
    submissions another instructor has.
    """
    lab = _gradable_lab(db, current_user, lab_id)
    statuses = (status,) if status else _GRADABLE_STATUSES

    rows = (
        db.query(LabSubmission, User)
        .join(User, User.id == LabSubmission.user_id)
        .filter(
            LabSubmission.lab_id == lab.id,
            LabSubmission.status.in_(statuses),
        )
        .order_by(LabSubmission.submitted_at.desc(), LabSubmission.id.desc())
        .all()
    )
    return {
        "lab": {
            "id": lab.id,
            "slug": lab.slug,
            "name": lab.name,
            # The instructor rubric, authored in lab.yaml as assessment_criteria.
            "assessment_criteria": _json_value(lab.assessment_criteria) or [],
        },
        "submissions": [
            _grading_payload(lab, row, learner) for row, learner in rows
        ],
    }


@admin_router.post("/submissions/{submission_id}/grade")
async def grade_submission(
    submission_id: int,
    payload: GradeIn,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_reporting_user),
):
    """Score a submitted attempt. A regrade updates the row and is audited."""
    row = db.query(LabSubmission).filter(LabSubmission.id == submission_id).first()
    if row is None:
        raise api_error(404, "submission_not_found", "No submission found.")
    # A caller who may not grade this lab gets the same 404 as a missing row, so
    # a submission id cannot be probed for existence.
    if not _grades_lab(db, current_user, row.lab_id):
        raise api_error(404, "submission_not_found", "No submission found.")
    lab = db.query(Lab).filter(Lab.id == row.lab_id).first()
    if row.status == "draft":
        raise api_error(
            409,
            "submission_not_submitted",
            "This submission is still a draft; the learner must submit it first.",
        )

    learner = db.query(User).filter(User.id == row.user_id).first()
    previous_score = row.score
    regrade = row.status == "graded"

    row.graded_by_id = current_user.id
    row.graded_at = _now()
    row.score = payload.score
    feedback = (payload.feedback or "").strip()
    row.feedback = feedback or None
    if payload.verdict_override is not None:
        row.verdict = payload.verdict_override.strip() or None
    row.status = "graded"
    db.commit()
    db.refresh(row)

    # Accepted reasoning work must reach the evidence portfolio. A failure here
    # cannot undo the grade; it is logged and the reviewer can regrade.
    if learner is not None and lab is not None:
        try:
            record_submission_evidence(db, learner, lab, row, current_user)
        except Exception:  # pragma: no cover - defensive adapter guard
            logger.exception("Submission evidence adapter failed for %s", row.id)
            db.rollback()

    # A grade is a judgment about a learner, so both the first mark and every
    # regrade leave a record of who changed it and from what.
    log_admin_action(
        action=AuditActions.SUBMISSION_GRADED,
        admin_user_id=current_user.id,
        admin_username=current_user.username,
        target_type="lab_submission",
        target_id=row.id,
        target_identifier=learner.username if learner else None,
        details={
            "lab_id": lab.id,
            "lab_slug": lab.slug,
            "learner_user_id": row.user_id,
            "score": payload.score,
            "previous_score": previous_score,
            "regrade": regrade,
            "verdict_override": payload.verdict_override,
        },
        ip_address=request.client.host if request.client else None,
    )
    return _grading_payload(lab, row, learner)
