"""The About platform health reconciles the live PostgreSQL line with support."""

from app.routers.about import _platform_health


def _postgres_row(runtime: dict) -> dict:
    rows = {row["key"]: row for row in _platform_health(runtime)}
    return rows["postgres"]


def test_running_the_supported_line_is_current():
    row = _postgres_row({"postgres": "17.12"})

    assert row["status"] == "current"
    assert row["target"] == "17 supported line"
    assert "completed" in row["note"]
    assert "plan a maintenance window" not in row["note"]


def test_running_below_the_target_keeps_the_migration_plan():
    row = _postgres_row({"postgres": "15.8"})

    assert row["status"] == "upgrade-planned"
    assert "Dump/restore" in row["note"]


def test_an_unknown_version_does_not_look_current():
    row = _postgres_row({})

    assert row["current"] == "unknown"
    assert row["status"] == "upgrade-planned"
