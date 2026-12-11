#!/usr/bin/env python3
"""Build the namespaced workbook wiki tree into a persistent volume.

The container mounts the repository read-only at /repo and the wiki volume at
/out. Only the source needed for a docs build is copied into a writable temp
directory, so the host checkout is never modified and the image always builds
from the same pinned MkDocs toolchain.

Output layout:
  /out/index.html
  /out/range/<track>/...
  /out/reference/<manual>/...
  /out/course/<course>/...   (when tools/wiki-gen/courses.json has entries)
"""

from __future__ import annotations

import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import nh3
import yaml

SRC = os.environ.get("WIKI_SOURCE_DIR", "/repo")
OUT = os.environ.get("WIKI_OUTPUT_DIR", "/out")

# nh3 sanitises HTML, but markdown link syntax never reaches it: `[x](javascript:...)`
# becomes a live anchor only after MkDocs renders the page. Defuse those targets
# here, using the same scheme list as the backend's upload guard
# (app/services/upload_safety.py).
_BLOCKED_LINK_SCHEMES = (
    "javascript:",
    "vbscript:",
    "file:",
    "data:text/html",
    "data:application/xhtml",
    "data:image/svg+xml",
)
_MD_LINK_RE = re.compile(r"(\]\(\s*<?\s*)([^)\s>]+)")
_MD_REF_RE = re.compile(r"(?m)(^[ \t]*\[[^\]\n]+\]:[ \t]*<?)([^\s>]+)")
_BLOCKED_TARGET = "#blocked-unsafe-link"

SOURCE_ITEMS = ("Workbook", "Manual-Lite", "tools/wiki-gen")
SOURCE_GLOBS = ("mkdocs*.yml", "wikis.yaml")
IGNORE = shutil.ignore_patterns(
    ".git",
    "__pycache__",
    "*.pyc",
    "node_modules",
    ".venv",
    "wiki",
    "wiki.prev",
)


def log(message: str) -> None:
    print(f"[wiki] {message}", flush=True)


def copy_source(work: str) -> None:
    for name in SOURCE_ITEMS:
        source = os.path.join(SRC, name)
        if not os.path.isdir(source):
            raise SystemExit(f"missing source directory: {source}")
        shutil.copytree(source, os.path.join(work, name), ignore=IGNORE)
    for pattern in SOURCE_GLOBS:
        for path in glob.glob(os.path.join(SRC, pattern)):
            if os.path.isfile(path):
                shutil.copy2(path, os.path.join(work, os.path.basename(path)))


def defuse_link_targets(text: str) -> str:
    """Replace markdown link/image targets that carry a script-bearing scheme."""
    def repl(match: re.Match) -> str:
        # Browsers ignore embedded whitespace in a scheme, so do we.
        compact = "".join(match.group(2).split()).lower()
        if compact.startswith(_BLOCKED_LINK_SCHEMES):
            return match.group(1) + _BLOCKED_TARGET
        return match.group(0)

    return _MD_REF_RE.sub(repl, _MD_LINK_RE.sub(repl, text))


def sanitize_markdown_sources(work: str) -> int:
    """Strip unsafe HTML and script-bearing links from Markdown before MkDocs.

    Instructor workbooks are uploaded as Markdown. MkDocs passes raw HTML
    through, and the wiki is served same-origin, so a <script> in a chapter
    would run with the platform's origin. nh3 keeps ordinary formatting markup
    (tables, links, emphasis) and removes script/iframe/object, event handlers,
    and javascript: URLs written as HTML. Markdown link syntax is handled
    separately because it only becomes an anchor after rendering.
    """
    changed = 0
    for root, _dirs, files in os.walk(work):
        for name in files:
            if not name.lower().endswith(".md"):
                continue
            path = os.path.join(root, name)
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
            cleaned = defuse_link_targets(nh3.clean(text))
            if cleaned != text:
                with open(path, "w", encoding="utf-8", newline="\n") as handle:
                    handle.write(cleaned)
                changed += 1
    return changed


def planned_sites(work: str) -> list[tuple[str, str, str]]:
    with open(os.path.join(work, "wikis.yaml"), encoding="utf-8") as handle:
        manifest = yaml.safe_load(handle) or {}

    rows: list[tuple[str, str, str]] = []
    for slug, cfg in (manifest.get("tracks") or {}).items():
        if cfg.get("config"):
            rows.append(("range", slug, cfg["config"]))
    for slug, cfg in (manifest.get("reference") or {}).items():
        if cfg.get("config"):
            rows.append(("reference", slug, cfg["config"]))

    courses_path = os.path.join(work, "tools", "wiki-gen", "courses.json")
    if os.path.isfile(courses_path):
        try:
            with open(courses_path, encoding="utf-8") as handle:
                courses = json.load(handle) or []
        except (OSError, ValueError) as exc:
            raise SystemExit(f"cannot read courses.json: {exc}") from exc
        if isinstance(courses, list):
            for course in courses:
                if isinstance(course, dict) and course.get("slug") and course.get("config"):
                    rows.append(("course", course["slug"], course["config"]))
    return rows


def build(work: str, output: str) -> None:
    os.makedirs(os.path.join(output, "range"), exist_ok=True)
    os.makedirs(os.path.join(output, "reference"), exist_ok=True)
    os.makedirs(os.path.join(output, "course"), exist_ok=True)

    sites = planned_sites(work)
    if not sites:
        raise SystemExit("wikis.yaml did not define any buildable sites")

    for namespace, slug, config in sites:
        if not os.path.isfile(os.path.join(work, config)):
            raise SystemExit(f"missing MkDocs config for {namespace}/{slug}: {config}")
        destination = os.path.join(output, namespace, slug)
        log(f"building {namespace}/{slug} ({config})")
        subprocess.run(
            ["mkdocs", "build", "-f", config, "--site-dir", destination, "--clean"],
            cwd=work,
            check=True,
        )

    index = os.path.join(work, "tools", "wiki-gen", "generated", "index.html")
    if not os.path.isfile(index):
        raise SystemExit("wiki generator did not produce an index.html")
    shutil.copy2(index, os.path.join(output, "index.html"))
    log(f"built {len(sites)} site(s)")


# A chapter carries its figures below the fold. MkDocs emits bare <img> tags, so
# the browser starts every one of them on page load, competing with the RangeBox
# desktop for bandwidth on a school connection. Mark content images lazy and
# async-decoded. Only <article> content is touched, so the header logo in the
# site chrome keeps its eager load; the first figure in a chapter stays eager too
# because it is usually the one above the fold.
_ARTICLE_RE = re.compile(r"(<article\b[^>]*>)(.*?)(</article>)", re.DOTALL)
_IMG_TAG_RE = re.compile(r"<img\b[^>]*>")
_HAS_LOADING_RE = re.compile(r"\sloading\s*=")
_HAS_DECODING_RE = re.compile(r"\sdecoding\s*=")


def _hint_article_images(article: str) -> str:
    first = True

    def repl(match: re.Match[str]) -> str:
        nonlocal first
        tag = match.group(0)
        hints: list[str] = []
        if first:
            first = False
            if not _HAS_LOADING_RE.search(tag):
                hints.append('loading="eager"')
        elif not _HAS_LOADING_RE.search(tag):
            hints.append('loading="lazy"')
        if not _HAS_DECODING_RE.search(tag):
            hints.append('decoding="async"')
        if not hints:
            return tag
        return f"<img {' '.join(hints)}{tag[len('<img'):]}"

    return _IMG_TAG_RE.sub(repl, article)


def add_image_loading_hints(root: str) -> int:
    """Return how many generated pages gained image loading hints."""
    changed = 0
    for path in glob.glob(os.path.join(root, "**", "*.html"), recursive=True):
        try:
            with open(path, encoding="utf-8") as handle:
                html = handle.read()
        except (OSError, UnicodeDecodeError):
            continue
        updated = _ARTICLE_RE.sub(
            lambda match: match.group(1)
            + _hint_article_images(match.group(2))
            + match.group(3),
            html,
        )
        if updated == html:
            continue
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(updated)
        changed += 1
    return changed


def replace_output(staged: str) -> None:
    os.makedirs(OUT, exist_ok=True)
    for name in os.listdir(OUT):
        path = os.path.join(OUT, name)
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            os.remove(path)
    for name in os.listdir(staged):
        shutil.move(os.path.join(staged, name), os.path.join(OUT, name))


def main() -> int:
    work = tempfile.mkdtemp(prefix="ocr-wiki-src-")
    staged = tempfile.mkdtemp(prefix="ocr-wiki-out-")
    try:
        log(f"copying source from {SRC}")
        copy_source(work)
        sanitized = sanitize_markdown_sources(work)
        log(f"sanitized {sanitized} Markdown source file(s)")
        log("generating wiki routing metadata")
        subprocess.run(
            [
                sys.executable,
                "tools/wiki-gen/generate.py",
                "emit",
                "--out",
                "tools/wiki-gen/generated",
            ],
            cwd=work,
            check=True,
        )
        build(work, staged)
        hinted = add_image_loading_hints(staged)
        log(f"added image loading hints to {hinted} page(s)")
        replace_output(staged)
        log(f"published to {OUT}")
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)
        shutil.rmtree(staged, ignore_errors=True)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"wiki build failed: {exc}") from exc
