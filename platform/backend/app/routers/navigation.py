"""Career GPS navigation endpoints.

The contract answers "where am I, what can I reach, how do I get there, and what
if I pivot" from competency evidence. It is consent-gated on the same purpose as
the DNA views, because it is derived from the same evidence.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.auth import get_current_active_user
from app.consent import service as consent_service
from app.consent.dependencies import consent_detail
from app.database import get_db
from app.models import User
from app.services.navigation import build_constellation, build_navigation

router = APIRouter()

CONSENT_PURPOSE = "cyber_gps"


def _require_consent(db: Session, user: User) -> None:
    status = consent_service.blocked_status(db, user.id, CONSENT_PURPOSE)
    if status:
        raise HTTPException(
            status_code=403,
            detail=consent_detail(CONSENT_PURPOSE, status),
            headers={"X-Consent-Status": status},
        )


@router.get("/position")
def navigation_position(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Where the learner is, and which destinations are closest.

    Returns no numeric distance until there is enough evidence to justify one;
    the ``distance.label`` says ``unmeasured`` instead of showing a zero.
    """
    _require_consent(db, current_user)
    return build_navigation(db, current_user)


@router.get("/constellation")
def navigation_constellation(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """The Career GPS constellation graph for the opt-in 3D view.

    Competencies are nodes clustered by domain; roles are placed at the
    centroid of their critical competencies. Fetched only when the learner
    opens the constellation so the position payload stays small.
    """
    _require_consent(db, current_user)
    return build_constellation(db, current_user)


@router.get("/route/{role_id}")
def navigation_route(
    role_id: str,
    time: str | None = Query(
        default=None,
        description="Weekly time budget: low, medium, high, or intense.",
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """The route to one role: ordered gaps, a lab for each, and what transfers.

    The ``pivot`` block reports what the current position already covers, what
    remains, and what is banked rather than lost.
    """
    _require_consent(db, current_user)
    answers = {"time": time} if time else None
    try:
        return build_navigation(db, current_user, destination=role_id, answers=answers)
    except ValueError:
        raise HTTPException(status_code=404, detail="Unknown role")
