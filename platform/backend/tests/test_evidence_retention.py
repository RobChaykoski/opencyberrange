"""Evidence retention policy resolution and hold behaviour."""

from __future__ import annotations

from datetime import datetime
from types import SimpleNamespace

from app.services.evidence_retention import (
    HOLD_POLICIES,
    POLICY_MONTHS,
    due_at,
    is_due,
)


def _record(policy: str, collected_at: datetime) -> SimpleNamespace:
    return SimpleNamespace(retention_policy=policy, collected_at=collected_at)


def test_course_policy_due_at_the_course_retention_date():
    course = SimpleNamespace(retention_until=datetime(2026, 1, 1))
    record = _record("course", datetime(2025, 6, 1))
    assert due_at(record, course) == datetime(2026, 1, 1)
    assert is_due(record, course, now=datetime(2026, 2, 1)) is True
    assert is_due(record, course, now=datetime(2025, 12, 1)) is False


def test_plus_one_and_three_year_policies():
    course = SimpleNamespace(retention_until=datetime(2026, 1, 1))
    one = _record("course_plus_1y", datetime(2025, 6, 1))
    three = _record("course_plus_3y", datetime(2025, 6, 1))
    assert due_at(one, course) == datetime(2027, 1, 1)
    assert due_at(three, course) == datetime(2029, 1, 1)
    assert "course_plus_1y" in POLICY_MONTHS


def test_legal_hold_and_program_never_dispose():
    course = SimpleNamespace(retention_until=datetime(2020, 1, 1))
    for policy in HOLD_POLICIES:
        record = _record(policy, datetime(2019, 1, 1))
        assert due_at(record, course) is None
        assert is_due(record, course, now=datetime(2030, 1, 1)) is False


def test_unknown_policy_is_skipped():
    course = SimpleNamespace(retention_until=datetime(2020, 1, 1))
    record = _record("mystery", datetime(2019, 1, 1))
    assert due_at(record, course) is None


def test_missing_course_date_falls_back_to_collected_at():
    record = _record("course", datetime(2025, 3, 1))
    assert due_at(record, SimpleNamespace(retention_until=None)) == datetime(2025, 3, 1)
