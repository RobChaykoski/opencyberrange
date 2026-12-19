"""Passkey registration, sign-in, policy, and safety-rail tests.

Cryptographic verification belongs to py_webauthn and is covered by its own
suite. These tests exercise our ceremony wiring, storage, policy integration,
and failure handling with the verifier stubbed.
"""

import base64
import uuid
from types import SimpleNamespace

import pytest

from app.auth import get_password_hash
from app.models import (
    PlatformSetting,
    User,
    WebAuthnCredential,
)
from app.services import auth_sessions, mfa as mfa_service, webauthn_service

pytestmark = pytest.mark.db

TEST_PASSWORD = "Correct#Horse7Battery"
ORIGIN = "https://range.example.edu"


def _b64(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def _set(db_session, key: str, value: str) -> None:
    setting = (
        db_session.query(PlatformSetting)
        .filter(PlatformSetting.key == key)
        .first()
    )
    if setting is None:
        db_session.add(
            PlatformSetting(
                key=key,
                value=value,
                category="security",
                description="Test setting",
                is_secret=False,
            )
        )
    else:
        setting.value = value
    db_session.commit()


def _enable_passkeys(db_session) -> None:
    _set(db_session, "webauthn_enabled", "true")
    _set(db_session, "webauthn_origin", ORIGIN)
    _set(db_session, "webauthn_rp_id", "range.example.edu")


@pytest.fixture(autouse=True)
def _disable_after(db_session):
    yield
    _set(db_session, "webauthn_enabled", "false")


def _make_user(db_session, role: str = "student") -> User:
    suffix = uuid.uuid4().hex[:10]
    user = User(
        username=f"passkey_{role}_{suffix}",
        email=f"passkey_{role}_{suffix}@university.edu",
        hashed_password=get_password_hash(TEST_PASSWORD),
        is_active=True,
        is_approved=True,
        role=role,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def _add_credential(db_session, user: User, cid: bytes | None = None, transports: str | None = None):
    cid = cid or uuid.uuid4().bytes
    row = WebAuthnCredential(
        user_id=user.id,
        credential_id=cid,
        public_key=b"public-key",
        sign_count=5,
        label="Test passkey",
        transports=transports,
    )
    db_session.add(row)
    db_session.commit()
    db_session.refresh(row)
    return row


def _registration_credential(cid: bytes) -> dict:
    return {
        "id": _b64(cid),
        "rawId": _b64(cid),
        "type": "public-key",
        "response": {
            "clientDataJSON": _b64(b"{}"),
            "attestationObject": _b64(b"attestation"),
        },
    }


def _authentication_credential(cid: bytes) -> dict:
    return {
        "id": _b64(cid),
        "rawId": _b64(cid),
        "type": "public-key",
        "response": {
            "clientDataJSON": _b64(b"{}"),
            "authenticatorData": _b64(b"authenticator"),
            "signature": _b64(b"signature"),
            "userHandle": None,
        },
    }


def _login(client, user: User):
    return client.post(
        "/api/auth/login",
        data={"username": user.username, "password": TEST_PASSWORD},
    )


def test_registration_stores_a_passkey(client, db_session, auth_headers, monkeypatch):
    _enable_passkeys(db_session)
    cid = b"\x11" * 16
    monkeypatch.setattr(
        webauthn_service,
        "verify_registration_response",
        lambda **kwargs: SimpleNamespace(
            credential_id=cid,
            credential_public_key=b"public-key",
            sign_count=0,
            aaguid=None,
            credential_backed_up=False,
        ),
    )

    begin = client.post("/api/auth/webauthn/register/begin", headers=auth_headers)
    assert begin.status_code == 200, begin.text
    body = begin.json()
    assert body["challenge_id"]
    assert body["options"]["rp"]["id"] == "range.example.edu"

    complete = client.post(
        "/api/auth/webauthn/register/complete",
        json={
            "challenge_id": body["challenge_id"],
            "credential": _registration_credential(cid),
            "label": "Laptop",
        },
        headers=auth_headers,
    )
    assert complete.status_code == 200, complete.text
    assert complete.json()["label"] == "Laptop"

    listed = client.get("/api/auth/webauthn/credentials", headers=auth_headers)
    assert listed.status_code == 200
    assert len(listed.json()["credentials"]) == 1

    reused = client.post(
        "/api/auth/webauthn/register/complete",
        json={
            "challenge_id": body["challenge_id"],
            "credential": _registration_credential(cid),
        },
        headers=auth_headers,
    )
    assert reused.status_code == 400


def test_passkey_sign_in_issues_a_session(client, db_session, monkeypatch):
    _enable_passkeys(db_session)
    user = _make_user(db_session, "instructor")
    cid = b"\x22" * 16
    _add_credential(db_session, user, cid)
    monkeypatch.setattr(
        webauthn_service,
        "verify_authentication_response",
        lambda **kwargs: SimpleNamespace(new_sign_count=6, credential_backed_up=False),
    )

    begin = client.post(
        "/api/auth/webauthn/login/begin", json={"username": user.username}
    )
    assert begin.status_code == 200, begin.text
    challenge_id = begin.json()["challenge_id"]

    complete = client.post(
        "/api/auth/webauthn/login/complete",
        json={
            "challenge_id": challenge_id,
            "credential": _authentication_credential(cid),
        },
    )
    assert complete.status_code == 200, complete.text
    token = complete.json()["access_token"]
    assert complete.json()["mfa_enrollment_required"] is False

    me = client.get(
        "/api/auth/me", headers={"Authorization": f"Bearer {token}"}
    )
    assert me.status_code == 200, me.text
    assert me.json()["has_passkey"] is True


def test_passkey_counts_as_a_second_factor(client, db_session):
    _set(db_session, "mfa_required_roles", "admin,instructor")
    user = _make_user(db_session, "instructor")
    session = auth_sessions.create_session(db_session, user, mfa_verified=True)
    db_session.commit()
    assert mfa_service.enrollment_required(db_session, user, session) is True

    _add_credential(db_session, user)
    assert mfa_service.enrollment_required(db_session, user, session) is False


def test_password_alone_cannot_sign_in_a_passkey_only_account(client, db_session):
    user = _make_user(db_session, "instructor")
    _add_credential(db_session, user)

    response = _login(client, user)
    assert response.status_code == 401
    assert response.headers.get("x-webauthn-required") == "true"


def test_removing_the_last_passkey_without_totp_is_refused(client, db_session):
    _enable_passkeys(db_session)
    user = _make_user(db_session, "instructor")
    credential = _add_credential(db_session, user)

    session = auth_sessions.create_session(db_session, user, mfa_verified=True)
    db_session.commit()
    # Password login is refused for a passkey-only account, so mint a session
    # token directly for the removal check.
    from app.auth import create_access_token

    token = create_access_token(
        data={"sub": user.username, "sid": session.id, "sec": user.security_version}
    )
    headers = {"Authorization": f"Bearer {token}"}

    response = client.delete(
        f"/api/auth/webauthn/credentials/{credential.id}", headers=headers
    )
    assert response.status_code == 400
    assert "last one" in response.json()["detail"]


def test_login_begin_does_not_reveal_accounts_or_credentials(client, db_session):
    _enable_passkeys(db_session)
    user = _make_user(db_session, "instructor")
    _add_credential(db_session, user, transports='["internal"]')

    known = client.post(
        "/api/auth/webauthn/login/begin", json={"username": user.username}
    )
    unknown = client.post(
        "/api/auth/webauthn/login/begin", json={"username": "no-such-account"}
    )
    assert known.status_code == 200, known.text
    assert unknown.status_code == 200, unknown.text
    known_options = known.json()["options"]
    unknown_options = unknown.json()["options"]
    assert known_options["allowCredentials"] == []
    assert unknown_options["allowCredentials"] == []
    assert set(known_options) == set(unknown_options)


def test_counter_regression_is_refused(client, db_session, monkeypatch):
    _enable_passkeys(db_session)
    user = _make_user(db_session, "instructor")
    cid = b"\x33" * 16
    _add_credential(db_session, user, cid)
    monkeypatch.setattr(
        webauthn_service,
        "verify_authentication_response",
        lambda **kwargs: SimpleNamespace(new_sign_count=3, credential_backed_up=False),
    )

    begin = client.post(
        "/api/auth/webauthn/login/begin", json={"username": user.username}
    )
    complete = client.post(
        "/api/auth/webauthn/login/complete",
        json={
            "challenge_id": begin.json()["challenge_id"],
            "credential": _authentication_credential(cid),
        },
    )
    assert complete.status_code == 401
