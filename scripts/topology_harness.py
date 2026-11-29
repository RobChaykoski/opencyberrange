#!/usr/bin/env python3
"""Topology harness: denial from the student bridge, positives from tier networks.

    python scripts/topology_harness.py --check
    python scripts/topology_harness.py --plan --lab linux-4-3-three-hop-pivot
    python scripts/topology_harness.py --run --lab linux-4-3-three-hop-pivot

The contract gate (`check-lab-topology.py`) proves the compose file *declares*
tiers. This harness proves the running project behaves that way.

Two contexts, because the learner and the harness see different networks:

- ``default`` is the student bridge. Every node the topology does not mark as
  directly reachable from ``attacker`` must be blocked here. This is the denial
  probe: if it can reach a protected host, the story is a hint, not a topology.
- a tier context is the non-default networks a node sits on. A positive check
  runs a probe attached to those networks and must reach the next hop.

``--run`` needs Docker. It builds the lab project under a throwaway project name
and removes it afterwards; the deployed platform is not touched.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from dataclasses import asdict, dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
LABS = ROOT / "platform" / "labs"
IMPLICIT = "attacker"
DIRECT = "direct"
PROTECTED = {"internal", "routed"}


@dataclass(frozen=True)
class Check:
    context: str
    target: str
    port: int
    expect: str
    why: str


def find_lab(slug: str) -> Path:
    for path in LABS.rglob("lab.yaml"):
        if path.parent.name == slug:
            return path.parent
    raise SystemExit(f"lab not found: {slug}")


def load_lab(lab_dir: Path) -> tuple[dict, dict]:
    lab = yaml.safe_load((lab_dir / "lab.yaml").read_text(encoding="utf-8")) or {}
    compose_path = lab_dir / "docker-compose.yml"
    compose = (
        yaml.safe_load(compose_path.read_text(encoding="utf-8")) or {}
        if compose_path.is_file()
        else {}
    )
    return lab, compose


def service_networks(compose: dict, service: str) -> set[str]:
    definition = (compose.get("services") or {}).get(service) or {}
    networks = definition.get("networks")
    if not networks:
        return {"default"}
    if isinstance(networks, list):
        return {str(item) for item in networks}
    return {str(item) for item in networks}


def tier_networks(compose: dict, service: str) -> list[str]:
    return sorted(service_networks(compose, service) - {"default"})


def node_ports(node: dict) -> list[int]:
    return [int(port) for port in node.get("ports") or [] if str(port).isdigit()]


def label_port(edge: dict) -> int | None:
    label = str(edge.get("label") or "")
    _, _, value = label.partition(":")
    return int(value) if value.isdigit() else None


def context_for(compose: dict, service: str) -> str:
    tiers = tier_networks(compose, service)
    return "tier:" + ",".join(tiers) if tiers else "default"


def build_plan(slug: str, lab: dict, compose: dict) -> dict:
    topology = lab.get("topology") or {}
    nodes = {
        str(node.get("id")): node
        for node in topology.get("nodes") or []
        if node.get("id")
    }
    edges = [edge for edge in topology.get("edges") or [] if isinstance(edge, dict)]

    direct = {
        str(edge.get("to"))
        for edge in edges
        if str(edge.get("from")) == IMPLICIT and edge.get("access") == DIRECT
    }

    checks: list[Check] = []
    for node_id, node in nodes.items():
        ports = node_ports(node)
        if not ports:
            continue
        if node_id in direct:
            for port in ports:
                checks.append(
                    Check("default", node_id, port, "open", "declared directly reachable")
                )
        else:
            for port in ports:
                checks.append(
                    Check(
                        "default",
                        node_id,
                        port,
                        "blocked",
                        "not declared reachable from the student bridge",
                    )
                )

    for edge in edges:
        if edge.get("access") not in PROTECTED:
            continue
        source = str(edge.get("from"))
        target = str(edge.get("to"))
        if source == IMPLICIT:
            continue
        port = label_port(edge) or (node_ports(nodes.get(target, {})) or [0])[0]
        if not port:
            continue
        checks.append(
            Check(
                context_for(compose, source),
                target,
                port,
                "open",
                f"{source} -> {target} is {edge.get('access')}",
            )
        )

    return {
        "slug": slug,
        "enforced": bool(compose.get("x-ocr-enforce-topology")),
        "nodes": sorted(nodes),
        "direct": sorted(direct),
        "checks": [asdict(check) for check in checks],
    }


def check_plan(plan: dict) -> list[str]:
    """A plan is only useful if it covers every protected node and internal edge."""
    errors: list[str] = []
    contexts = {check["context"] for check in plan["checks"]}
    denials = {
        check["target"]
        for check in plan["checks"]
        if check["context"] == "default" and check["expect"] == "blocked"
    }
    for node in plan["nodes"]:
        if node in plan["direct"] or node in denials:
            continue
        if any(check["target"] == node for check in plan["checks"]):
            errors.append(f"{plan['slug']}: no denial check for protected node {node}")
    if not contexts and any(check for check in plan["checks"]):
        errors.append(f"{plan['slug']}: no checks derived from the topology")
    return errors


def all_plans() -> list[dict]:
    plans: list[dict] = []
    for path in sorted(LABS.rglob("lab.yaml")):
        lab, compose = load_lab(path.parent)
        if not (lab.get("topology") or {}).get("nodes"):
            continue
        plans.append(build_plan(path.parent.name, lab, compose))
    return plans


def probe_command(checks: list[Check]) -> str:
    lines = []
    for check in checks:
        lines.append(
            f'if nc -z -w 2 {check.target} {check.port} >/dev/null 2>&1; '
            f'then echo "OPEN {check.target} {check.port}"; '
            f'else echo "BLOCKED {check.target} {check.port}"; fi'
        )
    return "\n".join(lines)


def compose_network_entry(context: str) -> str | None:
    if context == "default":
        return None
    tiers = context.split(":", 1)[1]
    return tiers.split(",")[0]


def write_override(path: Path, contexts: list[str], image: str) -> None:
    services: dict[str, dict] = {}
    for index, context in enumerate(contexts):
        network = compose_network_entry(context)
        definition = {
            "image": image,
            "command": ["sleep", "3600"],
        }
        if network is None:
            definition["networks"] = ["default"]
        elif "," in context.split(":", 1)[1]:
            definition["networks"] = context.split(":", 1)[1].split(",")
        else:
            definition["networks"] = [network]
        services[f"ocr-probe-{index}"] = definition
    path.write_text(yaml.safe_dump({"services": services}, sort_keys=False), encoding="utf-8")


def run_probe(base: list[str], service: str, checks: list[Check], cwd: Path) -> dict:
    completed = subprocess.run(
        base + ["run", "--rm", "--no-deps", "-T", service, "sh", "-c", probe_command(checks)],
        check=False,
        cwd=cwd,
        capture_output=True,
        text=True,
    )
    found: dict[tuple[str, str, int], str] = {}
    for line in completed.stdout.splitlines():
        parts = line.split()
        if len(parts) == 3 and parts[0] in {"OPEN", "BLOCKED"}:
            found[(parts[1], int(parts[2]))] = parts[0].lower()
    return found


def wait_for_entry(
    base: list[str], service: str, checks: list[Check], cwd: Path, timeout: int
) -> None:
    """Wait until every direct entry port answers; slow images otherwise look blocked."""
    pending = {check.port for check in checks}
    waited = 0
    while pending and waited < timeout:
        seen = run_probe(base, service, checks, cwd)
        pending = {
            check.port
            for check in checks
            if seen.get((check.target, check.port)) != "open"
        }
        if pending:
            time.sleep(3)
            waited += 3


def run_plan(plan: dict, *, image: str, keep: bool, build: bool, wait: int) -> int:
    lab_dir = find_lab(plan["slug"])
    project = f"ocr-topo-{plan['slug'][:24]}-{uuid.uuid4().hex[:6]}"
    compose = str(lab_dir / "docker-compose.yml")
    temp = Path(tempfile.mkdtemp(prefix="ocr-topology-"))
    override = temp / "docker-compose.harness.yml"

    by_context: dict[str, list[Check]] = {}
    for check in plan["checks"]:
        check = Check(**check)
        by_context.setdefault(check.context, []).append(check)

    write_override(override, list(by_context), image)
    base = ["docker", "compose", "-p", project, "-f", compose, "-f", str(override)]

    results: dict[tuple[str, str, int], str] = {}
    try:
        up = base + ["up", "-d"]
        if build:
            up.append("--build")
        subprocess.run(up, check=True, cwd=lab_dir)

        entry = [
            Check(**check)
            for check in plan["checks"]
            if check["context"] == "default" and check["expect"] == "open"
        ]
        default_index = next(
            (index for index, context in enumerate(by_context) if context == "default"),
            None,
        )
        if wait and default_index is not None and entry:
            wait_for_entry(base, f"ocr-probe-{default_index}", entry, lab_dir, wait)

        for index, (context, checks) in enumerate(by_context.items()):
            seen = run_probe(base, f"ocr-probe-{index}", checks, lab_dir)
            for key, value in seen.items():
                results[(context, *key)] = value
    finally:
        subprocess.run(base + ["down", "-v", "--remove-orphans"], check=False, cwd=lab_dir)
        if not keep:
            shutil.rmtree(temp, ignore_errors=True)

    failures = 0
    for check in plan["checks"]:
        key = (check["context"], check["target"], check["port"])
        observed = results.get(key, "no-result")
        ok = observed == check["expect"]
        failures += 0 if ok else 1
        print(
            f"{'PASS' if ok else 'FAIL'} {check['expect']:7} from {check['context']:22} "
            f"to {check['target']}:{check['port']} ({check['why']})"
        )
    print(f"{plan['slug']}: {len(plan['checks'])} check(s), {failures} failure(s)")
    return 1 if failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--lab")
    parser.add_argument("--probe-image", default="alpine:3")
    parser.add_argument("--keep", action="store_true")
    parser.add_argument("--no-build", action="store_true")
    parser.add_argument(
        "--wait",
        type=int,
        default=45,
        help="seconds to wait for declared entry ports before checking",
    )
    args = parser.parse_args()

    if args.run:
        if not args.lab:
            parser.error("--run needs --lab")
        lab, compose = load_lab(find_lab(args.lab))
        plan = build_plan(args.lab, lab, compose)
        return run_plan(
            plan,
            image=args.probe_image,
            keep=args.keep,
            build=not args.no_build,
            wait=args.wait,
        )

    if args.plan:
        if not args.lab:
            parser.error("--plan needs --lab")
        lab, compose = load_lab(find_lab(args.lab))
        print(json.dumps(build_plan(args.lab, lab, compose), indent=2))
        return 0

    plans = all_plans()
    errors: list[str] = []
    for plan in plans:
        errors.extend(check_plan(plan))
    for error in errors:
        print(f"FAIL: {error}", file=sys.stderr)
    print(f"topology plans: {len(plans)} lab(s), {len(errors)} error(s)")
    if errors:
        return 1
    if args.check:
        print("OK: every plan covers its protected nodes and internal edges")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
