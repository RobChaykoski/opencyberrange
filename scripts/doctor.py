#!/usr/bin/env python3
"""SWOCTS Cyber Range doctor: preflight, platform health, and first-run checks.

Three modes, one command. It never prints secrets or learner data, and it only
reads.

    python scripts/doctor.py --mode host        # before install
    python scripts/doctor.py --mode platform    # after install (default)
    python scripts/doctor.py --mode teaching    # before the first class

Exit code is 0 when every required check passes, 1 otherwise. Warnings do not
fail the run.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import socket
import ssl
import subprocess
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

PASS = "PASS"
WARN = "WARN"
FAIL = "FAIL"


@dataclass
class Check:
    name: str
    status: str
    detail: str = ""
    required: bool = True


@dataclass
class Report:
    mode: str
    checks: list[Check] = field(default_factory=list)

    def add(self, name: str, status: str, detail: str = "", required: bool = True) -> None:
        self.checks.append(Check(name, status, detail, required))

    def failed(self) -> list[Check]:
        return [c for c in self.checks if c.status == FAIL and c.required]

    def render(self) -> str:
        width = max((len(c.name) for c in self.checks), default=10) + 2
        lines = [f"SWOCTS Cyber Range doctor - {self.mode}", "=" * (width + 30)]
        for check in self.checks:
            mark = {PASS: "✓", WARN: "!", FAIL: "✗"}[check.status]
            detail = f"  {check.detail}" if check.detail else ""
            lines.append(f"[{check.status}] {check.name:<{width}}{detail}")
        failed = len(self.failed())
        warnings = sum(1 for c in self.checks if c.status == WARN)
        lines.append("-" * (width + 30))
        lines.append(
            f"{len(self.checks)} checks · {failed} failed · {warnings} warning(s)"
        )
        lines.append("READY" if not failed else "NOT READY")
        return "\n".join(lines)


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(args, capture_output=True, text=True, check=False)


def http_json(url: str, timeout: float = 5.0) -> tuple[int, dict | None]:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            body = response.read(1_000_000)
            try:
                return response.status, json.loads(body)
            except json.JSONDecodeError:
                return response.status, None
    except (urllib.error.URLError, TimeoutError, OSError):
        return 0, None


def check_host(report: Report) -> None:
    system = platform.system()
    report.add("Operating system", PASS if system == "Linux" else FAIL, system)

    docker = shutil.which("docker")
    report.add("Docker", PASS if docker else FAIL, docker or "not found")
    if docker:
        version = run("docker", "info", "--format", "{{.ServerVersion}}")
        report.add(
            "Docker daemon",
            PASS if version.returncode == 0 else FAIL,
            version.stdout.strip() or "not running",
        )
        compose = run("docker", "compose", "version", "--short")
        report.add(
            "Docker Compose",
            PASS if compose.returncode == 0 else FAIL,
            compose.stdout.strip() or "not found",
        )

    cpus = os.cpu_count() or 0
    report.add("CPU cores", PASS if cpus >= 4 else WARN, f"{cpus}", required=False)

    memory_gb = _memory_gb()
    if memory_gb is None:
        report.add("Memory", WARN, "could not read", required=False)
    else:
        report.add(
            "Memory",
            PASS if memory_gb >= 8 else FAIL,
            f"{memory_gb:.1f} GB (minimum 8 GB)",
        )

    free_gb = _disk_free_gb(Path("/"))
    if free_gb is None:
        report.add("Disk free", WARN, "could not read", required=False)
    else:
        report.add(
            "Disk free",
            PASS if free_gb >= 40 else WARN,
            f"{free_gb:.0f} GB (recommend 40 GB)",
            required=False,
        )

    for port in (80, 443):
        report.add(
            f"Port {port}",
            PASS if _port_free(port) else WARN,
            "free" if _port_free(port) else "in use or not permitted",
            required=False,
        )

    if shutil.which("timedatectl"):
        sync = run("timedatectl", "show", "-p", "NTPSynchronized", "--value")
        report.add(
            "Time synchronization",
            PASS if sync.stdout.strip().lower() == "yes" else WARN,
            sync.stdout.strip() or "unknown",
            required=False,
        )


def check_platform(report: Report, url: str) -> None:
    status, health = http_json(f"{url}/health")
    report.add(
        "API health",
        PASS if status == 200 and health else FAIL,
        (health or {}).get("status", f"HTTP {status}" if status else "unreachable"),
    )
    if health:
        report.add(
            "Database",
            PASS if health.get("database") == "up" else FAIL,
            health.get("database", "unknown"),
        )

    _, version = http_json(f"{url}/api/version")
    report.add(
        "Version",
        PASS if version else FAIL,
        (version or {}).get("version", "unknown"),
    )

    if shutil.which("docker"):
        containers = run(
            "docker",
            "ps",
            "--filter",
            "name=ocr-",
            "--format",
            "{{.Names}} {{.Status}}",
        )
        rows = [line for line in containers.stdout.splitlines() if line.strip()]
        unhealthy = [row for row in rows if "unhealthy" in row or "Restarting" in row]
        report.add(
            "Containers",
            PASS if rows and not unhealthy else FAIL,
            f"{len(rows)} running" + (f", {len(unhealthy)} unhealthy" if unhealthy else ""),
        )
    else:
        report.add("Containers", WARN, "docker not available in this shell", required=False)

    if url.startswith("https://"):
        report.add("TLS certificate", *_tls_check(url))


def check_teaching(report: Report, url: str) -> None:
    status, _ = http_json(f"{url}/health")
    report.add("Platform reachable", PASS if status == 200 else FAIL, url)

    for path, label in (("/", "Learner entry"), ("/login", "Login page")):
        code, _ = http_json(f"{url}{path}")
        report.add(label, PASS if code and code < 500 else FAIL, f"HTTP {code or 'unreachable'}")

    catalogue = f"{url}/api/curriculum/tracks"
    code, payload = http_json(catalogue)
    if code == 200 and isinstance(payload, dict):
        count = payload.get("total") or len(payload.get("tracks") or payload.get("items") or [])
        report.add("Catalogue", PASS if count else WARN, f"{count} track(s)")
    else:
        report.add("Catalogue", WARN, f"HTTP {code or 'unreachable'}", required=False)

    report.add(
        "Next step",
        PASS,
        "launch one lab as an instructor, then submit a flag",
        required=False,
    )


def _memory_gb() -> float | None:
    try:
        with open("/proc/meminfo", encoding="utf-8") as handle:
            for line in handle:
                if line.startswith("MemTotal:"):
                    return int(line.split()[1]) / 1024 / 1024
    except OSError:
        return None
    return None


def _disk_free_gb(path: Path) -> float | None:
    try:
        usage = shutil.disk_usage(path)
        return usage.free / 1024**3
    except OSError:
        return None


def _port_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.5)
        return sock.connect_ex(("127.0.0.1", port)) != 0


def _tls_check(url: str) -> tuple[str, str]:
    host = url.split("//", 1)[-1].split("/", 1)[0].split(":", 1)[0]
    port = 443
    try:
        context = ssl.create_default_context()
        with socket.create_connection((host, port), timeout=5) as raw:
            with context.wrap_socket(raw, server_hostname=host) as tls:
                cert = tls.getpeercert()
        expires = datetime.strptime(cert["notAfter"], "%b %d %H:%M:%S %Y %Z").replace(
            tzinfo=timezone.utc
        )
        days = (expires - datetime.now(timezone.utc)).days
        return (PASS if days > 14 else WARN), f"expires in {days} day(s)"
    except (ssl.SSLError, OSError) as exc:
        return FAIL, str(exc)[:80]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("host", "platform", "teaching"), default="platform")
    parser.add_argument("--url", default=os.environ.get("OCR_URL", "http://127.0.0.1:8000"))
    args = parser.parse_args()

    report = Report(mode=args.mode)
    if args.mode == "host":
        check_host(report)
    elif args.mode == "teaching":
        check_teaching(report, args.url.rstrip("/"))
    else:
        check_platform(report, args.url.rstrip("/"))

    print(report.render())
    return 1 if report.failed() else 0


if __name__ == "__main__":
    sys.exit(main())
