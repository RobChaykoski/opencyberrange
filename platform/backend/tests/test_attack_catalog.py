"""The bundled ATT&CK catalog and mapping validation."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.routers.lab_submissions import _validate_for_submit
from app.services.attack_catalog import (
    catalog_payload,
    tactic_names,
    techniques,
    validate_attack_rows,
)


def test_catalog_is_populated():
    catalog = catalog_payload()
    assert catalog["framework"] == "MITRE ATT&CK Enterprise"
    assert len(catalog["tactics"]) >= 14
    assert len(catalog["techniques"]) > 600
    ids = {row["id"] for row in catalog["techniques"]}
    assert "T1059" in ids
    assert "T1059.001" in ids
    assert "T1190" in ids


def test_known_technique_and_tactic_are_accepted():
    assert validate_attack_rows(
        [{"tactic": "Execution", "technique": "T1059.001"}]
    ) == []
    assert validate_attack_rows(
        [{"tactic": "execution", "technique": "t1059"}]
    ) == []


def test_unknown_technique_and_tactic_are_rejected():
    errors = validate_attack_rows(
        [{"tactic": "Made Up", "technique": "T9999"}]
    )
    assert any("T9999" in error for error in errors)
    assert any("Made Up" in error for error in errors)


def test_empty_rows_are_not_errors():
    assert validate_attack_rows([]) == []
    assert validate_attack_rows(None) == []
    assert validate_attack_rows([{"tactic": "", "technique": ""}]) == []


def test_tactic_names_are_display_names():
    names = tactic_names()
    assert names["execution"] == "Execution"
    assert len(techniques()) > 600


def _row(mapping):
    return SimpleNamespace(
        notebook_json=json.dumps({"finding": "Beacon to c2.example.test"}),
        timeline_json="[]",
        findings_json="[]",
        detection_text=None,
        attack_mapping_json=json.dumps(mapping),
    )


def test_submit_reads_the_json_column_and_accepts_a_known_technique():
    lab = SimpleNamespace(slug="linux-1-1-ssh-service-detection")
    _validate_for_submit(lab, _row([{"tactic": "Execution", "technique": "T1059.001"}]))


def test_submit_rejects_an_unknown_technique():
    lab = SimpleNamespace(slug="linux-1-1-ssh-service-detection")
    with pytest.raises(HTTPException) as exc:
        _validate_for_submit(lab, _row([{"tactic": "Execution", "technique": "T9999"}]))
    assert "T9999" in str(exc.value.detail)
    assert exc.value.status_code == 400
