"""Exports must show unmeasured evidence as a dash or a label, never as zero."""

from app.services.portfolio import _score_label
from app.services.report_pdf import _pct


def test_pct_is_unmeasured_when_the_denominator_is_zero():
    assert _pct(0.0, 0) == "—"
    assert _pct(87.5, 0) == "—"


def test_pct_is_unmeasured_when_the_value_is_missing():
    assert _pct(None) == "—"
    assert _pct(None, 12) == "—"


def test_pct_still_formats_measured_values():
    assert _pct(0.0, 4) == "0.0% (n=4)"
    assert _pct(87.5) == "87.5%"


def test_portfolio_labels_a_missing_score_as_not_measured():
    assert _score_label(None) == "Not measured"
    assert _score_label(0) == "0"
    assert _score_label(42) == "42"
