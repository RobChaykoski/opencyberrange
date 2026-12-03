"""Address validation for privileged network sinks.

These values are interpolated into `docker run --privileged ... sh -c` and into
WireGuard PostUp hooks. A non-literal must be refused before it can reach a
shell, so the tests assert both the validator and the sinks.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from app.services import docker_manager as docker_manager_module
from app.services.network_validation import require_ip_literal
from app.services.wireguard_manager import WireGuardManager


@pytest.mark.parametrize(
    "value,expected",
    [
        ("10.0.0.5", "10.0.0.5"),
        (" 10.0.0.5 ", "10.0.0.5"),
        ("fd00::5", "fd00::5"),
        ("0.0.0.0", "0.0.0.0"),
    ],
)
def test_accepts_bare_ip_literals(value, expected):
    assert require_ip_literal(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        "",
        None,
        "10.0.0.5/24",
        "10.0.0.5; id",
        "10.0.0.5 && reboot",
        "10.0.0.5\nip link set eth0 down",
        "localhost",
        "example.com",
        "$(reboot)",
        "10.0.0.5:51820",
    ],
)
def test_rejects_anything_that_is_not_a_bare_literal(value):
    with pytest.raises(ValueError):
        require_ip_literal(value, label="WireGuard client IP")


def test_error_names_the_label_and_does_not_echo_a_long_payload():
    payload = "x" * 200
    with pytest.raises(ValueError) as excinfo:
        require_ip_literal(payload, label="client")
    assert "client" in str(excinfo.value)
    assert len(str(excinfo.value)) < 160


class _Query:
    def __init__(self, row):
        self._row = row

    def filter(self, *_args, **_kwargs):
        return self

    def first(self):
        return self._row


class _Session:
    def __init__(self, row):
        self._row = row

    def query(self, *_args, **_kwargs):
        return _Query(self._row)

    def close(self):
        pass


def test_gretap_refuses_an_injected_client_ip_before_running_a_command(monkeypatch):
    row = SimpleNamespace(client_ip="10.0.0.5; touch /tmp/pwned")
    monkeypatch.setattr("app.database.SessionLocal", lambda: _Session(row))

    calls = []

    def fake_run(*args, **kwargs):
        calls.append(args)
        raise AssertionError("subprocess must not run for an invalid address")

    monkeypatch.setattr(docker_manager_module.subprocess, "run", fake_run)

    DockerManager = docker_manager_module.DockerManager
    DockerManager._setup_gretap_mirror(
        SimpleNamespace(client=None), 7, "ocr-lab-net", None
    )

    assert calls == []


def test_wireguard_config_uses_the_validated_address():
    manager = WireGuardManager()
    config = manager.generate_client_config(
        private_key="private",
        client_ip="10.0.0.9",
        server_public_key="public",
        server_endpoint="vpn.example.com:51820",
        allowed_ips="10.0.0.0/24",
    )
    assert "Address = 10.0.0.9/32" in config
    assert "local 10.0.0.9" in config


def test_wireguard_config_refuses_an_injected_client_ip():
    manager = WireGuardManager()
    with pytest.raises(ValueError):
        manager.generate_client_config(
            private_key="private",
            client_ip="10.0.0.9; id",
            server_public_key="public",
            server_endpoint="vpn.example.com:51820",
            allowed_ips="10.0.0.0/24",
        )
