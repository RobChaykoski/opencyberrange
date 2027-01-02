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


def test_peer_manager_runs_unprivileged_with_minimal_capabilities():
    text = (SCRIPTS / "setup-range-server.sh").read_text(encoding="utf-8")
    assert "User=ocr-peer" in text
    assert "Group=ocr-peer" in text
    assert "AmbientCapabilities=CAP_NET_ADMIN CAP_NET_RAW" in text
    assert "CapabilityBoundingSet=CAP_NET_ADMIN CAP_NET_RAW" in text
    assert "groupadd --system ocr-peer" in text
    assert 'chmod 660 "/etc/wireguard/${VPN_INTERFACE}.conf"' in text
    assert 'chgrp ocr-peer "/etc/wireguard/${VPN_INTERFACE}.conf"' in text


def test_lab_isolation_audit_has_no_unsudoed_rangebox_privilege_finding():
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / "audit-lab-isolation.py"), "--json"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert "entrypoint-privilege" not in result.stdout
    # The Calico policy simulator mentions the metadata address only as
    # synthetic evidence text; it must not be flagged as a student target.
    assert "lab-target-management-endpoint" not in result.stdout


def test_monitor_probes_login_instead_of_wiki_redirect():
    text = (SCRIPTS / "monitor-deployment.sh").read_text(encoding="utf-8")
    assert "https://127.0.0.1:8443/login" in text
    assert "https://127.0.0.1:8443/wiki/" not in text


def test_nginx_quiets_source_map_probes():
    for name in ("nginx.conf", "nginx-ssl.conf"):
        text = (ROOT / "platform" / "frontend" / name).read_text(encoding="utf-8")
        assert "location ~* \\.map$ {" in text
        assert "access_log off;" in text


def test_check_links_flags_relative_links_outside_mkdocs_docs_tree(tmp_path):
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "ocr_check_links", SCRIPTS / "check-links.py"
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)

    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    (docs_dir / "index.md").write_text(
        "See [outside](../outside.md).\n", encoding="utf-8"
    )
    (tmp_path / "outside.md").write_text("# Outside\n", encoding="utf-8")
    config = tmp_path / "mkdocs-test.yml"
    config.write_text("docs_dir: docs\nnav:\n  - index.md\n", encoding="utf-8")

    problems = module.check_mkdocs_relative_targets(config)
    assert any("outside the MkDocs docs tree" in item for item in problems)


def test_bunkerweb_workbook_links_to_published_docs_outside_wiki_tree():
    text = (
        ROOT
        / "Workbook"
        / "CH_WAF01_WAF1_BunkerWeb_Edge_Baseline_Tuning"
        / "00_Introduction.md"
    ).read_text(encoding="utf-8")
    assert "../../docs/BUNKERWEB-WAF.md" not in text
    assert (
        "https://github.com/RobChaykoski/opencyberrange/blob/main/docs/BUNKERWEB-WAF.md"
        in text
    )


def test_lab_isolation_audit_flags_management_endpoint_in_declared_targets(tmp_path):
    import json

    lab = tmp_path / "labs" / "Test" / "test-1-1-metadata-target"
    lab.mkdir(parents=True)
    (lab / "docker-compose.yml").write_text(
        "services:\n  target:\n    image: alpine:3.19\n    security_opt:\n"
        "      - no-new-privileges:true\n",
        encoding="utf-8",
    )
    (lab / "lab.yaml").write_text(
        "hostnames:\n  - hostname: 169.254.169.254\n    description: metadata\n",
        encoding="utf-8",
    )
    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS / "audit-lab-isolation.py"),
            "--json",
            "--labs",
            str(tmp_path / "labs"),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1, result.stderr
    payload = json.loads(result.stdout)
    assert any(
        item["check"] == "lab-target-management-endpoint"
        for item in payload["critical"]
    )


def test_post_install_check_uses_python_for_backend_health():
    """The backend image has no curl; the health probe must use Python urllib."""
    text = (SCRIPTS / "verify-upgrade.sh").read_text(encoding="utf-8")
    assert "backend python -c" in text
    assert "urllib.request.urlopen('http://localhost:8000/health'" in text
    assert "exec -T backend curl" not in text


def test_post_install_check_accepts_up_to_date_lab_images():
    text = (SCRIPTS / "verify-upgrade.sh").read_text(encoding="utf-8")
    assert "No labs found to build" in text
    assert "lab prebuild script reports all lab images are current" in text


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


def test_login_spa_route_is_not_shadowed_by_public_login_images():
    """A rebuilt frontend includes public/login/ imagery. Both nginx configs
    must send /login and /login/ to the SPA entry point instead of letting
    try_files hit the static directory and return 403."""
    for name in ("nginx.conf", "nginx-ssl.conf"):
        text = (ROOT / "platform" / "frontend" / name).read_text(encoding="utf-8")
        static_root = text.index("    location / {")
        for header in ("location = /login {", "location = /login/ {"):
            start = text.index(header)
            assert start < static_root, f"{name}: {header} must precede location /"
            block = text[start : text.index("\n    }", start)]
            assert "include /etc/nginx/snippets/security-headers.conf;" in block
            assert "try_files /index.html =404;" in block
            assert 'add_header Cache-Control "no-cache, no-store, must-revalidate";' in block


def test_wiki_landing_redirects_use_named_locations_in_configs_and_generator():
    """The /wiki/ landing page must emit a real Location header on 401/403
    instead of serving /login content under a redirect status, and its
    generator must preserve that after the next wiki rebuild."""
    for name in ("nginx.conf", "nginx-ssl.conf"):
        text = (ROOT / "platform" / "frontend" / name).read_text(encoding="utf-8")
        start = text.index("    location = /wiki/ {")
        block = text[start : text.index("\n    }", start)]
        assert "error_page 401 = @wiki_login;" in block
        assert "error_page 403 = @wiki_denied;" in block
        assert "error_page 401 =302 /login;" not in block
        assert "error_page 403 =302 /login;" not in block

    generator = (ROOT / "tools" / "wiki-gen" / "generate.py").read_text(encoding="utf-8")
    start = generator.index("def build_nginx_index_block():")
    end = generator.index("def build_nginx(all_wikis):", start)
    index_block = generator[start:end]
    assert "error_page 401 = @wiki_login;" in index_block
    assert "error_page 403 = @wiki_denied;" in index_block
    assert "error_page 401 =302 /login;" not in index_block
    assert "error_page 403 =302 /login;" not in index_block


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


def test_deploy_inplace_always_recreates_services_and_verifies_frontend_image():
    """Compose can leave a container on its old image after a local tag rebuild;
    force recreate and fail if the rebuilt frontend image is not the running one."""
    text = (SCRIPTS / "deploy-inplace.sh").read_text(encoding="utf-8")
    assert 'up -d --force-recreate backend frontend' in text
    assert 'FRONTEND_RUNNING_IMAGE' in text
    assert 'FRONTEND_BUILT_IMAGE' in text
    assert 'ocr-frontend is not running the rebuilt image' in text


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


def test_legacy_installer_bounds_its_services():
    """The legacy split layout is generated by install-platform.sh, so a fresh
    install must carry the same memory ceilings as the platform layout."""
    text = (SCRIPTS / "install-platform.sh").read_text(encoding="utf-8")
    for marker in (
        "DB_MEM_LIMIT:-8g",
        "BACKEND_MEM_LIMIT:-2g",
        "FRONTEND_MEM_LIMIT:-256m",
        "VALKEY_MEM_LIMIT:-512m",
    ):
        assert marker in text, marker


def test_deploy_updates_bounds_existing_compose_files():
    """Existing checkouts are patched in place, and the rate-limit service is
    called valkey on the legacy layout and redis on the older one."""
    text = (SCRIPTS / "deploy-updates.sh").read_text(encoding="utf-8")
    assert "patch_memory_limits()" in text
    assert "patch_memory_limits_in()" in text
    assert "valkey:${VALKEY_MEM_LIMIT" in text
    assert "docker-compose.override.yml" in text
    # Only keys at the services' own indent are services; a nested depends_on
    # key named "db" must not be mistaken for the database service.
    assert "services_indent" in text
