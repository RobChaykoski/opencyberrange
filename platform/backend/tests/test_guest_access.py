from app.services import guest_access


def _settings(monkeypatch, values):
    monkeypatch.setattr(
        guest_access.settings_service,
        "get_setting",
        lambda _db, key: values.get(key),
    )


def test_guest_access_is_off_by_default(monkeypatch):
    _settings(monkeypatch, {})
    assert guest_access.is_enabled(None) is False
    assert guest_access.allowed_lab_slugs(None) == []
    assert guest_access.is_lab_allowed(None, "beginning-cybersecurity-1-1") is False
    assert guest_access.public_policy(None)["labs"] == []


def test_allowlist_accepts_commas_and_newlines(monkeypatch):
    _settings(
        monkeypatch,
        {
            "guest_access_enabled": "true",
            "guest_lab_allowlist": " lab-a, lab-b\nlab-c\n\n lab-a ",
        },
    )
    assert guest_access.allowed_lab_slugs(None) == ["lab-a", "lab-b", "lab-c"]
    assert guest_access.is_lab_allowed(None, "LAB-B") is True
    assert guest_access.is_lab_allowed(None, "lab-z") is False


def test_enabled_with_empty_allowlist_allows_no_lab(monkeypatch):
    _settings(monkeypatch, {"guest_access_enabled": "true", "guest_lab_allowlist": ""})
    assert guest_access.is_enabled(None) is True
    assert guest_access.is_lab_allowed(None, "lab-a") is False


def test_caps_are_clamped(monkeypatch):
    _settings(
        monkeypatch,
        {"guest_session_minutes": "1", "guest_max_concurrent": "999"},
    )
    assert guest_access.session_minutes(None) == 5
    assert guest_access.max_concurrent(None) == 100

    _settings(
        monkeypatch,
        {"guest_session_minutes": "nonsense", "guest_max_concurrent": "0"},
    )
    assert guest_access.session_minutes(None) == 45
    assert guest_access.max_concurrent(None) == 1


def test_public_policy_hides_labs_when_disabled(monkeypatch):
    _settings(
        monkeypatch,
        {
            "guest_access_enabled": "false",
            "guest_lab_allowlist": "lab-a",
            "guest_session_minutes": "30",
        },
    )
    policy = guest_access.public_policy(None)
    assert policy["enabled"] is False
    assert policy["labs"] == []
    assert policy["session_minutes"] == 30
