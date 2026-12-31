#!/usr/bin/env python3
"""Static policy checks for the optional SOC copilot service."""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - operator hint
    print("PyYAML is required: python -m pip install pyyaml", file=sys.stderr)
    raise SystemExit(2)

ROOT = Path(__file__).resolve().parent
REQUIRED_FILES = (
    "README.md",
    "LICENSE.upstream",
    "Dockerfile",
    "docker-compose.yml",
    "examples/alerts.json",
    "soc_copilot/copilot.py",
)


def invalid_published_port(value: object) -> bool:
    """Return True unless a published port is explicitly loopback-only."""
    if isinstance(value, dict):
        host = str(value.get("host_ip", "0.0.0.0"))
        return host not in {"127.0.0.1", "localhost"} or not value.get("published")
    text = str(value).split("/", 1)[0]
    if ":" not in text:
        return True
    host = text.split(":", 1)[0]
    return host not in {"127.0.0.1", "localhost"}


def validate(root: Path = ROOT) -> list[str]:
    violations: list[str] = []
    for relative in REQUIRED_FILES:
        if not (root / relative).is_file():
            violations.append(f"required file is missing: {relative}")

    compose_path = root / "docker-compose.yml"
    if compose_path.is_file():
        try:
            compose = yaml.safe_load(compose_path.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as exc:
            violations.append(f"docker-compose.yml: cannot parse YAML: {exc}")
            compose = {}
        service = (compose.get("services") or {}).get("soc-copilot")
        if not isinstance(service, dict):
            violations.append("docker-compose.yml: soc-copilot service is missing")
        else:
            if service.get("privileged") is True:
                violations.append("soc-copilot must not be privileged")
            if service.get("pid") == "host":
                violations.append("soc-copilot must not use the host PID namespace")
            if service.get("network_mode") == "host":
                violations.append("soc-copilot must not use host networking")
            if not service.get("mem_limit"):
                violations.append("soc-copilot must set mem_limit")
            if not service.get("cpus"):
                violations.append("soc-copilot must set cpus")
            if not service.get("pids_limit"):
                violations.append("soc-copilot must set pids_limit")
            if service.get("read_only") is not True:
                violations.append("soc-copilot must set read_only: true")
            if service.get("security_opt") != ["no-new-privileges:true"]:
                violations.append("soc-copilot must set no-new-privileges:true")
            if service.get("cap_drop") != ["ALL"]:
                violations.append("soc-copilot must drop all capabilities")
            for volume in service.get("volumes") or []:
                if "/var/run/docker.sock" in str(volume) or "/run/docker.sock" in str(volume):
                    violations.append("soc-copilot must not mount the Docker socket")
            for port in service.get("ports") or []:
                if invalid_published_port(port):
                    violations.append(f"soc-copilot has non-loopback published port {port}")
            environment = service.get("environment") or {}
            if isinstance(environment, dict) and str(
                environment.get("COPILOT_BIND", "127.0.0.1")
            ) not in {"127.0.0.1", "0.0.0.0"}:
                violations.append("soc-copilot has unexpected bind address")

    dockerfile = root / "Dockerfile"
    if dockerfile.is_file():
        text = dockerfile.read_text(encoding="utf-8")
        if not re.search(r"^USER\s+(?!root\b)\S+", text, re.MULTILINE):
            violations.append("Dockerfile must switch to a non-root USER")
        if re.search(r"^\s*(privileged|network_mode)\s*:", text, re.MULTILINE):
            violations.append("Dockerfile contains unexpected compose-only keys")

    copilot_path = root / "soc_copilot" / "copilot.py"
    if copilot_path.is_file():
        source = copilot_path.read_text(encoding="utf-8")
        try:
            ast.parse(source, filename=str(copilot_path))
        except SyntaxError as exc:
            violations.append(f"soc_copilot/copilot.py: invalid Python: {exc}")
        if "advisory only" not in source.lower():
            violations.append("copilot source must state its advisory-only notice")
        if re.search(r"\b(subprocess|os\.system|os\.popen)\b", source):
            violations.append("copilot source must not launch subprocesses")
    return violations


def main() -> int:
    violations = validate()
    if violations:
        for violation in violations:
            print(f"FAIL: {violation}", file=sys.stderr)
        return 1
    print("SOC copilot static policy checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
