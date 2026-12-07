"""Shared guards for every file upload the platform accepts.

Two rules apply to all uploads, wherever they arrive:

1. **Limited to the expected content.** A handler declares the one shape it
   accepts (markdown pages, a lab ZIP, a SQL snapshot, a report file), caps the
   bytes before reading them all, and rejects anything else. Nothing here reads
   an unbounded stream.

2. **Sanitised, not merely refused.** Uploaded markdown is compiled into a
   static site served from the platform origin, and the app frames it. Raw HTML
   that survives to the browser can read the app's ``localStorage``. Every page
   is therefore rewritten to neutralise active content, and then verified: if
   anything active is still present the page is rejected rather than published.

The sanitiser escapes only the constructs that are actually dangerous, so a
security lab that *shows* ``<script>`` inside a fenced code block still uploads
and still renders as an example.
"""

from __future__ import annotations

import re
from html.parser import HTMLParser

# --- Limits -----------------------------------------------------------------

MAX_MARKDOWN_BYTES = 2 * 1024 * 1024        # 2 MB per page
MAX_MARKDOWN_TOTAL_BYTES = 50 * 1024 * 1024  # 50 MB per archive, uncompressed
MAX_ARCHIVE_ENTRIES = 500
MARKDOWN_SUFFIXES = (".md", ".markdown")


class UnsafeUpload(ValueError):
    """An upload that must not be published as-is."""


# --- Active content ---------------------------------------------------------

# Tags that execute, restyle, or replace the page.
_BLOCKED_TAGS = {
    "script",
    "style",
    "iframe",
    "frame",
    "frameset",
    "object",
    "embed",
    "applet",
    "base",
    "meta",
    "link",
    "form",
}
# Schemes that run code or rebind the document. data: is judged by media type
# below so ordinary inline images are not refused.
_BLOCKED_SCHEMES = (
    "javascript:",
    "vbscript:",
    "file:",
    "data:text/html",
    "data:application/xhtml",
    "data:image/svg+xml",
)
_URL_ATTRS = {
    "href",
    "src",
    "action",
    "formaction",
    "xlink:href",
    "data",
    "poster",
    "srcset",
    "background",
}

# Code regions are inert: Python-Markdown escapes their contents, so an XSS lab
# may legitimately show <script> in a fence. The sanitiser and the verifier
# share this one pattern, so they always agree on what counts as code.
_CODE_REGION_RE = re.compile(
    r"(?ms)^[ \t]*(?P<fence>`{3,}|~{3,})[^\n]*\n.*?^[ \t]*(?P=fence)[ \t]*$"
    r"|`[^`\n]*`"
)
_RAW_TAG_RE = re.compile(r"<[^<>]{1,500}>")
# Inline links/images and reference definitions. Capture the whole target so a
# data: URI is judged by its media type, not just its scheme.
_MD_LINK_RE = re.compile(r"(\]\(\s*<?\s*)([^)\s>]+)")
_MD_REF_RE = re.compile(r"(?m)(^[ \t]*\[[^\]\n]+\]:[ \t]*<?)([^\s>]+)")
# A replacement target that cannot execute and reads as deliberate.
_BLOCKED_TARGET = "#blocked-unsafe-link"


class _ActiveContentFinder(HTMLParser):
    """Report tags and attributes that can execute script or override the page."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.findings: list[str] = []

    def handle_starttag(self, tag, attrs):
        self._check(tag, attrs)

    def handle_startendtag(self, tag, attrs):
        self._check(tag, attrs)

    def _check(self, tag, attrs):
        tag = tag.lower()
        if tag in _BLOCKED_TAGS:
            self.findings.append(f"<{tag}>")
        for name, value in attrs:
            name = name.lower()
            if name.startswith("on"):
                self.findings.append(f"<{tag} {name}=...>")
                continue
            if name == "srcdoc":
                self.findings.append(f"<{tag} srcdoc=...>")
                continue
            if name in _URL_ATTRS and value and is_blocked_url(value):
                self.findings.append(f"<{tag} {name}={value[:40]!r}>")


def is_blocked_url(value: str) -> bool:
    """True when a URL target can execute code or rebind the document."""
    # Browsers ignore embedded whitespace and control characters in a scheme.
    compact = "".join(str(value).split()).lower()
    return compact.startswith(_BLOCKED_SCHEMES)


def _token_findings(token: str) -> list[str]:
    finder = _ActiveContentFinder()
    try:
        finder.feed(token)
        finder.close()
    except Exception:  # noqa: BLE001 - a parser that cannot read it cannot run it
        return ["unparseable HTML"]
    return list(finder.findings)


def scan_active_content(text: str) -> list[str]:
    """Return the active-content findings in a page (empty when safe).

    Markdown link targets are checked too, because ``[x](javascript:...)``
    reaches the browser as a live anchor without any raw HTML tag.
    """
    without_code = _CODE_REGION_RE.sub("", text)
    findings = _token_findings(without_code)
    for regex in (_MD_LINK_RE, _MD_REF_RE):
        for match in regex.finditer(without_code):
            if is_blocked_url(match.group(2)):
                findings.append(f"link to {match.group(2)[:40]}")
    return findings


def _sanitise_segment(segment: str) -> tuple[str, list[str]]:
    """Escape dangerous raw HTML and defuse dangerous link targets."""
    findings: list[str] = []

    def tag_repl(match: re.Match) -> str:
        token = match.group(0)
        found = _token_findings(token)
        if not found:
            return token
        findings.extend(found)
        # Escaping the opening angle bracket makes the whole tag literal text;
        # it renders as the author wrote it instead of disappearing.
        return "&lt;" + token[1:]

    def link_repl(match: re.Match) -> str:
        target = match.group(2)
        if not is_blocked_url(target):
            return match.group(0)
        findings.append(f"link to {target[:40]}")
        return match.group(1) + _BLOCKED_TARGET

    cleaned = _RAW_TAG_RE.sub(tag_repl, segment)
    cleaned = _MD_LINK_RE.sub(link_repl, cleaned)
    cleaned = _MD_REF_RE.sub(link_repl, cleaned)
    return cleaned, findings


def sanitize_markdown(text: str) -> tuple[str, list[str]]:
    """Neutralise active content in a markdown page, leaving code untouched.

    Returns the rewritten page and the findings that were neutralised.
    """
    parts: list[str] = []
    findings: list[str] = []
    last = 0
    for match in _CODE_REGION_RE.finditer(text):
        cleaned, found = _sanitise_segment(text[last:match.start()])
        parts.append(cleaned)
        findings.extend(found)
        parts.append(match.group(0))
        last = match.end()
    cleaned, found = _sanitise_segment(text[last:])
    parts.append(cleaned)
    findings.extend(found)
    return "".join(parts), findings


def decode_markdown(data: bytes, name: str) -> str:
    """Decode a page as UTF-8 text, refusing binaries and other encodings."""
    if b"\x00" in data:
        raise UnsafeUpload(f"{name}: binary content is not allowed in a workbook page")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise UnsafeUpload(f"{name}: workbook pages must be UTF-8 markdown")


def sanitize_markdown_bytes(data: bytes, name: str) -> tuple[bytes, list[str]]:
    """Sanitise one uploaded page and verify the result before it is written.

    Raises ``UnsafeUpload`` when the page cannot be decoded or when active
    content survives sanitisation.
    """
    text = decode_markdown(data, name)
    cleaned, findings = sanitize_markdown(text)
    remaining = scan_active_content(cleaned)
    if remaining:
        raise UnsafeUpload(
            f"{name}: active content survived sanitisation ("
            + ", ".join(sorted(set(remaining))[:3])
            + "). Move the example into a fenced code block."
        )
    return cleaned.encode("utf-8"), findings


def describe_findings(findings: list[str], limit: int = 3) -> str:
    """Short, stable summary of findings for a response body or log line."""
    unique = sorted(set(findings))
    summary = ", ".join(unique[:limit])
    if len(unique) > limit:
        summary += f" (+{len(unique) - limit} more)"
    return summary


def safe_member_basename(name: str) -> str:
    """Basename of a ZIP member, refusing traversal and absolute paths.

    Members are flattened to a single filename inside the target directory, so
    the archive cannot choose where a page lands.
    """
    raw = str(name or "").replace("\\", "/")
    if not raw or raw.startswith("/") or re.match(r"^[A-Za-z]:", raw):
        raise UnsafeUpload(f"Archive member {name!r} is not a relative path")
    if ".." in raw.split("/"):
        raise UnsafeUpload(f"Archive member {name!r} escapes the target directory")
    basename = raw.rsplit("/", 1)[-1]
    if not basename or basename in (".", ".."):
        raise UnsafeUpload(f"Archive member {name!r} has no usable filename")
    return re.sub(r"[^\w.\-]", "_", basename)
