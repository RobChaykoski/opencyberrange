"""Passkey (WebAuthn) registration, sign-in, and credential storage.

The relying party is derived from configuration so a hostname change needs a
setting change, not a rebuild. Challenges are server-side, single-use, and
short-lived; verification is delegated to ``py_webauthn``.
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse

from fastapi import HTTPException
from sqlalchemy.orm import Session
from webauthn import (
    generate_authentication_options,
    generate_registration_options,
    options_to_json,
    verify_authentication_response,
    verify_registration_response,
)
from webauthn.helpers import (
    parse_authentication_credential_json,
    parse_registration_credential_json,
)
from webauthn.helpers.exceptions import (
    InvalidAuthenticationResponse,
    InvalidRegistrationResponse,
)
from webauthn.helpers.structs import (
    AuthenticatorSelectionCriteria,
    AuthenticatorTransport,
    PublicKeyCredentialDescriptor,
    ResidentKeyRequirement,
    UserVerificationRequirement,
)

from app.config import settings
from app.models import User, WebAuthnChallenge, WebAuthnCredential
from app.services import security_events, settings_service

RP_NAME = "SWOCTS Cyber Range"
CHALLENGE_TTL_MINUTES = 5


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _setting(db: Session, key: str, default: str) -> str:
    return (settings_service.get_setting_fresh(db, key, default) or default).strip()


def _truthy(value: str) -> bool:
    return value.lower() in {"true", "1", "yes", "on", "enabled"}


def enabled(db: Session) -> bool:
    return _truthy(_setting(db, "webauthn_enabled", "false"))


def rp_origin(db: Session) -> str:
    configured = _setting(db, "webauthn_origin", "")
    if configured:
        return configured.rstrip("/")
    first = (settings.CORS_ORIGINS or "").split(",")[0].strip()
    return (first or "https://localhost").rstrip("/")


def rp_id(db: Session) -> str:
    configured = _setting(db, "webauthn_rp_id", "")
    if configured:
        return configured.strip()
    return urlparse(rp_origin(db)).hostname or "localhost"


def has_passkey(db: Session, user: User) -> bool:
    if user is None:
        return False
    return (
        db.query(WebAuthnCredential.id)
        .filter(
            WebAuthnCredential.user_id == user.id,
            WebAuthnCredential.disabled_at.is_(None),
        )
        .first()
        is not None
    )


def has_second_factor(db: Session, user: User) -> bool:
    return bool(getattr(user, "mfa_enabled", False)) or has_passkey(db, user)


def _create_challenge(
    db: Session,
    *,
    user: User | None,
    session_id: str | None,
    purpose: str,
    challenge: bytes,
) -> WebAuthnChallenge:
    row = WebAuthnChallenge(
        id=str(uuid.uuid4()),
        user_id=user.id if user is not None else None,
        session_id=session_id,
        purpose=purpose,
        challenge=challenge,
        expires_at=_now() + timedelta(minutes=CHALLENGE_TTL_MINUTES),
    )
    db.add(row)
    db.commit()
    # Opportunistic cleanup; no scheduler dependency.
    db.query(WebAuthnChallenge).filter(
        WebAuthnChallenge.expires_at < _now()
    ).delete(synchronize_session=False)
    db.commit()
    return row


def _consume_challenge(
    db: Session,
    *,
    challenge_id: str,
    purpose: str,
    user: User | None,
    session_id: str | None = None,
) -> WebAuthnChallenge:
    row = db.get(WebAuthnChallenge, challenge_id)
    if row is None or row.purpose != purpose:
        raise HTTPException(status_code=400, detail="Unknown WebAuthn challenge.")
    if row.consumed_at is not None or row.expires_at < _now():
        raise HTTPException(status_code=400, detail="That WebAuthn challenge has expired.")
    if user is not None and row.user_id not in (None, user.id):
        raise HTTPException(status_code=400, detail="That WebAuthn challenge belongs to another account.")
    if session_id is not None and row.session_id not in (None, session_id):
        raise HTTPException(status_code=400, detail="That WebAuthn challenge belongs to another session.")
    row.consumed_at = _now()
    db.commit()
    return row


def _descriptors(credentials: list[WebAuthnCredential]) -> list[PublicKeyCredentialDescriptor]:
    items = []
    for credential in credentials:
        raw = None
        if credential.transports:
            try:
                raw = json.loads(credential.transports)
            except ValueError:
                raw = None
        transports = None
        if raw:
            # The library serialises descriptors and expects transport enums,
            # not the raw strings stored in the credential row.
            transports = []
            for value in raw:
                try:
                    transports.append(AuthenticatorTransport(str(value)))
                except ValueError:
                    continue
            transports = transports or None
        items.append(
            PublicKeyCredentialDescriptor(
                id=credential.credential_id,
                transports=transports,
            )
        )
    return items


def begin_registration(db: Session, user: User, session_id: str | None) -> dict:
    if not enabled(db):
        raise HTTPException(status_code=404, detail="Passkeys are not enabled on this deployment.")
    existing = (
        db.query(WebAuthnCredential)
        .filter(
            WebAuthnCredential.user_id == user.id,
            WebAuthnCredential.disabled_at.is_(None),
        )
        .all()
    )
    options = generate_registration_options(
        rp_id=rp_id(db),
        rp_name=RP_NAME,
        user_id=str(user.id).encode("utf-8"),
        user_name=user.username,
        user_display_name=getattr(user, "first_name", None) or user.username,
        authenticator_selection=AuthenticatorSelectionCriteria(
            resident_key=ResidentKeyRequirement.PREFERRED,
            user_verification=UserVerificationRequirement.REQUIRED,
        ),
        exclude_credentials=_descriptors(existing),
    )
    row = _create_challenge(
        db,
        user=user,
        session_id=session_id,
        purpose="register",
        challenge=options.challenge,
    )
    return {
        "challenge_id": row.id,
        "options": json.loads(options_to_json(options)),
    }


def complete_registration(
    db: Session,
    user: User,
    *,
    challenge_id: str,
    credential: dict,
    label: str | None,
) -> dict:
    row = _consume_challenge(
        db, challenge_id=challenge_id, purpose="register", user=user
    )
    try:
        parsed = parse_registration_credential_json(credential)
        verified = verify_registration_response(
            credential=parsed,
            expected_challenge=row.challenge,
            expected_rp_id=rp_id(db),
            expected_origin=rp_origin(db),
            require_user_verification=True,
        )
    except (InvalidRegistrationResponse, ValueError) as exc:
        raise HTTPException(status_code=400, detail=f"Passkey registration failed: {exc}")

    duplicate = (
        db.query(WebAuthnCredential)
        .filter(WebAuthnCredential.credential_id == verified.credential_id)
        .first()
    )
    if duplicate is not None:
        raise HTTPException(status_code=409, detail="That passkey is already registered.")

    transports = None
    if getattr(parsed.response, "transports", None):
        transports = json.dumps(parsed.response.transports)
    record = WebAuthnCredential(
        user_id=user.id,
        credential_id=verified.credential_id,
        public_key=verified.credential_public_key,
        sign_count=verified.sign_count,
        transports=transports,
        aaguid=str(verified.aaguid) if getattr(verified, "aaguid", None) else None,
        label=(label or "Passkey").strip()[:80] or "Passkey",
        backup_eligible=bool(getattr(verified, "credential_backed_up", False)),
        backup_state=bool(getattr(verified, "credential_backed_up", False)),
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    security_events.record(
        "auth.passkey_registered",
        actor=user,
        target_type="user",
        target_id=user.id,
        target_label=user.username,
        detail={"credential_id": record.id, "label": record.label},
    )
    return serialize_credential(record)


def begin_authentication(db: Session, username: str | None) -> dict:
    if not enabled(db):
        raise HTTPException(status_code=404, detail="Passkeys are not enabled on this deployment.")
    user = None
    if username:
        user = db.query(User).filter(User.username == username).first()
    credentials = []
    if user is not None:
        credentials = (
            db.query(WebAuthnCredential)
            .filter(
                WebAuthnCredential.user_id == user.id,
                WebAuthnCredential.disabled_at.is_(None),
            )
            .all()
        )
    options = generate_authentication_options(
        rp_id=rp_id(db),
        allow_credentials=_descriptors(credentials),
        user_verification=UserVerificationRequirement.REQUIRED,
    )
    row = _create_challenge(
        db,
        user=user,
        session_id=None,
        purpose="authenticate",
        challenge=options.challenge,
    )
    return {
        "challenge_id": row.id,
        "options": json.loads(options_to_json(options)),
    }


def complete_authentication(db: Session, *, challenge_id: str, credential: dict) -> User:
    row = _consume_challenge(
        db, challenge_id=challenge_id, purpose="authenticate", user=None
    )
    try:
        parsed = parse_authentication_credential_json(credential)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=f"Passkey sign-in failed: {exc}")

    record = (
        db.query(WebAuthnCredential)
        .filter(
            WebAuthnCredential.credential_id == parsed.raw_id,
            WebAuthnCredential.disabled_at.is_(None),
        )
        .first()
    )
    if record is None:
        raise HTTPException(status_code=401, detail="That passkey is not registered here.")
    if row.user_id is not None and record.user_id != row.user_id:
        raise HTTPException(status_code=401, detail="That passkey is not registered here.")

    user = db.get(User, record.user_id)
    if user is None or not getattr(user, "is_active", True):
        raise HTTPException(status_code=401, detail="That account is not available.")

    try:
        verified = verify_authentication_response(
            credential=parsed,
            expected_challenge=row.challenge,
            expected_rp_id=rp_id(db),
            expected_origin=rp_origin(db),
            credential_public_key=record.public_key,
            credential_current_sign_count=record.sign_count,
            require_user_verification=True,
        )
    except (InvalidAuthenticationResponse, ValueError) as exc:
        security_events.record(
            "auth.passkey_failed",
            outcome="failure",
            actor=user,
            target_type="user",
            target_id=user.id,
            target_label=user.username,
            detail={"reason": str(exc)[:200]},
        )
        raise HTTPException(status_code=401, detail="Passkey sign-in failed.")

    # A synced passkey may report 0 or an unchanged counter. Only a regression
    # between two non-zero counters is treated as a possible clone.
    if (
        record.sign_count
        and verified.new_sign_count
        and verified.new_sign_count <= record.sign_count
    ):
        security_events.record(
            "auth.passkey_counter_regression",
            outcome="denied",
            actor=user,
            target_type="user",
            target_id=user.id,
            target_label=user.username,
            detail={
                "stored": record.sign_count,
                "presented": verified.new_sign_count,
            },
        )
        security_events.mark_request_recorded()
        raise HTTPException(status_code=401, detail="Passkey sign-in failed.")

    record.sign_count = verified.new_sign_count
    record.last_used_at = _now()
    if hasattr(verified, "credential_backed_up"):
        record.backup_state = bool(verified.credential_backed_up)
    db.commit()
    return user


def list_credentials(db: Session, user: User) -> list[dict]:
    rows = (
        db.query(WebAuthnCredential)
        .filter(
            WebAuthnCredential.user_id == user.id,
            WebAuthnCredential.disabled_at.is_(None),
        )
        .order_by(WebAuthnCredential.created_at.asc())
        .all()
    )
    return [serialize_credential(row) for row in rows]


def disable_credential(db: Session, user: User, credential_id: int) -> None:
    record = (
        db.query(WebAuthnCredential)
        .filter(
            WebAuthnCredential.id == credential_id,
            WebAuthnCredential.user_id == user.id,
            WebAuthnCredential.disabled_at.is_(None),
        )
        .first()
    )
    if record is None:
        raise HTTPException(status_code=404, detail="Passkey not found.")
    if not getattr(user, "mfa_enabled", False):
        remaining = (
            db.query(WebAuthnCredential)
            .filter(
                WebAuthnCredential.user_id == user.id,
                WebAuthnCredential.disabled_at.is_(None),
                WebAuthnCredential.id != record.id,
            )
            .count()
        )
        if remaining == 0:
            raise HTTPException(
                status_code=400,
                detail="Add another passkey or enable TOTP before removing the last one.",
            )
    record.disabled_at = _now()
    db.commit()
    security_events.record(
        "auth.passkey_removed",
        actor=user,
        target_type="user",
        target_id=user.id,
        target_label=user.username,
        detail={"credential_id": record.id, "label": record.label},
    )


def serialize_credential(record: WebAuthnCredential) -> dict:
    return {
        "id": record.id,
        "label": record.label,
        "created_at": record.created_at.isoformat() if record.created_at else None,
        "last_used_at": record.last_used_at.isoformat() if record.last_used_at else None,
        "backup_eligible": bool(record.backup_eligible),
        "backup_state": bool(record.backup_state),
    }
