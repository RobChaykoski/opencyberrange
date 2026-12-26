"""GitHub Release notes come from the changelog only for the tagged version."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[3]
SCRIPT = REPO / "scripts" / "release_notes.py"

spec = importlib.util.spec_from_file_location("release_notes", SCRIPT)
release_notes_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release_notes_module)


def _current_version() -> str:
    versions = yaml.safe_load((REPO / "versions.yaml").read_text(encoding="utf-8"))
    return str(versions["platform"]["version"])


def test_notes_include_matching_changelog_and_standard_links():
    version = _current_version()
    notes = release_notes_module.release_notes(f"v{version}")
    assert notes.startswith(f"## SWOCTS Cyber Range {version}")
    assert "### Install or upgrade" in notes
    assert "### Known issues" in notes
    assert "### Rollback" in notes
    assert "docs/DEPLOYMENT-RUNBOOK.md#rollback-images" in notes


def test_notes_refuse_a_tag_that_does_not_match_the_version():
    with pytest.raises(ValueError, match="does not match versions.yaml"):
        release_notes_module.release_notes("v9.9.9")


def test_notes_refuse_a_version_missing_from_the_changelog(tmp_path):
    (tmp_path / "versions.yaml").write_text(
        "platform:\n  version: '1.2.3'\n", encoding="utf-8"
    )
    (tmp_path / "CHANGELOG.md").write_text(
        "# Changelog\n\n## [1.2.2] - 2026-01-01\n\n- old\n", encoding="utf-8"
    )
    with pytest.raises(ValueError, match="no '## \\[1.2.3\\]' section"):
        release_notes_module.release_notes("v1.2.3", root=tmp_path)


def test_changelog_section_stops_at_the_next_version():
    changelog = (
        "# Changelog\n\n"
        "## [1.2.3] - 2026-02-01\n\n- new work\n\n"
        "## [1.2.2] - 2026-01-01\n\n- old work\n"
    )
    body = release_notes_module.changelog_section(changelog, "1.2.3")
    assert body == "- new work"
