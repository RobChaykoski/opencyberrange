"""Upload safety: every uploaded page is limited and sanitised.

The workbook is compiled into a static site served from the platform origin and
framed by the app, so a page that reaches the browser as live HTML can read the
app's ``localStorage``. These tests pin the two guarantees: the archive is
limited to markdown pages, and every page is neutralised before it is written.
"""

import io
import zipfile

import pytest

from app.services import workbook_builder
from app.services.upload_safety import (
    UnsafeUpload,
    decode_markdown,
    safe_member_basename,
    sanitize_markdown,
    sanitize_markdown_bytes,
    scan_active_content,
)


# --- Sanitising --------------------------------------------------------------


def test_benign_page_is_untouched():
    page = (
        "# Week 1\n\n"
        "Run `nmap -sV` and read the <details> block below.\n\n"
        "| Host | Port |\n|---|---|\n| 10.0.0.5 | 22 |\n"
    )
    cleaned, findings = sanitize_markdown(page)
    assert cleaned == page
    assert findings == []


def test_script_tag_is_neutralised():
    cleaned, findings = sanitize_markdown("# Hi\n\n<script>steal()</script>\n")
    assert "&lt;script>" in cleaned
    assert scan_active_content(cleaned) == []
    assert findings == ["<script>"]


def test_event_handler_is_neutralised():
    cleaned, findings = sanitize_markdown('<img src="x" onerror="steal()">')
    assert findings and "onerror" in findings[0]
    assert scan_active_content(cleaned) == []


def test_iframe_form_and_style_are_neutralised():
    page = '<iframe src="//evil"></iframe>\n<form action="/x"></form>\n<style>b{}</style>\n'
    cleaned, findings = sanitize_markdown(page)
    assert {"<iframe>", "<form>", "<style>"} <= set(findings)
    assert scan_active_content(cleaned) == []


def test_nested_script_in_an_attribute_is_rejected():
    # A tag whose attribute value contains "<" cannot be rewritten as literal
    # text, so the page is refused rather than published.
    with pytest.raises(UnsafeUpload):
        sanitize_markdown_bytes(
            b'<iframe srcdoc="<script>steal()</script>"></iframe>', "page.md"
        )


def test_javascript_link_is_defused():
    cleaned, findings = sanitize_markdown("[click](javascript:steal())\n")
    assert "javascript:" not in cleaned
    assert "#blocked-unsafe-link" in cleaned
    assert findings and findings[0].startswith("link to javascript:")
    assert scan_active_content(cleaned) == []


def test_reference_definition_link_is_defused():
    cleaned, findings = sanitize_markdown("[click][x]\n\n[x]: javascript:steal()\n")
    assert "javascript:" not in cleaned
    assert findings


def test_data_html_link_is_defused_but_inline_image_survives():
    blocked = "[x](data:text/html;base64,PHNjcmlwdD4=)\n"
    cleaned, findings = sanitize_markdown(blocked)
    assert findings and "data:text/html" in findings[0]
    assert scan_active_content(cleaned) == []

    image = "![shot](data:image/png;base64,iVBORw0KGgo=)\n"
    kept, kept_findings = sanitize_markdown(image)
    assert kept == image
    assert kept_findings == []


def test_svg_data_uri_is_defused():
    cleaned, findings = sanitize_markdown("[x](data:image/svg+xml;base64,PHN2Zz4=)\n")
    assert findings
    assert scan_active_content(cleaned) == []


def test_attribute_scheme_whitespace_is_not_a_bypass():
    cleaned, findings = sanitize_markdown('<a href="java\tscript:steal()">x</a>')
    assert findings
    assert scan_active_content(cleaned) == []


def test_fenced_code_keeps_attack_examples():
    page = "# Reflected XSS\n\n```html\n<script>alert(1)</script>\n```\n"
    cleaned, findings = sanitize_markdown(page)
    assert cleaned == page
    assert findings == []
    assert scan_active_content(cleaned) == []


def test_inline_code_keeps_attack_examples():
    page = "The payload is `<script>alert(1)</script>` in a field.\n"
    cleaned, findings = sanitize_markdown(page)
    assert cleaned == page
    assert findings == []


def test_surviving_active_content_is_rejected():
    # A ">" inside an attribute hides the handler from the tokeniser, so the
    # verifier catches it and the upload is refused instead of published.
    with pytest.raises(UnsafeUpload):
        sanitize_markdown_bytes(b'<img alt="a>b" onerror="steal()">', "page.md")


# --- Limits ------------------------------------------------------------------


def test_binary_page_is_rejected():
    with pytest.raises(UnsafeUpload):
        decode_markdown(b"# title\x00\x01binary", "page.md")


def test_non_utf8_page_is_rejected():
    with pytest.raises(UnsafeUpload):
        decode_markdown(b"# title \xff\xfe", "page.md")


def test_sanitised_page_is_written_as_utf8():
    cleaned, _ = sanitize_markdown_bytes(b"# Hi\n", "page.md")
    assert cleaned == b"# Hi\n"


@pytest.mark.parametrize("name", ["../escape.md", "/etc/passwd", "C:\\x\\y.md", ".."])
def test_unsafe_member_names_are_rejected(name):
    with pytest.raises(UnsafeUpload):
        safe_member_basename(name)


def test_nested_member_is_flattened():
    assert safe_member_basename("chapter/notes/01-intro.md") == "01-intro.md"
    # The flattening keeps the page inside the chapter directory.
    assert "/" not in safe_member_basename("a/b/c.md")


# --- Archive extraction ------------------------------------------------------


def _zip(files):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    return buffer.getvalue()


@pytest.fixture()
def workbook_docs(tmp_path, monkeypatch):
    """Point both writable roots at tmp_path.

    ``extract_upload`` calls ``_ensure_dirs``, which also creates the wiki
    output tree; leaving that at its default writes to ``/wiki_output`` and
    fails on a CI runner.
    """
    docs = tmp_path / "Workbook"
    monkeypatch.setattr(workbook_builder, "DOCS_DIR", str(docs))
    monkeypatch.setattr(workbook_builder, "WIKI_OUTPUT", str(tmp_path / "wiki"))
    return docs


def test_extract_sanitises_pages_before_writing(workbook_docs):
    result = workbook_builder.extract_upload(
        _zip({"01_intro.md": "# Intro\n\n<script>steal()</script>\n"}),
        "CH_TEST",
    )

    assert result["files_extracted"] == ["01_intro.md"]
    assert result["warnings"] and "Sanitised 01_intro.md" in result["warnings"][0]
    written = (workbook_docs / "CH_TEST" / "01_intro.md").read_text(encoding="utf-8")
    assert "&lt;script>" in written
    assert scan_active_content(written) == []


def test_extract_skips_non_markdown_and_empty_pages(workbook_docs):
    result = workbook_builder.extract_upload(
        _zip({"01_intro.md": "# Intro\n", "payload.exe": "MZ", "02_empty.md": "   \n"}),
        "CH_TEST",
    )

    assert result["files_extracted"] == ["01_intro.md"]
    joined = " ".join(result["warnings"])
    assert "non-markdown" in joined
    assert "empty" in joined
    assert not (workbook_docs / "CH_TEST" / "payload.exe").exists()


def test_extract_writes_nothing_when_a_page_is_unsafe(workbook_docs):
    with pytest.raises(UnsafeUpload):
        workbook_builder.extract_upload(
            _zip({"01_ok.md": "# Fine\n", "02_bad.md": b"# Bad \x00\x01"}), "CH_TEST"
        )
    assert not (workbook_docs / "CH_TEST" / "01_ok.md").exists()


def test_extract_rejects_too_many_entries(workbook_docs, monkeypatch):
    monkeypatch.setattr(workbook_builder, "MAX_ARCHIVE_ENTRIES", 2)
    with pytest.raises(ValueError):
        workbook_builder.extract_upload(
            _zip({"a.md": "# a", "b.md": "# b", "c.md": "# c"}), "CH_TEST"
        )
