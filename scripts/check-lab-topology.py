#!/usr/bin/env python3
"""Audit the gap between declared lab topology and enforced reachability.

Every lab declares a ``topology`` block: nodes, and edges whose ``access`` is
``direct``, ``routed``, ``internal``, or ``passive``. ``internal`` and
``routed`` edges are claims that a hop cannot be skipped: the learner must go
through the preceding host.

The runtime does not enforce those claims by default. Every compose service is
attached to one flat per-session bridge (``lab_<user>_<slug>``), so the student
container can reach every declared IP directly. A lab can opt a service out of
that bridge with ``labels.ocr_lab_net: "false"`` and attach it only to a compose
network shared with the preceding tier; then the claim is true.

This script validates the topology contract and reports which labs still make
an unenforced claim:

    python scripts/check-lab-topology.py --check
    python scripts/check-lab-topology.py --audit
    python scripts/check-lab-topology.py --audit --write-report

``--check`` fails on structural errors only. ``--audit`` reports enforcement and
exits 0 unless ``--fail-on-unenforced`` is given, so it can ratchet as labs are
converted. See ``docs/PLATFORM-TOPOLOGY-ENFORCEMENT.md``.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
LABS = ROOT / "platform" / "labs"
REPORT = ROOT / "docs" / "TOPOLOGY-ENFORCEMENT-REPORT.md"

IMPLICIT_NODES = {"attacker"}
ACCESS = {"direct", "routed", "internal", "passive"}
CLAIMED = {"internal", "routed"}


@dataclass
class Finding:
    lab: str
    kind: str
    detail: str


@dataclass
class LabResult:
    slug: str
    claims: list[tuple[str, str, str]] = field(default_factory=list)
    enforced: list[tuple[str, str, str]] = field(default_factory=list)
    unenforced: list[tuple[str, str, str]] = field(default_factory=list)


def _services_by_offset(compose: dict) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for name, svc in (compose.get("services") or {}).items():
        labels = (svc or {}).get("labels") or {}
        offset = labels.get("ip_offset")
        if offset is not None:
            out[str(offset)] = {"name": name, **(svc or {})}
    return out


def _service_for_node(compose: dict, node_id: str, offset: str) -> dict | None:
    """Resolve a topology node to its compose service.

    A protected service stays off the student bridge, so it must not carry an
    ``ip_offset`` (that label claims a bridge address). Such a service is found
    by name instead, which is the convention in converted labs.
    """
    services = compose.get("services") or {}
    by_name = services.get(node_id)
    if isinstance(by_name, dict):
        return by_name
    for service in services.values():
        labels = (service or {}).get("labels") or {}
        if offset and str(labels.get("ip_offset")) == offset:
            return service
    return None


def _isolated(service: dict) -> bool:
    labels = service.get("labels") or {}
    return str(labels.get("ocr_lab_net", "true")).lower() == "false"


def _declared_networks(service: dict) -> set[str]:
    raw = service.get("networks") or []
    if isinstance(raw, dict):
        return {str(k) for k in raw}
    return {str(item) for item in raw}


def _effective_networks(service: dict) -> set[str]:
    # A compose service with no explicit networks key is on the implicit
    # `default` network. An explicit list replaces that default.
    if "networks" not in service:
        return {"default"}
    return _declared_networks(service)


def check_marked_compose(slug: str, compose: dict) -> list[Finding]:
    """Invariants for a lab that opts into runtime topology enforcement."""
    findings: list[Finding] = []
    if not compose.get("x-ocr-enforce-topology"):
        return findings

    services = compose.get("services") or {}
    declared = set((compose.get("networks") or {}).keys())
    memberships: dict[str, set[str]] = {}
    for name, svc in services.items():
        memberships[name] = _effective_networks(svc or {})

    entries = [name for name, nets in memberships.items() if "default" in nets]
    protected = [
        name for name, svc in services.items() if _isolated(svc or {})
    ]
    if not entries:
        findings.append(
            Finding(slug, "no-entry-service", "x-ocr-enforce-topology needs a default-attached entry")
        )
    if not protected:
        findings.append(
            Finding(slug, "no-protected-service", "x-ocr-enforce-topology needs an isolated service")
        )

    for name in protected:
        if "default" in memberships[name]:
            findings.append(
                Finding(
                    slug,
                    "protected-on-student-net",
                    f"{name} is isolated but still declares default",
                )
            )
        if not (memberships[name] - {"default"}) & declared:
            findings.append(
                Finding(
                    slug,
                    "protected-without-tier",
                    f"{name} is isolated but not on a declared tier network",
                )
            )

    membership_count: dict[str, int] = {}
    for nets in memberships.values():
        for net in nets - {"default"}:
            membership_count[net] = membership_count.get(net, 0) + 1
    for net in sorted(declared):
        if membership_count.get(net, 0) < 2:
            findings.append(
                Finding(slug, "single-member-tier", f"network {net} joins fewer than two services")
            )

    # Every service must be connected to the entry through shared tiers.
    adjacency: dict[str, set[str]] = {name: set() for name in services}
    for net in declared:
        members = [n for n, nets in memberships.items() if net in nets]
        for left in members:
            adjacency[left].update(m for m in members if m != left)
    seen = set(entries)
    stack = list(entries)
    while stack:
        current = stack.pop()
        for peer in adjacency.get(current, set()):
            if peer not in seen:
                seen.add(peer)
                stack.append(peer)
    for name in services:
        if name not in seen:
            findings.append(
                Finding(slug, "unreachable-service", f"{name} has no path from an entry")
            )
    return findings


def check_lab(path: Path) -> tuple[list[Finding], LabResult]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    topo = data.get("topology") or {}
    findings: list[Finding] = []
    result = LabResult(slug=path.parent.name)

    nodes = topo.get("nodes") or []
    ids: list[str] = []
    offsets: list[str] = []
    for node in nodes:
        node_id = str(node.get("id") or "")
        ids.append(node_id)
        offsets.append(str(node.get("ip_offset") or ""))
    for node_id, count in ((i, ids.count(i)) for i in set(ids)):
        if count > 1:
            findings.append(Finding(result.slug, "duplicate-node", node_id))
    for offset, count in ((o, offsets.count(o)) for o in set(offsets)):
        if offset and count > 1:
            findings.append(Finding(result.slug, "duplicate-ip-offset", offset))

    known = set(ids) | IMPLICIT_NODES
    edges = topo.get("edges") or []
    for index, edge in enumerate(edges):
        src = str(edge.get("from") or "")
        dst = str(edge.get("to") or "")
        access = str(edge.get("access") or "")
        if src not in known:
            findings.append(
                Finding(result.slug, "unknown-edge-source", f"edge {index}: {src}")
            )
        if dst not in known:
            findings.append(
                Finding(result.slug, "unknown-edge-target", f"edge {index}: {dst}")
            )
        if src and src == dst:
            findings.append(Finding(result.slug, "self-edge", f"edge {index}: {src}"))
        if access not in ACCESS:
            findings.append(
                Finding(result.slug, "bad-access", f"edge {index}: {access or '(empty)'}")
            )
        if access in CLAIMED and src in known and dst in known:
            result.claims.append((src, dst, access))

    node_types = {str(n.get("id")): str(n.get("type")) for n in nodes}
    if edges:
        for node_id, node_type in node_types.items():
            if node_type != "router":
                continue
            degree = sum(
                1
                for edge in edges
                if node_id in {str(edge.get("from")), str(edge.get("to"))}
            )
            if degree < 2:
                findings.append(
                    Finding(result.slug, "idle-router", f"{node_id} has {degree} edge(s)")
                )

    # `attacker` is the implicit student container. Topology-engine labs start at
    # a declared workstation instead, so the rule only applies when the implicit
    # node is actually used.
    if any(str(edge.get("from")) == "attacker" for edge in edges):
        direct_entries = {
            str(edge.get("to"))
            for edge in edges
            if str(edge.get("from")) == "attacker"
            and edge.get("access") == "direct"
        }
        if result.claims and not direct_entries:
            findings.append(
                Finding(
                    result.slug,
                    "no-entry",
                    "attacker edges exist but none is a direct entry",
                )
            )

    compose_path = path.parent / "docker-compose.yml"
    if not compose_path.exists():
        if result.claims:
            findings.append(
                Finding(result.slug, "no-compose", "topology claims but no compose file")
            )
        return findings, result

    compose = yaml.safe_load(compose_path.read_text(encoding="utf-8")) or {}
    findings.extend(check_marked_compose(result.slug, compose))
    offset_by_id = {
        str(n.get("id")): str(n.get("ip_offset")) for n in nodes
    }
    for src, dst, access in result.claims:
        target = _service_for_node(compose, dst, offset_by_id.get(dst, ""))
        if target is None:
            findings.append(
                Finding(
                    result.slug,
                    "unmapped-node",
                    f"{dst} has no compose service by name or ip_offset "
                    f"{offset_by_id.get(dst)}",
                )
            )
            continue
        if not (_isolated(target) and _declared_networks(target)):
            result.unenforced.append((src, dst, access))
            continue
        # The implicit attacker has no compose service; being off the student
        # bridge is enough. For host-to-host claims the two services must also
        # share a tier network.
        source = _service_for_node(compose, src, offset_by_id.get(src, ""))
        if source is None:
            result.enforced.append((src, dst, access))
            continue
        shared = (
            _declared_networks(source) & _declared_networks(target)
        ) - {"default"}
        if shared:
            result.enforced.append((src, dst, access))
        else:
            result.unenforced.append((src, dst, access))

    return findings, result


def render_report(results: list[LabResult]) -> str:
    unenforced = [r for r in results if r.unenforced]
    enforced = [r for r in results if r.enforced and not r.unenforced]
    lines = [
        "# Topology enforcement report",
        "",
        "Generated by `scripts/check-lab-topology.py --audit --write-report`.",
        "Do not edit by hand.",
        "",
        "A **claim** is an edge declared `internal` or `routed`: the learner is",
        "supposed to reach the target only through the preceding host. It is",
        "**enforced** when the target service is off the student bridge",
        "(`ocr_lab_net: \"false\"`) and attached only to a compose network it",
        "shares with the allowed peer.",
        "",
        f"- Labs with topology edges: **{len(results)}**",
        f"- Labs with at least one enforced claim: **{len(enforced)}**",
        f"- Labs with at least one unenforced claim: **{len(unenforced)}**",
        "",
        "## Unenforced claims",
        "",
        "| Lab | Edge | Access |",
        "|---|---|---|",
    ]
    for lab in sorted(unenforced, key=lambda item: item.slug):
        for src, dst, access in lab.unenforced:
            lines.append(f"| `{lab.slug}` | `{src}` -> `{dst}` | {access} |")
    lines += [
        "",
        "## Enforced claims",
        "",
        "| Lab | Edge | Access |",
        "|---|---|---|",
    ]
    for lab in sorted(enforced, key=lambda item: item.slug):
        for src, dst, access in lab.enforced:
            lines.append(f"| `{lab.slug}` | `{src}` -> `{dst}` | {access} |")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail on structural errors")
    parser.add_argument("--audit", action="store_true", help="report enforcement")
    parser.add_argument(
        "--fail-on-unenforced",
        action="store_true",
        help="with --audit, fail when any claim is unenforced",
    )
    parser.add_argument(
        "--write-report", action="store_true", help="write the enforcement report"
    )
    args = parser.parse_args()
    if not (args.check or args.audit or args.write_report):
        parser.print_help()
        return 2

    findings: list[Finding] = []
    results: list[LabResult] = []
    for path in sorted(LABS.rglob("lab.yaml")):
        lab_findings, result = check_lab(path)
        findings.extend(lab_findings)
        if result.claims:
            results.append(result)

    for finding in findings:
        print(f"FAIL: {finding.lab}: {finding.kind}: {finding.detail}", file=sys.stderr)

    if args.audit:
        claimed = sum(len(r.claims) for r in results)
        enforced = sum(len(r.enforced) for r in results)
        unenforced = sum(len(r.unenforced) for r in results)
        print(
            f"topology claims: {claimed} across {len(results)} lab(s); "
            f"enforced {enforced}, unenforced {unenforced}"
        )
        if args.write_report:
            REPORT.write_text(render_report(results), encoding="utf-8")
            print(f"wrote {REPORT.relative_to(ROOT)}")

    if findings:
        return 1
    if args.fail_on_unenforced and args.audit and any(r.unenforced for r in results):
        return 1
    if args.check:
        print(f"OK: topology contract valid across {len(results)} lab(s) with edges")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
