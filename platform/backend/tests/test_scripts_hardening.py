"""Static regression checks for installer and RangeBox hardening."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / "scripts"


def test_wstunnel_installer_has_no_tmp_fallback_and_verifies_checksum():
    text = (SCRIPTS / "setup-wstunnel.sh").read_text(encoding="utf-8")
    assert "/tmp/wstunnel" not in text
    assert "WSTUNNEL_SHA256_AMD64" in text
    assert "WSTUNNEL_SHA256_ARM64" in text
    assert "sha256sum" in text
    assert "checksum mismatch" in text


def test_rangebox_entrypoint_uses_sudo_for_privileged_network_ops():
    text = (ROOT / "RangeBox" / "entrypoint.sh").read_text(encoding="utf-8")
    assert "sudo -n iptables" in text
    assert "sudo -n dnsmasq" in text
    assert "sudo -n tee /etc/resolv.conf" in text


def test_peer_manager_fails_closed_and_validates_inputs():
    text = (SCRIPTS / "setup-range-server.sh").read_text(encoding="utf-8")
    assert "PEER_MANAGER_API_KEY is not set; refusing to start" in text
    assert "hmac.compare_digest" in text
    assert "Refusing to bind the Peer Manager to 0.0.0.0" in text
    assert "network.subnet_of(client_network)" in text
    assert '"preshared_key": None' in text


def test_lab_isolation_audit_has_no_unsudoed_rangebox_privilege_finding():
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / "audit-lab-isolation.py"), "--json"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert "entrypoint-privilege" not in result.stdout


def test_backend_trusts_proxy_headers_only_from_private_bridges():
    """Per-IP limits and audit rows need the real client address.

    nginx is the only intended client of the backend port. If uvicorn does not
    trust its X-Forwarded-For, every user shares one rate-limit bucket. The
    trusted list must not include the 10.x lab ranges, or a lab container could
    spoof a client address.
    """
    text = (ROOT / "platform" / "backend" / "Dockerfile").read_text(encoding="utf-8")
    assert "--proxy-headers" in text
    assert "--forwarded-allow-ips" in text
    assert "FORWARDED_ALLOW_IPS" in text
    assert "10.0.0.0/8" not in text


def test_nginx_sets_forwarded_for_for_api_requests():
    for name in ("nginx.conf", "nginx-ssl.conf"):
        text = (ROOT / "platform" / "frontend" / name).read_text(encoding="utf-8")
        assert "X-Forwarded-For $proxy_add_x_forwarded_for" in text
        assert "X-Real-IP $remote_addr" in text


def test_docker_socket_proxy_allows_disk_usage_accounting():
    """Admin -> Disk Management calls /system/df through the socket proxy.

    The proxy denies every API section that is not explicitly enabled, so a
    missing SYSTEM flag turns the panel into a 403 instead of a usage summary.
    """
    import yaml

    for name in ("docker-compose.dev.yml", "docker-compose.prod.yml"):
        compose = yaml.safe_load(
            (ROOT / "platform" / name).read_text(encoding="utf-8")
        )
        environment = compose["services"]["docker-socket-proxy"]["environment"]
        assert environment["SYSTEM"] == 1, name
        # Disk accounting must not imply that image builds are allowed.
        assert environment["BUILD"] == 0, name


def test_deploy_inplace_keeps_the_rollback_tag_and_backup_reachable():
    """A retried deploy must not fail the tag guard, and a mode-664 checkout
    must not silently skip the pre-deploy backup or the rollback tag: both
    helpers are invoked through bash, so the guard is -f, not -x."""
    text = (SCRIPTS / "deploy-inplace.sh").read_text(encoding="utf-8")
    assert 'FORCE="$FORCE" bash "$REPO_DIR/scripts/tag-release-images.sh"' in text
    assert '-x "$REPO_DIR/scripts/tag-release-images.sh"' not in text
    assert '-x "$REPO_DIR/scripts/backup-production.sh"' not in text


def test_platform_services_carry_memory_limits():
    """An unbounded container can take the host down; every long-lived service
    has a ceiling that an installer can override per host."""
    expected = (
        "DB_MEM_LIMIT:-8g",
        "VALKEY_MEM_LIMIT:-512m",
        "BACKEND_MEM_LIMIT:-2g",
        "FRONTEND_MEM_LIMIT:-256m",
    )
    for name in ("docker-compose.prod.yml", "docker-compose.dev.yml"):
        text = (ROOT / "platform" / name).read_text(encoding="utf-8")
        for marker in expected:
            assert marker in text, f"{name} is missing {marker}"
