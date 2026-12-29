"""Regression checks for the security-review hardening."""

import inspect
import re

import pytest
from starlette.requests import Request

from app.auth import (
    get_current_active_user,
    get_current_admin_user,
    get_current_instructor_user,
    get_current_user,
)
from app.routers.labs import _client_ip
from app.services.db_integrity import LEDGER_TABLES
from app.services.docker_manager import (
    DockerManager,
    lab_egress_rule_specs,
    validate_lab_compose,
)
from app.services.erasure import _OPTIONAL_USER_REFERENCES


def test_client_ip_uses_uvicorn_sanitised_address():
    request = Request(
        {
            "type": "http",
            "client": ("203.0.113.9", 12345),
            "headers": [(b"x-forwarded-for", b"198.51.100.7, 203.0.113.9")],
        }
    )

    assert _client_ip(request) == "203.0.113.9"


def test_auth_dependencies_run_in_the_threadpool():
    for dependency in (
        get_current_user,
        get_current_active_user,
        get_current_admin_user,
        get_current_instructor_user,
    ):
        assert not inspect.iscoroutinefunction(dependency), dependency.__name__


@pytest.mark.parametrize(
    "service",
    [
        {"privileged": True},
        {"network_mode": "host"},
        {"pid": "host"},
        {"ipc": "container:other"},
        {"uts": "host"},
        {"cgroup": "host"},
        {"volumes": ["/var/run/docker.sock:/var/run/docker.sock"]},
        {"volumes": ["../../etc:/etc"]},
        {"volumes": [{"type": "bind", "source": "/", "target": "/host"}]},
        {"devices": ["/dev/sda:/dev/sda"]},
        {"cap_add": ["SYS_ADMIN"]},
        {"security_opt": ["seccomp=unconfined"]},
        {"security_opt": ["apparmor=unconfined"]},
        {"sysctls": {"kernel.core_pattern": "|/bin/sh"}},
        {"extends": {"file": "other.yml", "service": "target"}},
        {"env_file": "/etc/passwd"},
        {"env_file": {"path": "/etc/passwd"}},
        {"build": {"context": "/"}},
    ],
)
def test_compose_guard_rejects_host_escape_features(service):
    with pytest.raises(ValueError):
        validate_lab_compose({"services": {"target": service}}, "test-lab")


@pytest.mark.parametrize(
    "compose",
    [
        {
            "volumes": {
                "data": {
                    "driver": "local",
                    "driver_opts": {"type": "none", "o": "bind", "device": "/"},
                }
            }
        },
        {"volumes": {"data": {"external": True}}},
        {"networks": {"default": {"external": True}}},
        {"include": ["other.yml"]},
        {"secrets": {"host": {"file": "/etc/shadow"}}},
    ],
)
def test_compose_guard_rejects_unsafe_top_level_blocks(compose):
    with pytest.raises(ValueError):
        validate_lab_compose(
            {"services": {"target": {"image": "alpine"}}, **compose},
            "test-lab",
        )


@pytest.mark.parametrize(
    "volume",
    [
        "./containers/sim/fixture.json:/app/fixture.json:ro",
        "containers/sim/fixture.json:/app/fixture.json:ro",
        "${HOME}/.ssh:/root/.ssh:ro",
        "${LABS_HOST_PATH}/../../etc:/etc:ro",
        {"type": "bind", "source": "config", "target": "/config"},
    ],
)
def test_compose_guard_rejects_unresolvable_host_binds(volume):
    with pytest.raises(ValueError):
        validate_lab_compose(
            {"services": {"target": {"volumes": [volume]}}}, "test-lab"
        )


def test_compose_guard_allows_host_labs_binds_and_net_admin():
    validate_lab_compose(
        {
            "volumes": {"ldap_data": None},
            "networks": {"control": {"internal": True}},
            "services": {
                "target": {
                    "volumes": [
                        "${LABS_HOST_PATH}/Detection/test-lab/containers/target/config:/config:ro",
                        "ldap_data:/var/lib/ldap",
                    ],
                    "cap_add": ["NET_ADMIN", "NET_RAW"],
                    "security_opt": ["no-new-privileges:true"],
                    "sysctls": {"net.ipv4.ip_forward": "1"},
                }
            },
        },
        "test-lab",
    )


def test_lab_egress_has_no_cross_lab_accept():
    sources = DockerManager._EGRESS_SOURCES
    specs = lab_egress_rule_specs(sources, ["10.100.1.254"], "5700,5900")
    for src in sources:
        for dst in sources:
            assert f"-s {src} -d {dst} -j ACCEPT" not in specs
    for src in sources:
        assert f"-s {src} -j DROP" in specs
        assert f"-s {src} -d 10.150.0.0/24 -j ACCEPT" in specs
    assert any("ESTABLISHED,RELATED" in spec for spec in specs)


def test_lab_subnet_lists_stay_in_sync():
    # Adding an allocator range in one list but not the others silently leaves
    # that range out of the host-LAN, inbound, or egress rule set.
    assert set(DockerManager._EGRESS_SOURCES) == set(DockerManager._LAB_SUBNETS)
    assert set(DockerManager._PROTECTED_SUBNETS) - {"10.150.0.0/24"} == set(
        DockerManager._LAB_SUBNETS
    )


def test_rangebox_entrypoint_limits_vnc_to_proxy_network():
    from pathlib import Path

    text = (
        Path(__file__).resolve().parents[3] / "RangeBox" / "entrypoint.sh"
    ).read_text(encoding="utf-8")
    assert "restrict_vnc" in text
    assert "10.200.0.0/16" in text
    assert '--dport "${NOVNC_PORT}" -j DROP' in text


def test_sql_identifier_lists_are_fixed_constants():
    identifier = re.compile(r"^[a-z][a-z0-9_]*$")
    for table, column, action in _OPTIONAL_USER_REFERENCES:
        assert identifier.fullmatch(table), table
        assert identifier.fullmatch(column), column
        assert action in {"delete", "null"}, action
    for table in LEDGER_TABLES:
        assert identifier.fullmatch(table), table


def test_lab_services_get_default_process_and_capability_limits():
    assert DockerManager.LAB_PIDS_LIMIT <= 1024
    assert "SYS_ADMIN" in DockerManager.LAB_DEFAULT_CAP_DROP
    assert "SYS_PTRACE" in DockerManager.LAB_DEFAULT_CAP_DROP
    assert "SETUID" not in DockerManager.LAB_DEFAULT_CAP_DROP
    assert "SETGID" not in DockerManager.LAB_DEFAULT_CAP_DROP


def test_default_limits_place_pids_where_compose_expects_them():
    plain_override = {}
    DockerManager._apply_default_service_limits({}, plain_override)
    assert plain_override["pids_limit"] == DockerManager.LAB_PIDS_LIMIT
    assert "deploy" not in plain_override

    deploy_override = {}
    DockerManager._apply_default_service_limits(
        {"deploy": {"resources": {"limits": {"cpus": "0.5"}}}},
        deploy_override,
    )
    assert "pids_limit" not in deploy_override
    assert (
        deploy_override["deploy"]["resources"]["limits"]["pids"]
        == DockerManager.LAB_PIDS_LIMIT
    )


def test_default_limits_do_not_override_explicit_lab_values():
    svc_cfg = {
        "mem_limit": "2g",
        "cpus": 2,
        "pids_limit": 9000,
        "cap_drop": ["ALL"],
    }
    override = {}
    DockerManager._apply_default_service_limits(svc_cfg, override)
    assert override == {}
