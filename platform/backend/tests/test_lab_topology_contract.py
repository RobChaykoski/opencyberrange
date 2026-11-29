"""Contract tests for scripts/check-lab-topology.py."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[3]
SCRIPT = REPO / "scripts" / "check-lab-topology.py"


def _module():
    spec = importlib.util.spec_from_file_location("check_lab_topology", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _write_lab(tmp_path: Path, topology: dict, compose: dict) -> Path:
    lab = tmp_path / "lab"
    lab.mkdir()
    (lab / "lab.yaml").write_text(
        yaml.safe_dump({"topology": topology}), encoding="utf-8"
    )
    (lab / "docker-compose.yml").write_text(
        yaml.safe_dump(compose), encoding="utf-8"
    )
    return lab / "lab.yaml"


def _node(node_id: str, offset: str, node_type: str = "server") -> dict:
    return {
        "id": node_id,
        "label": node_id,
        "type": node_type,
        "ip_offset": offset,
    }


def _compose_marked(*, host_b_on_default: bool = False, drop_bc: bool = False) -> dict:
    host_b_networks = ["tier-ab", "tier-bc"]
    if host_b_on_default:
        host_b_networks.append("default")
    compose = {
        "x-ocr-enforce-topology": True,
        "services": {
            "host-a": {
                "labels": {"ip_offset": "15"},
                "networks": ["default", "tier-ab"],
            },
            "host-b": {
                "labels": {"ip_offset": "32", "ocr_lab_net": "false"},
                "networks": host_b_networks,
            },
            "host-c": {
                "labels": {"ip_offset": "48", "ocr_lab_net": "false"},
                "networks": ["tier-bc"],
            },
        },
        "networks": {"tier-ab": {}, "tier-bc": {}},
    }
    if drop_bc:
        compose["services"]["host-b"]["networks"] = ["tier-ab"]
        compose["services"]["host-c"]["networks"] = ["tier-cd"]
        compose["networks"]["tier-cd"] = {}
    return compose


def _topology() -> dict:
    return {
        "nodes": [
            _node("host-a", "15", "workstation"),
            _node("host-b", "32"),
            _node("host-c", "48"),
        ],
        "edges": [
            {"from": "attacker", "to": "host-a", "label": "ssh", "access": "direct"},
            {"from": "host-a", "to": "host-b", "label": "ssh", "access": "internal"},
            {"from": "host-b", "to": "host-c", "label": "http", "access": "internal"},
        ],
    }


def test_tree_passes_the_structural_gate():
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--check"],
        cwd=REPO,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


def test_enforced_lab_maps_protected_nodes_without_offsets(tmp_path):
    """Off-bridge services claim no address, so the node is matched by name."""
    module = _module()
    compose = _compose_marked()
    del compose["services"]["host-b"]["labels"]["ip_offset"]
    del compose["services"]["host-c"]["labels"]["ip_offset"]

    findings, result = module.check_lab(_write_lab(tmp_path, _topology(), compose))
    assert findings == []
    assert result.enforced


def test_enforced_lab_has_no_findings(tmp_path):
    module = _module()
    findings, result = module.check_lab(_write_lab(tmp_path, _topology(), _compose_marked()))
    assert findings == []
    assert len(result.enforced) == 2
    assert result.unenforced == []


def test_protected_service_on_student_net_is_rejected(tmp_path):
    module = _module()
    findings, _ = module.check_lab(
        _write_lab(tmp_path, _topology(), _compose_marked(host_b_on_default=True))
    )
    kinds = {finding.kind for finding in findings}
    assert "protected-on-student-net" in kinds


def test_disconnected_tier_is_rejected(tmp_path):
    module = _module()
    findings, _ = module.check_lab(
        _write_lab(tmp_path, _topology(), _compose_marked(drop_bc=True))
    )
    kinds = {finding.kind for finding in findings}
    assert "single-member-tier" in kinds or "unreachable-service" in kinds


def test_unmarked_lab_is_audited_not_forced(tmp_path):
    module = _module()
    compose = _compose_marked()
    compose.pop("x-ocr-enforce-topology")
    findings, result = module.check_lab(_write_lab(tmp_path, _topology(), compose))
    assert not any(f.kind == "protected-on-student-net" for f in findings)
    # host-b is isolated, but its tier networks contain a peer and a path, so
    # the claim counts as enforced by the audit.
    assert len(result.enforced) == 2


def test_structural_errors_are_reported(tmp_path):
    module = _module()
    topology = _topology()
    topology["nodes"].append(_node("host-b", "99"))
    topology["edges"].append(
        {"from": "host-a", "to": "ghost", "label": "x", "access": "teleport"}
    )
    findings, _ = module.check_lab(_write_lab(tmp_path, topology, _compose_marked()))
    kinds = {finding.kind for finding in findings}
    assert "duplicate-node" in kinds
    assert "unknown-edge-target" in kinds
    assert "bad-access" in kinds
