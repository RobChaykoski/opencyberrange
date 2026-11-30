"""Metrics collection must not hold a transaction across the Docker API."""

from __future__ import annotations

import pytest

from app.services import system_metrics


@pytest.mark.db
def test_collect_ends_the_read_transaction_before_docker(db_session, monkeypatch):
    observed = {}

    def fake_counts():
        # The session must not be mid-transaction while Docker is queried: an
        # open transaction holds an ACCESS SHARE lock on lab_sessions and
        # blocks startup DDL such as DROP TRIGGER.
        observed["in_transaction"] = db_session.in_transaction()
        return 0, 0, 0

    monkeypatch.setattr(system_metrics, "_docker_counts", fake_counts)

    system_metrics.collect(db_session)

    assert observed["in_transaction"] is False
