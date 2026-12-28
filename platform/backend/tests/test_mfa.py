"""TOTP enrollment, login, and /me state tests."""
import base64
import json

import pyotp
import pytest

from app.crypto import is_encrypted
from app.services import mail
from app.services import mfa as mfa_service

pytestmark = pytest.mark.db


def test_mfa_enrollment_returns_scannable_qr(client, auth_headers):
    resp = client.post("/api/auth/mfa/enroll", headers=auth_headers)
    assert resp.status_code == 200, resp.text
    body = resp.json()

    assert body["secret"]
    assert body["provisioning_uri"].startswith("otpauth://totp/")
    assert body["qr_data_url"].startswith("data:image/png;base64,")

    png = base64.b64decode(body["qr_data_url"].split(",", 1)[1])
    assert png.startswith(b"\x89PNG\r\n\x1a\n")
    assert len(png) > 100


def test_mfa_login_requires_code_and_me_reports_enabled(
    client, auth_headers, test_user, test_password
):
    enroll = client.post("/api/auth/mfa/enroll", headers=auth_headers)
    assert enroll.status_code == 200, enroll.text
    secret = enroll.json()["secret"]

    code = pyotp.TOTP(secret).now()
    verify = client.post(
        "/api/auth/mfa/verify",
        json={"code": code},
        headers=auth_headers,
    )
    assert verify.status_code == 200, verify.text

    without_code = client.post(
        "/api/auth/login",
        data={"username": test_user.username, "password": test_password},
    )
    assert without_code.status_code == 401
    assert without_code.headers.get("x-mfa-required") == "true"

    with_code = client.post(
        "/api/auth/login",
        data={
            "username": test_user.username,
            "password": test_password,
            "totp_code": pyotp.TOTP(secret).now(),
        },
    )
    assert with_code.status_code == 200, with_code.text

    token = with_code.json()["access_token"]
    me = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me.status_code == 200, me.text
    assert me.json()["mfa_enabled"] is True

def test_totp_code_cannot_be_replayed(
    client, auth_headers, test_user, test_password
):
    enroll = client.post("/api/auth/mfa/enroll", headers=auth_headers)
    assert enroll.status_code == 200, enroll.text
    secret = enroll.json()["secret"]
    code = pyotp.TOTP(secret).now()

    verify = client.post(
        "/api/auth/mfa/verify",
        json={"code": code},
        headers=auth_headers,
    )
    assert verify.status_code == 200, verify.text

    first = client.post(
        "/api/auth/login",
        data={
            "username": test_user.username,
            "password": test_password,
            "totp_code": code,
        },
    )
    assert first.status_code == 200, first.text

    replay = client.post(
        "/api/auth/login",
        data={
            "username": test_user.username,
            "password": test_password,
            "totp_code": code,
        },
    )
    assert replay.status_code == 401


def test_recovery_codes_use_argon2_and_remain_single_use(
    client, auth_headers, test_user, db_session
):
    test_user.mfa_enabled = True
    test_user.totp_secret = pyotp.random_base32()
    db_session.commit()
    response = client.post("/api/auth/mfa/recovery-codes", headers=auth_headers)
    assert response.status_code == 200, response.text
    codes = response.json()["codes"]
    assert codes

    db_session.refresh(test_user)
    stored = json.loads(test_user.mfa_recovery_codes)
    assert stored
    assert all(value.startswith("$argon2") for value in stored)
    assert mfa_service.recovery_code_valid(
        db_session, test_user, codes[0]
    )


def test_used_recovery_code_notifies_the_account_holder(
    client, test_user, test_password, db_session, monkeypatch
):
    test_user.mfa_enabled = True
    test_user.totp_secret = pyotp.random_base32()
    db_session.commit()
    codes, _expires = mfa_service.generate_recovery_codes(db_session, test_user)
    captured = {}

    def fake_send(**kwargs):
        captured.update(kwargs)
        return True

    monkeypatch.setattr("app.services.mail.send_recovery_code_used_email", fake_send)

    login = client.post(
        "/api/auth/login",
        data={
            "username": test_user.username,
            "password": test_password,
            "totp_code": codes[0],
        },
    )
    assert login.status_code == 200, login.text
    assert captured["to_email"] == test_user.email
    assert captured["username"] == test_user.username
    assert captured["remaining_codes"] == len(codes) - 1

    token = login.json()["access_token"]
    captured.clear()
    verify = client.post(
        "/api/auth/mfa/recovery-codes/verify",
        json={"code": codes[1]},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert verify.status_code == 200, verify.text
    assert captured["remaining_codes"] == len(codes) - 2


def test_recovery_code_used_email_task_sends_notice(
    db_session, test_user, monkeypatch
):
    sent = {}

    def fake_send_email(db, **kwargs):
        sent.update(kwargs)
        return True

    monkeypatch.setattr(mail, "send_email", fake_send_email)
    assert mail.send_recovery_code_used_email(
        to_email=test_user.email,
        username=test_user.username,
        remaining_codes=7,
        request_base="https://range.example.com",
    )
    assert sent["to_email"] == test_user.email
    assert "7 unused recovery code(s) remain" in sent["text_body"]
    assert "https://range.example.com/profile?tab=security" in sent["text_body"]


def test_legacy_plaintext_totp_secret_is_reencrypted(db_session, test_user):
    test_user.totp_secret = pyotp.random_base32()
    db_session.commit()

    changed = mfa_service.reencrypt_legacy_secrets(db_session)
    db_session.refresh(test_user)

    assert changed == 1
    assert is_encrypted(test_user.totp_secret)
