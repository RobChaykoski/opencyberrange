"""Tests for scripts/export-contract-reviews.py."""

from __future__ import annotations

import importlib.util
import json
import sqlite3
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SCRIPT = REPO / "scripts" / "export-contract-reviews.py"


def _module():
    spec = importlib.util.spec_from_file_location("export_contract_reviews", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _sqlite_db(tmp_path: Path) -> str:
    path = tmp_path / "reviews.db"
    connection = sqlite3.connect(path)
    connection.execute(
        """
        CREATE TABLE competency_contract_reviews (
            id INTEGER PRIMARY KEY,
            institution_id TEXT,
            lab_slug TEXT,
            status TEXT,
            decision TEXT,
            reviewer_id INTEGER,
            reviewer_name TEXT,
            reviewer_role TEXT,
            signed_at TEXT,
            next_review_at TEXT,
            review_cycle_months INTEGER,
            contract_snapshot TEXT,
            contract_hash TEXT,
            baseline_hash TEXT,
            lab_hash TEXT,
            taxonomy_hash TEXT,
            rationale TEXT,
            attestation INTEGER,
            exported_at TEXT
        )
        """
    )
    connection.execute(
        """
        INSERT INTO competency_contract_reviews VALUES (
            1, 'default', 'linux-1-1-ssh-service-detection', 'signed', 'approved',
            14, 'swocts', 'admin', '2026-11-29T03:42:18', '2027-11-29T03:42:18',
            12, ?, 'sha256:contract', 'sha256:baseline', 'sha256:lab',
            'sha256:taxonomy', 'Reviewed against the lab and taxonomy.', 1, NULL
        )
        """,
        (json.dumps({"competency_ids": ["net.service_discovery"]}),),
    )
    connection.commit()
    connection.close()
    return f"sqlite:///{path}"


def test_fetch_reviews_returns_the_signed_row(tmp_path):
    module = _module()
    rows = module.fetch_reviews(_sqlite_db(tmp_path), "default")
    assert len(rows) == 1
    assert rows[0]["lab_slug"] == "linux-1-1-ssh-service-detection"
    assert rows[0]["contract_snapshot"]["competency_ids"] == ["net.service_discovery"]


def test_manifest_is_deterministic_and_binds_the_review(tmp_path):
    module = _module()
    rows = module.fetch_reviews(_sqlite_db(tmp_path), "default")
    first = module.build_manifest(rows, "default")
    second = module.build_manifest(rows, "default")
    assert first["manifest_hash"] == second["manifest_hash"]
    assert first["reviews"][0]["contract_hash"] == "sha256:contract"
    assert first["reviews"][0]["reviewer_ref"]
    assert "swocts" not in json.dumps(first)


def test_fetch_reviews_ignores_unapproved_rows(tmp_path):
    module = _module()
    url = _sqlite_db(tmp_path)
    connection = sqlite3.connect(url.split("///", 1)[1])
    connection.execute("UPDATE competency_contract_reviews SET decision='rejected'")
    connection.commit()
    connection.close()
    assert module.fetch_reviews(url, "default") == []
