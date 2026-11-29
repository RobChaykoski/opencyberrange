"""Prebuilt consent statements and their rendered form."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.api_errors import api_error
from app.auth import get_current_instructor_user
from app.models import User
from app.services import consent_statements

router = APIRouter()

STAFF_ROLES = {"instructor", "institution_admin", "admin"}


class RenderIn(BaseModel):
    values: dict[str, str] = Field(default_factory=dict)


@router.get("/statements")
def list_statements(
    current_user: User = Depends(get_current_instructor_user),
):
    """Consent statements a course or survey can present, with their variables."""
    errors = consent_statements.validate()
    if errors:
        raise api_error(
            500, "consent_statement_invalid", "; ".join(errors)
        )
    return {
        "statements": [
            consent_statements.payload(row) for row in consent_statements.statements()
        ]
    }


@router.post("/statements/{statement_id}/render")
def render_statement(
    statement_id: str,
    payload: RenderIn,
    current_user: User = Depends(get_current_instructor_user),
):
    """Fill a statement's variables. A missing value is refused, never blank."""
    try:
        rendered = consent_statements.render(statement_id, payload.values)
    except ValueError as exc:
        raise api_error(
            400, "consent_statement_render_failed", str(exc)
        ) from exc
    return rendered
