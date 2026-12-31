"""Invariants for the OpenMetadata export bundle."""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[3]
SCRIPT = REPO / "scripts" / "export-openmetadata.py"
OUT_DIR = REPO / "docs" / "_project_overview" / "openmetadata"


def _module():
    spec = importlib.util.spec_from_file_location("export_openmetadata", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _bundle() -> dict[str, str]:
    return _module().build_bundle()


def test_generated_bundle_is_current_and_deterministic():
    serialized = _bundle()
    assert serialized == _bundle()
    for name, content in serialized.items():
        path = OUT_DIR / name
        assert path.is_file(), f"missing generated file: {name}"
        assert path.read_text(encoding="utf-8") == content, f"stale generated file: {name}"


def test_bundle_contains_no_flags_or_answer_key_patterns():
    serialized = _bundle()
    combined = "\n".join(serialized.values())
    assert "OCR{" not in combined
    assert not re.search(r"OCR\{[^}]+\}", combined)
    for lab_yaml in (REPO / "platform" / "labs").rglob("lab.yaml"):
        data = yaml.safe_load(lab_yaml.read_text(encoding="utf-8")) or {}
        flag = str(data.get("flag") or "").strip()
        if flag.startswith("OCR{"):
            assert flag not in combined, f"flag leaked from {lab_yaml}"


def test_bundle_counts_and_policy_context_are_complete():
    serialized = _bundle()
    summary = json.loads(serialized["summary.json"])
    labs = json.loads(serialized["labs.json"])
    assessments = json.loads(serialized["assessments.json"])
    controls = json.loads(serialized["controls.json"])
    policy = json.loads(serialized["policy-context.json"])
    curriculum = json.loads(serialized["curriculum.json"])
    glossary = json.loads(serialized["glossary.json"])["glossary"]["terms"]
    relations = json.loads(serialized["relations.json"])["relations"]
    classifications = json.loads(serialized["classifications.json"])

    assert summary["labs"] == 312
    assert labs["count"] == 312
    assert summary["competencyContracts"] == 312
    assert summary["competencyContractStatus"] == {"baseline_derived": 82, "reviewed": 230}
    assert summary["evidencePolicy"] == {"notebook_required": 140, "reviewed_opt_out": 172}
    assert summary["tracks"] == 20
    assert summary["workbooks"] == 301
    assert summary["controls"] == 10
    assert summary["quizPathways"] == 11
    assert summary["quizQuestions"] == 188
    assert summary["achievements"] == 49
    assert sum(1 for term in glossary if term["termType"] == "competency") == 246
    assert len(assessments["testerManifests"]) == 312
    assert len(controls["controls"]) == 10
    assert len(curriculum["tracks"]) == 20

    # Every lab has policy metadata with the required sensitivity flags.
    for lab in labs["labs"]:
        slug = lab["name"]
        assert policy[f"lab:{slug}"]["classification"] == "restricted"
        assert policy[f"lab:{slug}"]["contains_assessment_answer_key"] is True
        assert policy[f"lab:{slug}"]["publication_safe"] is False
        assert policy[f"manifest:{slug}"]["contains_assessment_answer_key"] is True
        if lab["workbook"]:
            assert policy[f"workbook:{slug}"]["publication_safe"] is True
        assert lab["flagPosture"]["staticValueExported"] is False
        assert any(tag["tagFQN"] == "ContentFlags.AssessmentAnswerKey" for tag in lab["tags"])

    # Tags referenced on lab assets exist in the classification catalogue.
    tag_defs = {
        item["name"]: {tag["name"] for tag in item["tags"]}
        for item in classifications["classifications"]
    }
    for lab in labs["labs"]:
        for tag in lab["tags"]:
            classification, _, name = tag["tagFQN"].partition(".")
            assert name in tag_defs[classification]

    # Every relation endpoint resolves to a resource or glossary term.
    known: set[str] = set(policy)
    for collection in (
        labs["labs"],
        curriculum["workbooks"],
        curriculum["tracks"],
        curriculum["achievements"],
        curriculum["badges"],
        assessments["contracts"]["items"],
        assessments["testerManifests"],
        assessments["rubrics"],
        assessments["quizBanks"],
        controls["controls"],
        glossary,
    ):
        known |= {item["resourceId"] for item in collection}
    for relation in relations:
        assert relation["from"] in known, relation
        assert relation["to"] in known, relation


def test_source_hash_is_line_ending_independent(tmp_path):
    module = _module()
    lf = tmp_path / "source-lf.yaml"
    crlf = tmp_path / "source-crlf.yaml"
    lf.write_bytes(b"tracks:\n  - id: ai\n")
    crlf.write_bytes(b"tracks:\r\n  - id: ai\r\n")
    assert module.sha256_file(lf) == module.sha256_file(crlf)


def test_data_dictionary_fields_have_policy_metadata():
    serialized = _bundle()
    data_dictionary = json.loads(serialized["data-dictionary.json"])
    fields = data_dictionary["fields"]
    assert len(fields) >= 300
    assert len({item["field"] for item in fields}) == len(fields)
    for item in fields:
        assert item["table"]
        assert item["classification"] in {"public", "internal", "confidential", "restricted"}
        assert item["authority"]
        assert item["retention"]
        assert item["onDeletion"]
