"""Mandatory MFA enrollment for privileged local accounts.

The policy applies to password sessions only. SSO sessions are exempt because
the identity provider owns their MFA policy; first-run setup sessions exist
only to finish configuration and are exempt for the same reason.
"""

import uuid

import pyotp
import pytest

from app.auth import create_access_token, get_password_hash
from app.models import PlatformSetting, User
from app.services import auth_sessions

pytestmark = pytest.mark.db

TEST_PASSWORD = "Correct#Horse7Battery"


def _make_user(db_session, role: str) -> User:
    suffix = uuid.uuid4().hex[:10]
    user = User(
        username=f"policy_{role}_{suffix}",
        email=f"policy_{role}_{suffix}@university.edu",
        hashed_password=get_password_hash(TEST_PASSWORD),
        is_active=True,
        is_approved=True,
        role=role,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def _set_required_roles(db_session, value: str) -> None:
    setting = (
        db_session.query(PlatformSetting)
        .filter(PlatformSetting.key == "mfa_required_roles")
        .first()
    )
    if setting is None:
        db_session.add(
            PlatformSetting(
                key="mfa_required_roles",
                value=value,
                category="security",
                description="Test policy",
                is_secret=False,
            )
        )
    else:
        setting.value = value
    db_session.commit()


def _login(client, user: User):
    return client.post(
        "/api/auth/login",
        data={"username": user.username, "password": TEST_PASSWORD},
    )


def _headers(response) -> dict:
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture(autouse=True)
def _reset_policy(db_session):
    """Leave the shared database at the test default after every case."""
    yield
    _set_required_roles(db_session, "")


@pytest.mark.parametrize("role", ["admin", "instructor"])
def test_privileged_password_login_must_enroll(client, db_session, role):
    _set_required_roles(db_session, "admin,instructor")
    user = _make_user(db_session, role)

    login = _login(client, user)
    assert login.status_code == 200, login.text
    assert login.json()["mfa_enrollment_required"] is True
    headers = _headers(login)

    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200, me.text
    assert me.json()["mfa_enrollment_required"] is True

    blocked = client.get("/api/profile/summary", headers=headers)
    assert blocked.status_code == 403, blocked.text
    assert blocked.headers.get("x-mfa-enrollment-required") == "true"

    # A passkey is a valid second factor, so registration must stay reachable
    # while the account is gated.
    passkeys = client.get("/api/auth/webauthn/credentials", headers=headers)
    assert passkeys.status_code == 200, passkeys.text

    enroll = client.post("/api/auth/mfa/enroll", headers=headers)
    assert enroll.status_code == 200, enroll.text
    secret = enroll.json()["secret"]
    verify = client.post(
        "/api/auth/mfa/verify",
        json={"code": pyotp.TOTP(secret).now()},
        headers=headers,
    )
    assert verify.status_code == 200, verify.text

    allowed = client.get("/api/profile/summary", headers=headers)
    assert allowed.status_code == 200, allowed.text


def test_student_password_login_is_not_gated(client, db_session):
    _set_required_roles(db_session, "admin,instructor")
    student = _make_user(db_session, "student")

    login = _login(client, student)
    assert login.status_code == 200, login.text
    assert login.json()["mfa_enrollment_required"] is False

    summary = client.get("/api/profile/summary", headers=_headers(login))
    assert summary.status_code == 200, summary.text


def test_empty_role_setting_disables_the_requirement(client, db_session):
    _set_required_roles(db_session, "")
    instructor = _make_user(db_session, "instructor")

    login = _login(client, instructor)
    assert login.status_code == 200, login.text
    assert login.json()["mfa_enrollment_required"] is False

    summary = client.get("/api/profile/summary", headers=_headers(login))
    assert summary.status_code == 200, summary.text


def test_sso_session_is_exempt(client, db_session):
    _set_required_roles(db_session, "admin,instructor")
    admin = _make_user(db_session, "admin")

    session = auth_sessions.create_session(
        db_session, admin, mfa_verified=False, created_by="sso"
    )
    db_session.commit()
    token = create_access_token(
        data={
            "sub": admin.username,
            "sid": session.id,
            "sec": admin.security_version,
        }
    )
    headers = {"Authorization": f"Bearer {token}"}

    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200, me.text
    assert me.json()["mfa_enrollment_required"] is False

    summary = client.get("/api/profile/summary", headers=headers)
    assert summary.status_code == 200, summary.text
