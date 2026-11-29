"""Lab issue reporting endpoints (Release 5.63.2)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api_errors import api_error
from app.auth import get_current_active_user
from app.database import get_db
from app.models import LabIssue, User
from app.services import lab_issues

router = APIRouter()

STAFF_ROLES = {"instructor", "institution_admin", "admin"}


class IssueIn(BaseModel):
    lab_slug: str = Field(..., min_length=1, max_length=150)
    step: str | None = Field(None, max_length=120)
    category: str = Field("bug", max_length=16)
    message: str = Field(..., min_length=10, max_length=2000)
    is_anonymous: bool = False
    course_id: int | None = None


class StatusIn(BaseModel):
    status: str = Field(..., max_length=16)
    note: str | None = Field(None, max_length=500)


@router.post("", status_code=201)
def report_issue(
    payload: IssueIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    try:
        row = lab_issues.create(
            db,
            current_user,
            lab_slug=payload.lab_slug,
            step=payload.step,
            category=payload.category,
            message=payload.message,
            is_anonymous=payload.is_anonymous,
            course_id=payload.course_id,
        )
    except lab_issues.IssueError as exc:
        raise api_error(exc.status, exc.code, exc.message) from exc
    return lab_issues.payload(row)


@router.get("/mine")
def my_issues(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return {
        "issues": [
            lab_issues.payload(row) for row in lab_issues.mine(db, current_user)
        ]
    }


@router.get("")
def list_issues(
    status: str | None = Query(None, max_length=16),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if current_user.role not in STAFF_ROLES:
        raise api_error(403, "lab_issue_staff_only", "Course staff only.")
    if status and status not in lab_issues.STATUSES:
        raise api_error(400, "lab_issue_invalid", "unknown status")
    return {
        "issues": [
            lab_issues.payload(row, include_reporter=True)
            for row in lab_issues.for_staff(db, current_user, status)
        ]
    }


@router.patch("/{issue_id}")
def set_status(
    issue_id: int,
    payload: StatusIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if current_user.role not in STAFF_ROLES:
        raise api_error(403, "lab_issue_staff_only", "Course staff only.")
    row = db.query(LabIssue).filter(LabIssue.id == issue_id).first()
    if row is None:
        raise api_error(404, "lab_issue_not_found", "No such issue.")
    if (
        current_user.role != "admin"
        and row.institution_id
        != (getattr(current_user, "institution_id", "default") or "default")
    ):
        raise api_error(404, "lab_issue_not_found", "No such issue.")
    try:
        row = lab_issues.update_status(db, row, payload.status, payload.note)
    except lab_issues.IssueError as exc:
        raise api_error(exc.status, exc.code, exc.message) from exc
    return lab_issues.payload(row, include_reporter=True)
