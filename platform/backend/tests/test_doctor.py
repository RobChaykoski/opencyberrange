"""The doctor report fails closed and never lets a warning fail the run."""

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SPEC = importlib.util.spec_from_file_location("doctor", ROOT / "scripts" / "doctor.py")
doctor = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = doctor
SPEC.loader.exec_module(doctor)


def test_a_passing_report_is_ready():
    report = doctor.Report("host")
    report.add("Docker", doctor.PASS)
    assert report.failed() == []
    assert "READY" in report.render()


def test_a_required_failure_is_not_ready():
    report = doctor.Report("host")
    report.add("Docker", doctor.PASS)
    report.add("Memory", doctor.FAIL, "6 GB")
    assert [c.name for c in report.failed()] == ["Memory"]
    assert "NOT READY" in report.render()


def test_a_warning_does_not_fail_the_run():
    report = doctor.Report("host")
    report.add("Disk free", doctor.WARN, "30 GB", required=False)
    assert report.failed() == []
    assert "READY" in report.render()
    assert "1 warning" in report.render()
