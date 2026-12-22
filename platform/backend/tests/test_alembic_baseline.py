"""Alembic baseline and revision graph checks."""

from __future__ import annotations

from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory

BACKEND = Path(__file__).resolve().parents[1]


def _script() -> ScriptDirectory:
    cfg = Config(str(BACKEND / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND / "alembic"))
    return ScriptDirectory.from_config(cfg)


def test_alembic_head_is_the_metadata_revision():
    script = _script()
    heads = script.get_heads()
    assert heads == ["0083_inline_schema_parity"]


def test_revision_graph_is_linear():
    script = _script()
    revisions = list(script.walk_revisions())
    assert revisions
    # walk_revisions yields head first; each row's down_revision must match the
    # next row's revision id.
    for current, previous in zip(revisions, revisions[1:], strict=False):
        assert current.down_revision == previous.revision


def test_inline_startup_schema_changes_stay_in_alembic():
    main = (BACKEND / "app" / "main.py").read_text(encoding="utf-8")
    assert "ALTER TABLE" not in main
    migration = (
        BACKEND / "alembic" / "versions" / "0083_inline_schema_parity.py"
    ).read_text(encoding="utf-8")
    for table in ("labs", "users", "wireguard_configs", "competitions"):
        assert table in migration
    assert "_run_startup_step(\"Alembic migration\", _stamp_or_upgrade_alembic)" in main


def test_baseline_revision_exists():
    versions = BACKEND / "alembic" / "versions"
    names = {path.name for path in versions.glob("*.py")}
    assert "0001_baseline.py" in names
    assert "0013_achievement_event_metadata.py" in names
    assert "0014_performance_indexes.py" in names
    assert "0015_lti_platforms.py" in names
    assert "0016_lti_links_scores.py" in names
    assert "0017_lti_nrps.py" in names
    assert "0018_lti_roster.py" in names
    assert "0019_lti_deep_link.py" in names
    assert "0020_lti_dl_multiple.py" in names
    assert "0021_accommodations.py" in names
    assert "0022_lab_pause.py" in names
    assert "0023_minor_consent.py" in names
    assert "0024_retention.py" in names
    assert "0030_cohort_strict.py" in names
    assert "0031_learner_snapshots.py" in names
    assert "0032_cyber_dna.py" in names
    assert "0033_consent_revocation.py" in names
    assert "0034_security_events_rbac.py" in names
    assert "0035_tenant_rls.py" in names
    assert "0036_service_identities.py" in names
    assert "0037_auth_lifecycle.py" in names
    assert "0038_security_version.py" in names
    assert "0039_db_invariants.py" in names
    assert "0040_settings_change_control.py" in names
    assert "0041_tenant_rls_legacy.py" in names
    assert "0052_evidence_engine.py" in names
    assert "0053_workbook_answers.py" in names
    assert "0054_evidence_appeals.py" in names
    assert "0055_learner_journeys.py" in names
    assert "0056_impact_ledger.py" in names
    assert "0057_achievement_awards.py" in names
    assert "0058_practice_sessions.py" in names
    assert "0059_capstone_plans.py" in names
    assert "0060_competency_reviews.py" in names
    assert "0061_index_hygiene.py" in names
    assert "0062_index_dedupe.py" in names
    assert "0063_missing_fk_indexes.py" in names
    assert "0064_ws_tickets.py" in names
    assert "0065_legacy_kali_columns.py" in names
    assert "0066_tenant_baseline.py" in names
    assert "0067_course_content_rls.py" in names
    assert "0068_mfa_replay_guard.py" in names
    assert "0069_redact_tester_flags.py" in names
    assert "0070_lab_submissions.py" in names
    assert "0083_inline_schema_parity.py" in names







