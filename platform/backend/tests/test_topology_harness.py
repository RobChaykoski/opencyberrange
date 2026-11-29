"""Plan-level checks for the topology harness (Release 7 pilot).

The runtime probe needs Docker; these tests pin the expectations the probe
compares against, so a topology edit that changes reachability is visible
without a live project.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts" / "topology_harness.py"

spec = importlib.util.spec_from_file_location("topology_harness", SCRIPT)
harness = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = harness
spec.loader.exec_module(harness)


def _lab(slug: str):
    lab_dir = harness.find_lab(slug)
    return harness.load_lab(lab_dir)


def test_three_hop_pivot_plan_denies_the_protected_tiers():
    lab, compose = _lab("linux-4-3-three-hop-pivot")
    plan = harness.build_plan("linux-4-3-three-hop-pivot", lab, compose)

    denials = {
        (check["target"], check["port"])
        for check in plan["checks"]
        if check["context"] == "default" and check["expect"] == "blocked"
    }
    assert denials == {("host-b", 22), ("host-c", 8080)}

    allowed = {
        (check["target"], check["port"])
        for check in plan["checks"]
        if check["context"] == "default" and check["expect"] == "open"
    }
    assert ("host-a", 22) in allowed


def test_internal_edges_produce_positive_checks():
    lab, compose = _lab("linux-4-3-three-hop-pivot")
    plan = harness.build_plan("linux-4-3-three-hop-pivot", lab, compose)

    positives = [check for check in plan["checks"] if check["why"].endswith("is internal")]
    assert len(positives) == 2
    targets = {(check["target"], check["port"]) for check in positives}
    assert targets == {("host-b", 22), ("host-c", 8080)}


def test_converted_lab_probes_positives_from_tier_networks():
    lab, compose = _lab("linux-4-3-three-hop-pivot")
    plan = harness.build_plan("linux-4-3-three-hop-pivot", lab, compose)
    positives = [check for check in plan["checks"] if check["why"].endswith("is internal")]
    assert {check["context"] for check in positives} == {
        "tier:tier-ab",
        "tier:tier-ab,tier-bc",
    }


def test_pilot_is_marked_and_protected_hosts_stay_off_the_student_bridge():
    _lab_file, compose = _lab("linux-4-3-three-hop-pivot")
    assert compose.get("x-ocr-enforce-topology") is True
    definitions = compose["services"]
    assert "default" in harness.service_networks(compose, "host-a")
    assert "default" not in harness.service_networks(compose, "host-b")
    assert "default" not in harness.service_networks(compose, "host-c")
    assert definitions["host-b"]["labels"]["ocr_lab_net"] == "false"


def test_credential_pivot_is_enforced_behind_the_web_server():
    lab, compose = _lab("linux-4-1-credential-pivot-attack")
    plan = harness.build_plan("linux-4-1-credential-pivot-attack", lab, compose)

    assert plan["enforced"] is True
    assert plan["direct"] == ["webserver"]
    denials = {
        (check["target"], check["port"])
        for check in plan["checks"]
        if check["context"] == "default" and check["expect"] == "blocked"
    }
    assert denials == {("dbserver", 22)}
    positives = [check for check in plan["checks"] if check["why"].endswith("is internal")]
    assert {check["context"] for check in positives} == {"tier:tier-db"}


def test_plans_cover_every_protected_node():
    errors = []
    for plan in harness.all_plans():
        errors.extend(harness.check_plan(plan))
    assert errors == []


def test_probe_command_uses_nc_and_reports_both_outcomes():
    check = harness.Check("default", "host-b", 22, "blocked", "test")
    command = harness.probe_command([check])
    assert "nc -z -w 2 host-b 22" in command
    assert "OPEN host-b 22" in command
    assert "BLOCKED host-b 22" in command


def test_convertible_lab_keeps_its_manifest_contract():
    lab, _compose = _lab("linux-4-3-three-hop-pivot")
    node_ids = {node["id"] for node in lab["topology"]["nodes"]}
    assert {"host-a", "host-b", "host-c"} <= node_ids
    assert (harness.find_lab("linux-4-3-three-hop-pivot") / "docker-compose.yml").is_file()


def test_lab_yaml_still_parses_after_the_harness_reads_it():
    for plan in harness.all_plans()[:5]:
        path = harness.find_lab(plan["slug"]) / "lab.yaml"
        assert isinstance(yaml.safe_load(path.read_text(encoding="utf-8")), dict)
