"""Contract tests for the OpenGRC training-to-control export (no network)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts" / "export-opengrc-training-map.py"
OUTPUT = ROOT / "platform" / "backend" / "app" / "data" / "opengrc-training-map.json"


def _load():
    spec = importlib.util.spec_from_file_location("export_opengrc_training_map", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


exporter = _load()


def test_map_is_current():
    rendered = exporter.render(exporter.build_map())
    assert rendered == OUTPUT.read_text(encoding="utf-8")


def test_lab_entries_only_carry_allowlisted_fields():
    document = exporter.build_map()
    allowed = set(exporter.LAB_FIELDS)
    for control in document["controls"]:
        for level, labs in control["levels"].items():
            assert level in exporter.LEVELS
            for lab in labs:
                assert set(lab) == allowed


def test_competency_ids_come_from_contracts_and_exclude_flags():
    document = exporter.build_map()
    for control in document["controls"]:
        for labs in control["levels"].values():
            for lab in labs:
                for item in lab["competency_ids"]:
                    assert set(item) == {"id", "weight"}
                    assert item["id"][:3].isupper()
                assert "flag" not in lab["evidence_types"]
                assert lab["deep_link"].startswith("/exercises/")


def test_boundary_states_no_learner_or_flag_material():
    document = exporter.build_map()
    assert document["boundary"] == {
        "contains_learner_rows": False,
        "contains_flags": False,
        "contains_submission_content": False,
    }
    text = json.dumps(document).lower()
    for forbidden in ("user_id", "learner_id", "email", "submitted_by"):
        assert forbidden not in text


def test_every_control_has_labs_and_levels():
    document = exporter.build_map()
    assert document["controls"]
    for control in document["controls"]:
        assert control["lab_count"] > 0
        assert (
            control["levels"]["beginner"]
            or control["levels"]["intermediate"]
            or control["levels"]["advanced"]
        )


def test_unknown_lab_fails_loudly():
    index = exporter._load_labs()
    contracts = exporter._load_contracts()
    with pytest.raises(exporter.MappingError):
        exporter._lab_entry("this-lab-does-not-exist", index, contracts)
