"""Manifest and harness contract tests (no Docker required)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / "scripts"


def _load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / filename)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


generator = _load("generate_lab_manifests", "generate-lab-manifests.py")
harness = _load("lab_harness", "lab_harness.py")


def test_expected_services_parses_ports_without_head_or_shell_flags():
    steps = [
        {"command": "nc -z -w 5 {target.target} 22 && echo 'port_open'"},
        {"command": "nc -w 5 {target.target} 22 </dev/null | head -1"},
        {"command": "nmap -Pn -n -p 22,80 -sV {target.target} 2>&1"},
        {"command": "curl -s http://{target.web}:8080/flag"},
    ]

    services = generator._expected_services(steps)

    assert services == [
        {"port": 22, "protocol": "tcp"},
        {"port": 80, "protocol": "tcp"},
        {"port": 8080, "protocol": "tcp"},
    ]


def test_expected_services_skips_negative_probes():
    """A step that proves a port is closed must not declare it as a service.

    Regression: metasploit-2-3 asserted 9000 was closed while the manifest
    declared it expected, so the harness waited for a port the lab keeps shut.
    """
    steps = [
        {"command": "nc -w 5 {target.target} 22 </dev/null | head -1", "expect": "SSH"},
        {
            "command": "nc -z -w 3 {target.target} 9000 && echo open || echo closed",
            "expect": "closed",
        },
        {"command": "nc -z -w 3 {target.target} 445 && echo blocked", "expect": "blocked"},
    ]

    services = generator._expected_services(steps)

    assert services == [{"port": 22, "protocol": "tcp"}]


def test_expected_services_parses_every_nc_in_a_compound_command():
    steps = [
        {
            "command": "nc -z -w 5 {target.target} 139 && nc -z -w 5 {target.target} 445 && echo smb_open",
            "expect": "smb_open",
        }
    ]

    services = generator._expected_services(steps)

    assert services == [
        {"port": 139, "protocol": "tcp"},
        {"port": 445, "protocol": "tcp"},
    ]


def test_memory_parser_handles_compose_units():
    assert generator._parse_memory_mb("512M") == 512
    assert generator._parse_memory_mb("1G") == 1024
    assert generator._parse_memory_mb("256MiB") == 256
    assert generator._parse_memory_mb(None) is None


def test_resolve_command_substitutes_target_credential_and_flag():
    resolved, problems = harness.resolve_command(
        "sshpass -p '{cred.analyst.pass}' ssh {cred.analyst.user}@{target.analyst} cat {flag}",
        {"analyst": "10.10.10.5"},
        {"analyst": {"user": "analyst", "pass": "Secret#1"}},
        "OCR{test}",
    )

    assert problems == []
    assert resolved == "sshpass -p 'Secret#1' ssh analyst@10.10.10.5 cat OCR{test}"


def test_resolve_command_reports_unknown_placeholders():
    resolved, problems = harness.resolve_command(
        "nc {target.missing} 22", {}, {}, ""
    )

    assert "{target.missing}" in resolved
    assert problems


def test_manifest_validation_rejects_missing_keys(tmp_path):
    errors = harness.validate_manifest({}, tmp_path / "bad.yaml")
    assert errors
    assert "missing keys" in errors[0]


def test_generated_manifest_contract_smoke():
    manifest = harness.load_manifest(
        ROOT / "platform/tester/manifests/linux-1-1-ssh-service-detection.yaml"
    )

    assert manifest["expected_flag"] == "{flag}"
    assert manifest["expected_flag_count"] == 1
    assert {"port": 22, "protocol": "tcp"} in manifest["expected_services"]
    assert manifest["solver"]["steps"]
    assert "control-plane" in manifest["forbidden_networks"]
    assert manifest["max_memory_mb"] > 0
    assert manifest["max_cpu"] > 0


def test_pending_health_distinguishes_starting_unhealthy_and_none(monkeypatch):
    """A container healthcheck is a readiness signal; a TCP forward is not.

    Regression: the harness started probing ports while a QEMU guest was still
    booting, and a forwarder accepted the connection before the service behind
    it was up.
    """

    class Result:
        def __init__(self, status: str):
            self.returncode = 0
            self.stdout = status

    containers = [{"Id": "abc", "Name": "/lab-target-1"}]

    monkeypatch.setattr(harness, "_run", lambda *a, **k: Result("starting\n"))
    assert harness._pending_health(containers) == (["lab-target-1:starting"], [])

    monkeypatch.setattr(harness, "_run", lambda *a, **k: Result("unhealthy\n"))
    assert harness._pending_health(containers) == ([], ["lab-target-1"])

    monkeypatch.setattr(harness, "_run", lambda *a, **k: Result("healthy\n"))
    assert harness._pending_health(containers) == ([], [])

    monkeypatch.setattr(harness, "_run", lambda *a, **k: Result("none\n"))
    assert harness._pending_health(containers) == ([], [])


def test_isolation_ignores_lab_slug_words_in_its_own_network():
    """A lab slug may contain a forbidden word without violating isolation.

    Regression: metasploit-2-2-database-credentials owns
    ``<project>_default``, and the old substring check matched ``database`` in
    the project name.
    """

    project = "ocr-harness-metasploit-2-2-database-credentials-1-123"
    forbidden = ["control-plane", "database", "other-learners"]
    own = {
        "Config": {"Labels": {"com.docker.compose.service": "target"}},
        "HostConfig": {},
        "NetworkSettings": {"Networks": {f"{project}_default": {}}},
    }
    shared = {
        "Config": {"Labels": {"com.docker.compose.service": "target"}},
        "HostConfig": {},
        "NetworkSettings": {"Networks": {"database": {}}},
    }

    assert harness._check_isolation([own], project, forbidden).passed

    blocked = harness._check_isolation([shared], project, forbidden)
    assert not blocked.passed
    assert "forbidden network database" in blocked.detail

