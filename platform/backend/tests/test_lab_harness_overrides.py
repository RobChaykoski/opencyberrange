"""Regression checks for the live lab harness overrides."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]


def _load_harness():
    path = ROOT / "scripts" / "lab_harness.py"
    spec = importlib.util.spec_from_file_location("lab_harness", path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_kvm_override_injects_device_like_the_backend(tmp_path, monkeypatch):
    module = _load_harness()
    monkeypatch.setattr(module.os.path, "exists", lambda path: path == "/dev/kvm")
    compose = tmp_path / "docker-compose.yml"
    compose.write_text(
        "x-ocr-kvm-preferred: true\nservices:\n  target:\n    image: example\n",
        encoding="utf-8",
    )
    override = module._kvm_override(compose)
    assert override is not None
    try:
        data = yaml.safe_load(override.read_text(encoding="utf-8"))
        assert data["services"]["target"]["devices"] == ["/dev/kvm:/dev/kvm"]
    finally:
        override.unlink(missing_ok=True)


def test_kvm_override_skips_hosts_without_kvm(tmp_path, monkeypatch):
    module = _load_harness()
    monkeypatch.setattr(module.os.path, "exists", lambda path: False)
    compose = tmp_path / "docker-compose.yml"
    compose.write_text(
        "x-ocr-kvm-preferred: true\nservices:\n  target:\n    image: example\n",
        encoding="utf-8",
    )
    assert module._kvm_override(compose) is None
