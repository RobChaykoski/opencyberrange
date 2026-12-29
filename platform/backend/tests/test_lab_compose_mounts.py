"""Shipped lab compose files must use host-resolvable bind mount paths."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from app.services.docker_manager import validate_lab_compose

REPO = Path(__file__).resolve().parents[3]
LABS = REPO / "platform" / "labs"


def _compose_files() -> list[Path]:
    return sorted(LABS.rglob("docker-compose.yml"))


def test_every_shipped_lab_compose_source_is_host_resolvable():
    failures = []
    for path in _compose_files():
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        for service_name, service in (data.get("services") or {}).items():
            if not isinstance(service, dict):
                continue
            for volume in service.get("volumes") or []:
                if isinstance(volume, str):
                    source = volume.split(":", 1)[0].strip()
                elif isinstance(volume, dict):
                    source = str(volume.get("source") or "").strip()
                else:
                    source = ""
                if not source:
                    continue
                if (
                    source.startswith(".")
                    or "/" in source
                    or "\\" in source
                ) and not source.startswith("${LABS_HOST_PATH}/"):
                    failures.append(f"{path.relative_to(REPO)} ({service_name}): {source}")
    assert not failures, "\n".join(failures[:20])


@pytest.mark.parametrize("path", _compose_files(), ids=lambda p: p.parent.name)
def test_every_shipped_lab_compose_passes_runtime_guard(path):
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    validate_lab_compose(data, path.parent.name)
