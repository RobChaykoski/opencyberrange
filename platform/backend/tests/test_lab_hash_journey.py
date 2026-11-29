"""Journey metadata is excluded from the signed lab hash.

A competency review attests how a lab is judged, not how the platform routes
learners between labs. These tests pin that distinction.
"""

from __future__ import annotations

from app.services import competency_contract_integrity as integrity


def test_appended_journey_block_is_removed_with_its_separator():
    raw = b"title: Example\nhints: []\n\njourney:\n  campaign: c\n  stage: s\n"
    assert integrity.strip_journey(raw) == b"title: Example\nhints: []\n"


def test_mid_file_journey_block_keeps_the_existing_separator():
    raw = b"a: 1\n\njourney:\n  campaign: c\n\nhints:\n  - text: x\n"
    assert integrity.strip_journey(raw) == b"a: 1\n\nhints:\n  - text: x\n"


def test_file_without_a_journey_block_is_unchanged():
    raw = b"title: Example\nhints:\n  - text: x\n"
    assert integrity.strip_journey(raw) == raw


def test_indented_journey_is_not_a_top_level_block():
    raw = b"title: Example\nmeta:\n  journey: nested\n"
    assert integrity.strip_journey(raw) == raw


def _write_lab(root, journey_value: str, hint: str):
    lab = root / "labs" / "slot" / "demo-lab"
    lab.mkdir(parents=True, exist_ok=True)
    (lab / "lab.yaml").write_text(
        "title: Demo\nhints:\n  - text: " + hint + "\n\n"
        "journey:\n  campaign: " + journey_value + "\n",
        encoding="utf-8",
    )
    (lab / "README.md").write_text("# Demo\n", encoding="utf-8")


def test_lab_hash_ignores_journey_changes(tmp_path, monkeypatch):
    monkeypatch.setattr(integrity, "LABS_DIR", tmp_path / "labs")
    integrity.lab_hash.cache_clear()

    _write_lab(tmp_path, "campaign-a", "same hint")
    first = integrity.lab_hash("demo-lab")

    _write_lab(tmp_path, "campaign-b", "same hint")
    integrity.lab_hash.cache_clear()
    assert integrity.lab_hash("demo-lab") == first


def test_lab_hash_still_covers_assessed_content(tmp_path, monkeypatch):
    monkeypatch.setattr(integrity, "LABS_DIR", tmp_path / "labs")
    integrity.lab_hash.cache_clear()

    _write_lab(tmp_path, "campaign-a", "original hint")
    first = integrity.lab_hash("demo-lab")

    _write_lab(tmp_path, "campaign-a", "changed hint")
    integrity.lab_hash.cache_clear()
    assert integrity.lab_hash("demo-lab") != first

