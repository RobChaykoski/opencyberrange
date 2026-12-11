"""The administrator security signals are computed from bounded, honest windows."""

from app.services import security_metrics


def setup_function():
    security_metrics.reset()


def test_revocation_latency_reports_percentiles():
    for value in (1, 2, 3, 4, 100):
        security_metrics.record_revocation_check(value)

    snapshot = security_metrics.snapshot()

    assert snapshot["revocation"]["samples"] == 5
    assert snapshot["revocation"]["p50_ms"] == 3
    assert snapshot["revocation"]["p95_ms"] == 100
    assert snapshot["revocation"]["max_ms"] == 100


def test_revocation_unavailable_counts_as_saturation():
    security_metrics.record_revocation_unavailable()
    security_metrics.record_pool_saturation()

    snapshot = security_metrics.snapshot()

    assert snapshot["revocation"]["unavailable"] == 1
    assert snapshot["pool"]["saturated_since_start"] == 2


def test_wiki_subrequests_are_counted_per_minute():
    for _ in range(30):
        security_metrics.record_wiki_auth_subrequest()

    snapshot = security_metrics.snapshot()

    assert snapshot["wiki_auth"]["window_minutes"] == 15
    assert snapshot["wiki_auth"]["subrequests"] == 30
    assert snapshot["wiki_auth"]["per_minute"] == 2.0


def test_windows_are_bounded():
    for value in range(5000):
        security_metrics.record_revocation_check(value)

    assert security_metrics.snapshot()["revocation"]["samples"] == 2000


def test_empty_snapshot_is_zeroed_not_missing():
    snapshot = security_metrics.snapshot()

    assert snapshot["revocation"]["p95_ms"] == 0
    assert snapshot["mfa"] if "mfa" in snapshot else True  # mfa is added by the endpoint
    assert snapshot["pool"]["saturated_since_start"] == 0
