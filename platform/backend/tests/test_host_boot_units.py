"""Host boot units stay recoverable across slow cold boots and power loss."""

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SYSTEMD = REPO / "deploy" / "systemd"
SETUP_SCRIPT = REPO / "scripts" / "setup-range-server.sh"


def _unit(name: str) -> str:
    return (SYSTEMD / name).read_text(encoding="utf-8")


def _directive_values(unit: str, section: str, key: str) -> list[str]:
    values: list[str] = []
    active = False
    for raw in unit.splitlines():
        line = raw.strip()
        if line.startswith("[") and line.endswith("]"):
            active = line == f"[{section}]"
            continue
        if active and line.startswith(f"{key}="):
            values.append(line.split("=", 1)[1].strip())
    return values


def test_platform_watchdog_timer_does_not_depend_on_boot_activation_time():
    timer = _unit("ocr-platform-watchdog.timer")
    assert _directive_values(timer, "Timer", "OnCalendar") == ["*:0/2"]
    assert _directive_values(timer, "Timer", "Persistent") == ["true"]
    # OnBootSec/OnUnitActiveSec can leave the timer "elapsed" with no next run
    # when a slow boot activates the timer after OnBootSec has passed.
    assert not _directive_values(timer, "Timer", "OnBootSec")
    assert not _directive_values(timer, "Timer", "OnUnitActiveSec")


def test_platform_watchdog_waits_for_docker_in_the_script_not_the_unit():
    service = _unit("ocr-platform-watchdog.service")
    after = " ".join(_directive_values(service, "Unit", "After"))
    assert "docker.service" not in after
    assert any(
        "ensure-platform.sh" in value
        for value in _directive_values(service, "Service", "ExecStart")
    )


def test_platform_watchdog_opens_its_lock_in_the_main_shell():
    # Opening the lock only in a subshell closes fd 9 when the subshell exits,
    # making flock report "Bad file descriptor" and the watchdog exit as if
    # another run held the lock. The probe must be followed by a real open in
    # the current shell.
    script = (REPO / "scripts" / "ensure-platform.sh").read_text(encoding="utf-8")
    assert "if ! ( exec 9>" not in script
    assert 'if ( exec 9>"$LOCK_FILE" ) 2>/dev/null; then' in script
    assert script.count('exec 9>"$LOCK_FILE" || { log "cannot open lock file"; exit 1; }') == 2
    assert "flock -n 9" in script
    assert 'if [ "$lock_rc" -eq 1 ]; then' in script
    assert 'elif [ "$lock_rc" -ne 0 ]; then' in script
    assert "bad\n# file descriptor" in script


def test_deployment_monitor_timer_is_calendar_driven():
    timer = _unit("ocr-monitor.timer")
    assert _directive_values(timer, "Timer", "OnCalendar") == ["*:0/5"]
    assert _directive_values(timer, "Timer", "Persistent") == ["true"]
    assert not _directive_values(timer, "Timer", "OnBootSec")
    assert not _directive_values(timer, "Timer", "OnUnitActiveSec")


def test_deployment_monitor_checks_after_the_platform_has_started():
    service = _unit("ocr-monitor.service")
    after = " ".join(_directive_values(service, "Unit", "After"))
    assert "ocr-platform.service" in after


def test_peer_manager_waits_for_docker_bridge():
    script = SETUP_SCRIPT.read_text(encoding="utf-8")
    marker = "cat > /etc/systemd/system/ocr-peer-manager.service <<EOF"
    start = script.index(marker) + len(marker)
    block = script[start : script.index("\nEOF", start)]
    after = next(
        line for line in block.splitlines() if line.startswith("After=")
    )
    wants = next(
        line for line in block.splitlines() if line.startswith("Wants=")
    )
    assert "docker.service" in after
    assert "docker.service" in wants


INSTALL_PLATFORM_UNITS = SYSTEMD / "install-platform-units.sh"
INSTALL_DB_INTEGRITY = SYSTEMD / "install-db-integrity.sh"
DB_INTEGRITY_CHECK = REPO / "scripts" / "db-integrity-check.sh"


def test_installers_restart_already_active_timers():
    # enable --now leaves an already-active timer on its old schedule.
    platform = INSTALL_PLATFORM_UNITS.read_text(encoding="utf-8")
    db = INSTALL_DB_INTEGRITY.read_text(encoding="utf-8")
    assert "systemctl restart ocr-platform-watchdog.timer" in platform
    assert "systemctl restart ocr-db-integrity.timer" in db


def test_integrity_state_and_evidence_are_readable_by_deploy_check():
    # The deploy-user post-install and monitor checks read integrity.state and
    # the evidence directory; the env file with the key stays 0600.
    db = INSTALL_DB_INTEGRITY.read_text(encoding="utf-8")
    wrapper = DB_INTEGRITY_CHECK.read_text(encoding="utf-8")
    assert 'install -d -m 0755 "$ENV_DIR"' in db
    assert 'chmod 0755 "$ENV_DIR"' in db
    assert 'chmod 755 "$EVIDENCE_DIR"' in wrapper
