"""The optional BunkerWeb edge stays pinned, hardened, and platform-compatible."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[3]
EDGE = ROOT / "deploy/bunkerweb"
COMPOSE = EDGE / "docker-compose.yml"


def _compose() -> dict:
    return yaml.safe_load(COMPOSE.read_text(encoding="utf-8")) or {}


def _service(name: str) -> dict:
    services = _compose().get("services", {})
    assert name in services, name
    return services[name]


def test_images_are_pinned_by_tag_and_digest():
    for name, tag in (
        ("bunkerweb", "bunkerity/bunkerweb:1.6.20@sha256:"),
        ("bw-scheduler", "bunkerity/bunkerweb-scheduler:1.6.20@sha256:"),
    ):
        image = str(_service(name).get("image") or "")
        assert image.startswith(tag), image
        assert len(image.split("@sha256:", 1)[1]) == 64


def test_bunkerweb_container_is_hardened():
    service = _service("bunkerweb")
    assert service.get("read_only") is True
    assert service.get("cap_drop") == ["ALL"]
    assert "no-new-privileges:true" in service.get("security_opt", [])
    assert service.get("mem_limit")
    assert service.get("pids_limit")
    assert service.get("tmpfs")
    assert service.get("logging", {}).get("driver") == "json-file"


def test_no_host_network_privileged_or_docker_socket():
    for name in ("bunkerweb", "bw-scheduler"):
        service = _service(name)
        assert "network_mode" not in service
        assert "privileged" not in service
        assert "pid" not in service
        assert "ipc" not in service
        for volume in service.get("volumes") or []:
            text = str(volume)
            assert "docker.sock" not in text, text
            assert not text.startswith("/"), text


def test_scheduler_and_instance_networks_are_private():
    compose = _compose()
    networks = compose.get("networks") or {}
    assert networks["bw-universe"]["ipam"]["config"][0]["subnet"] == "172.31.240.0/24"
    assert networks["ocr-edge"]["external"] is True
    assert networks["ocr-edge"]["name"] == "${OCR_NETWORK:-opencyberrange_default}"
    assert _service("bunkerweb")["networks"] == ["bw-universe", "ocr-edge"]
    assert _service("bw-scheduler")["networks"] == ["bw-universe"]
    assert _service("bunkerweb")["ports"] == [
        "${BUNKERWEB_HTTP_PORT:-18080}:8080/tcp",
        "${BUNKERWEB_HTTPS_PORT:-18443}:8443/tcp",
    ]


def test_api_token_is_required_and_shared():
    anchor = _compose()["x-bunkerweb-env"]
    assert anchor["API_TOKEN"] == "${BUNKERWEB_API_TOKEN:?set BUNKERWEB_API_TOKEN (openssl rand -hex 32)}"
    assert "127.0.0.0/8" in anchor["API_WHITELIST_IP"]
    assert "172.31.240.0/24" in anchor["API_WHITELIST_IP"]
    # Compose YAML merges the anchor at parse time, so both services carry it.
    for name in ("bunkerweb", "bw-scheduler"):
        assert _service(name)["environment"]["API_TOKEN"] == anchor["API_TOKEN"]


def test_scheduler_settings_fit_the_platform():
    env = _service("bw-scheduler")["environment"]
    assert env["SERVER_NAME"] == "${SERVER_NAME:?set SERVER_NAME to the public platform hostname}"
    assert env["REVERSE_PROXY_HOST"] == "${OCR_UPSTREAM:-https://frontend:443}"
    assert env["REVERSE_PROXY_WS"] == "yes"
    assert env["REVERSE_PROXY_BUFFERING"] == "no"
    assert env["REVERSE_PROXY_REQUEST_BUFFERING"] == "no"
    assert env["REVERSE_PROXY_READ_TIMEOUT"] == "3600s"
    assert env["REVERSE_PROXY_SEND_TIMEOUT"] == "3600s"
    assert env["REVERSE_PROXY_SSL_VERIFY"] == "no"
    assert env["MAX_CLIENT_SIZE"] == "${BUNKERWEB_MAX_CLIENT_SIZE:-520m}"
    methods = set(str(env["ALLOWED_METHODS"]).split("|"))
    assert {"GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "HEAD", "QUERY"} <= methods
    # Defaults must be safe: detect-only, no overlapping bans/limits, no telemetry.
    assert env["SECURITY_MODE"] == "${BUNKERWEB_SECURITY_MODE:-detect}"
    assert env["MODSECURITY_SEC_RULE_ENGINE"] == "${BUNKERWEB_MODSEC_ENGINE:-DetectionOnly}"
    assert env["USE_BAD_BEHAVIOR"] == "no"
    assert env["USE_ANTIBOT"] == "no"
    assert env["USE_LIMIT_REQ"] == "no"
    assert env["USE_BUNKERNET"] == "no"
    assert env["SEND_ANONYMOUS_REPORT"] == "no"
    assert env["USE_GZIP"] == "no"
    assert env["USE_CLIENT_CACHE"] == "no"
    assert env["AUTO_LETS_ENCRYPT"] == "no"
    assert env["GENERATE_SELF_SIGNED_SSL"] == "yes"
    assert env["USE_MODSECURITY"] == "yes"
    assert env["USE_MODSECURITY_CRS"] == "yes"
    assert env["MODSECURITY_CRS_VERSION"] == "4"


def test_env_template_keeps_detect_defaults_and_placeholders():
    text = (EDGE / ".env.example").read_text(encoding="utf-8")
    assert "SERVER_NAME=labs.example.com" in text
    assert "OCR_NETWORK=opencyberrange_default" in text
    assert "BUNKERWEB_SECURITY_MODE=detect" in text
    assert "BUNKERWEB_MODSEC_ENGINE=DetectionOnly" in text
    assert "BUNKERWEB_HTTP_PORT=18080" in text
    assert "BUNKERWEB_HTTPS_PORT=18443" in text
    assert "openssl rand -hex 32" in text


def test_compose_file_renders_with_docker_compose_when_available():
    if not shutil.which("docker"):
        pytest.skip("docker CLI is not available")
    env = {
        **os.environ,
        "SERVER_NAME": "labs.example.test",
        "BUNKERWEB_API_TOKEN": "test-token-value",
        "OCR_NETWORK": "opencyberrange_default",
    }
    if shutil.which("docker"):
        probe = subprocess.run(
            ["docker", "compose", "version"], capture_output=True, text=True, check=False, env=env
        )
        if probe.returncode != 0:
            pytest.skip("docker compose plugin is not available")
    result = subprocess.run(
        ["docker", "compose", "-f", str(COMPOSE), "config"],
        cwd=EDGE,
        capture_output=True,
        text=True,
        check=False,
        env=env,
    )
    assert result.returncode == 0, result.stderr
    assert "ocr-bunkerweb" in result.stdout
    assert "172.31.240.0/24" in result.stdout
