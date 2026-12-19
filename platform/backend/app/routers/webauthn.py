"""Passkey (WebAuthn) endpoints.

Registration requires a recent reauthentication. Sign-in issues the same
server-side session and rotating refresh token as the password flow, so every
downstream check (tenant binding, revocation, reauthentication) applies
unchanged.
"""

from __future__ import annotations

from datetime import timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.config import settings
from app.auth import create_access_token, get_current_active_user
from app.database import get_db
from app.models import User
from app.ratelimit import create_limiter
from app.services import auth_sessions, reauth as reauth_service, webauthn_service
from app.services.event_burst import login_rate_limit

router = APIRouter(prefix="/api/auth/webauthn", tags=["webauthn"])
limiter = create_limiter()


class CredentialPayload(BaseModel):
    challenge_id: str
    credential: dict
    label: Optional[str] = Field(default=None, max_length=80)


class AuthenticationStart(BaseModel):
    username: Optional[str] = Field(default=None, max_length=50)


class AuthenticationPayload(BaseModel):
    challenge_id: str
    credential: dict


def _session_id(user: User) -> str | None:
    return getattr(user, "_auth_session_id", None)


def _token_response(db: Session, user: User, request: Request) -> dict:
    if getattr(user, "is_locked", False):
        raise HTTPException(status_code=403, detail="User account is locked")
    if not getattr(user, "is_approved", True):
        raise HTTPException(status_code=403, detail="User not approved")
    session = auth_sessions.create_session(
        db, user, request=request, mfa_verified=True
    )
    _refresh_row, refresh_token = auth_sessions.issue_refresh(db, session, user, request=request)
    expires = timedelta(hours=settings.JWT_EXPIRATION_HOURS)
    access_token = create_access_token(
        data={
            "sub": user.username,
            "sid": session.id,
            "sec": user.security_version,
        },
        expires_delta=expires,
    )
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": int(expires.total_seconds()),
        "session_id": session.id,
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": getattr(user, "role", "student"),
            "is_admin": getattr(user, "role", "") == "admin",
            "is_approved": user.is_approved,
            "must_change_password": getattr(user, "must_change_password", False),
            "mfa_enabled": bool(getattr(user, "mfa_enabled", False)),
            "has_passkey": True,
        },
        "mfa_enrollment_required": False,
    }


@router.get("/status")
async def passkey_status(db: Session = Depends(get_db)):
    """Public capability flag so the sign-in page can hide the passkey button."""
    return {"enabled": webauthn_service.enabled(db)}


@router.post("/register/begin")
async def begin_registration(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    _reauth: object = Depends(
        reauth_service.require_recent_reauth("passkey registration")
    ),
):
    response = webauthn_service.begin_registration(
        db, current_user, _session_id(current_user)
    )
    return {**response}


@router.post("/register/complete")
async def complete_registration(
    body: CredentialPayload,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    _reauth: object = Depends(
        reauth_service.require_recent_reauth("passkey registration")
    ),
):
    return webauthn_service.complete_registration(
        db,
        current_user,
        challenge_id=body.challenge_id,
        credential=body.credential,
        label=body.label,
    )


@router.post("/login/begin")
@limiter.limit(login_rate_limit)
async def begin_authentication(
    request: Request,
    body: AuthenticationStart,
    db: Session = Depends(get_db),
):
    return webauthn_service.begin_authentication(db, body.username)


@router.post("/login/complete")
@limiter.limit(login_rate_limit)
async def complete_authentication(
    body: AuthenticationPayload,
    request: Request,
    db: Session = Depends(get_db),
):
    user = webauthn_service.complete_authentication(
        db, challenge_id=body.challenge_id, credential=body.credential
    )
    return _token_response(db, user, request)


@router.get("/credentials")
async def list_credentials(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return {"credentials": webauthn_service.list_credentials(db, current_user)}


@router.delete("/credentials/{credential_id}")
async def delete_credential(
    credential_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    _reauth: object = Depends(
        reauth_service.require_recent_reauth("passkey removal")
    ),
):
    webauthn_service.disable_credential(db, current_user, credential_id)
    return {"removed": True}
