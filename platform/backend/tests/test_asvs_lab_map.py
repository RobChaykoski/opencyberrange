"""The ASVS 4.0 chapter map stays pinned to real labs and evidence paths."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
MAP = ROOT / "platform/backend/app/data/asvs-4.0-lab-map.yaml"
DOC = ROOT / "docs/OWASP-ASVS-4.0-LAB-MAP.md"
NOTICE = ROOT / "THIRD_PARTY_LICENSES/OWASP-ASVS-4.0-CC-BY-SA-4.0-NOTICE.txt"
REQ_RE = re.compile(r"^(\d+)\.\d+\.\d+$")


def _map() -> dict:
    return yaml.safe_load(MAP.read_text(encoding="utf-8")) or {}


def _labs() -> set[str]:
    return {path.parent.name for path in (ROOT / "platform/labs").rglob("lab.yaml")}


def test_asvs_map_has_all_fourteen_chapters_and_unique_ids():
    data = _map()
    chapters = data["chapters"]
    assert [chapter["id"] for chapter in chapters] == [f"V{index}" for index in range(1, 15)]
    assert "4.0" in data["standard"]
    assert data["licence"] == "CC-BY-SA-4.0"
    assert data["attribution"]
    assert NOTICE.is_file()


def test_asvs_requirement_ids_match_their_chapter():
    for chapter in _map()["chapters"]:
        expected_major = chapter["id"][1:]
        assert chapter["key_requirements"], chapter["id"]
        for requirement in chapter["key_requirements"]:
            match = REQ_RE.match(requirement)
            assert match, (chapter["id"], requirement)
            assert match.group(1) == expected_major, (chapter["id"], requirement)


def test_asvs_lab_slugs_and_platform_evidence_exist():
    labs = _labs()
    for chapter in _map()["chapters"]:
        assert chapter["lab_slugs"], chapter["id"]
        for slug in chapter["lab_slugs"]:
            assert slug in labs, (chapter["id"], slug)
        for evidence in chapter["platform_evidence"]:
            assert (ROOT / evidence).exists(), (chapter["id"], evidence)


def test_asvs_document_names_every_chapter_and_lab():
    text = DOC.read_text(encoding="utf-8")
    for chapter in _map()["chapters"]:
        assert chapter["id"] in text, chapter["id"]
        for slug in chapter["lab_slugs"]:
            assert slug in text, (chapter["id"], slug)
    assert "CC BY-SA 4.0" in text
