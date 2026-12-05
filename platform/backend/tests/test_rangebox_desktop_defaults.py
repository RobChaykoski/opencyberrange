"""RangeBox desktop defaults and the deploy guard.

These read repository files rather than the running platform. They exist
because both regressions are invisible in normal unit tests: a missing Firefox
profile seed only shows up as a warning bar in a learner's desktop, and a stale
lab network only shows up as a refused deploy at 8 a.m.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def test_firefox_profile_seed_ships_the_sandbox_stylesheet():
    dockerfile = (ROOT / "RangeBox" / "Dockerfile").read_text(encoding="utf-8")

    assert "COPY firefox/user.js /tmp/ocr-user.js" in dockerfile
    assert "COPY firefox/chrome/userChrome.css /tmp/ocr-userChrome.css" in dockerfile
    # Firefox refuses to start as root when $HOME belongs to another user, so the
    # build-time profile generation must drop to kali.
    assert "runuser -u kali" in dockerfile

    css = (
        ROOT / "RangeBox" / "firefox" / "chrome" / "userChrome.css"
    ).read_text(encoding="utf-8")
    assert 'notification-message[value="sandbox-content-disabled"]' in css
    assert 'notification-message[value="sandbox-unprivileged-namespaces"]' in css

    prefs = (ROOT / "RangeBox" / "firefox" / "user.js").read_text(encoding="utf-8")
    assert (
        'user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);'
        in prefs
    )


def test_deploy_guard_ignores_lab_networks_without_running_containers():
    script = (ROOT / "scripts" / "deploy-inplace.sh").read_text(encoding="utf-8")
    guard = script.split("check_active_sessions() {", 1)[1].split("\n}", 1)[0]

    assert "docker network ls --format '{{.Name}}'" in guard
    assert "docker ps -q --filter" in guard
