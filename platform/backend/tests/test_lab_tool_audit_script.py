"""Regression checks for the lab-tool image probe."""

from __future__ import annotations

import importlib.util
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def _load_audit_module():
    path = ROOT / "scripts" / "audit-lab-tools.py"
    spec = importlib.util.spec_from_file_location("audit_lab_tools", path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def test_image_check_quotes_python_probe_commands(monkeypatch):
    module = _load_audit_module()
    captured = {}

    def fake_run(cmd, **kwargs):
        captured["cmd"] = cmd
        captured["input"] = kwargs.get("input", "")
        return subprocess.CompletedProcess(cmd, 0, "snap7|yes\noletools|yes\n", "")

    monkeypatch.setattr(module.subprocess, "run", fake_run)
    status = module.image_check("example/image:latest", ["snap7", "oletools"])
    assert status == {"snap7": True, "oletools": True}
    probe = captured["input"]
    assert "python3 -c 'import snap7'" in probe
    assert "python3 -c 'import oletools'" in probe
