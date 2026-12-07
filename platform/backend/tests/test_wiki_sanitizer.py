"""Workbook Markdown is stripped of executable HTML before MkDocs renders it."""

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SPEC = importlib.util.spec_from_file_location(
    "build_wiki", ROOT / "platform" / "wiki-builder" / "build_wiki.py"
)
build_wiki = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = build_wiki
SPEC.loader.exec_module(build_wiki)


def test_script_and_iframe_are_removed(tmp_path):
    page = tmp_path / "chapter.md"
    page.write_text(
        "# Exercise\n\n<script>alert(1)</script>\n<iframe src='https://evil.example'></iframe>\n",
        encoding="utf-8",
    )

    changed = build_wiki.sanitize_markdown_sources(str(tmp_path))
    text = page.read_text(encoding="utf-8")

    assert changed == 1
    assert "<script" not in text
    assert "alert(1)" not in text
    assert "<iframe" not in text
    assert "# Exercise" in text


def test_safe_formatting_survives(tmp_path):
    page = tmp_path / "table.md"
    page.write_text(
        "| A | B |\n|---|---|\n| 1 | 2 |\n\n**bold** and <b>html bold</b>\n",
        encoding="utf-8",
    )

    build_wiki.sanitize_markdown_sources(str(tmp_path))
    text = page.read_text(encoding="utf-8")

    assert "| A | B |" in text
    assert "**bold**" in text
    assert "<b>html bold</b>" in text


def test_event_handlers_and_javascript_urls_are_removed(tmp_path):
    page = tmp_path / "handlers.md"
    page.write_text(
        "<img src='x' onerror='alert(1)'>\n<a href='javascript:alert(1)'>link</a>\n",
        encoding="utf-8",
    )

    build_wiki.sanitize_markdown_sources(str(tmp_path))
    text = page.read_text(encoding="utf-8")

    assert "onerror" not in text
    assert "javascript:" not in text


def test_markdown_link_targets_are_defused(tmp_path):
    """Markdown link syntax only becomes an anchor after rendering, so nh3
    never sees it. Both inline and reference forms must be defused."""
    page = tmp_path / "links.md"
    page.write_text(
        "# Links\n\n"
        "[inline](javascript:alert(1))\n\n"
        "![image](data:image/svg+xml;base64,PHN2Zz4=)\n\n"
        "[ref][a]\n\n"
        "[a]: https://example.org/ok\n"
        "[b]: javascript:alert(2)\n",
        encoding="utf-8",
    )

    build_wiki.sanitize_markdown_sources(str(tmp_path))
    text = page.read_text(encoding="utf-8")

    assert "javascript:" not in text
    # inline javascript:, the SVG data: image, and the javascript: reference.
    assert text.count("#blocked-unsafe-link") == 3
    # Ordinary links survive untouched.
    assert "https://example.org/ok" in text
