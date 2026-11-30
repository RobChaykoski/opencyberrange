"""Tool requirements merge lab.yaml with the central requirement file."""

from __future__ import annotations

from app.services import lab_tools


def test_declared_tools_win_over_the_central_file():
    merged = lab_tools.tools_for_slug(
        "linux-1-1-ssh-service-detection", {"tools": ["nmap"]}
    )
    assert merged == ["nmap"]


def test_central_file_fills_a_lab_without_tools():
    merged = lab_tools.tools_for_slug("linux-1-1-ssh-service-detection", {})
    assert "nmap" in merged
    assert "terminal" in merged


def test_unknown_lab_returns_no_tools():
    assert lab_tools.tools_for_slug("does-not-exist", {}) == []
