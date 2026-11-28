#!/usr/bin/env python3
"""Collect and verify the inline-script hashes for the generated wikis.

A hash-based CSP can replace `script-src 'unsafe-inline'` only if every inline
script the MkDocs Material theme emits is listed. This tool builds the sites,
extracts each inline `<script>` body, and compares the sha256 set with the
committed list.

Usage:
    python scripts/check-wiki-csp-hashes.py \\
        --mkdocs mkdocs-manual-lite.yml --mkdocs mkdocs-webpt.yml \\
        --write tools/wiki-gen/csp-script-hashes.txt

    python scripts/check-wiki-csp-hashes.py \\
        --mkdocs mkdocs-manual-lite.yml --mkdocs mkdocs-webpt.yml \\
        --check tools/wiki-gen/csp-script-hashes.txt

Exit: 0 when every found hash is listed (extra list entries are harmless),
1 when a hash is missing, 2 on a build/tool error.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_RE = re.compile(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", re.DOTALL | re.IGNORECASE)


class WikiHTML(HTMLParser):
    """Collect inline script bodies and on* attributes without regexes."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.handlers = 0
        self.hashes: set[str] = set()
        self._script: list[str] | None = None

    def handle_starttag(self, tag, attrs) -> None:
        lower = tag.lower()
        if lower == "script":
            if not any(name.lower() == "src" for name, _ in attrs):
                self._script = []
        else:
            self.handlers += sum(
                1 for name, _ in attrs if name.lower().startswith("on")
            )

    def handle_startendtag(self, tag, attrs) -> None:
        self.handle_starttag(tag, attrs)

    def handle_data(self, data) -> None:
        if self._script is not None:
            self._script.append(data)

    def handle_endtag(self, tag) -> None:
        if tag.lower() == "script" and self._script is not None:
            body = "".join(self._script)
            self.hashes.add(hashlib.sha256(body.encode("utf-8")).hexdigest())
            self._script = None


def scan_site(root: Path) -> tuple[set[str], int, int]:
    hashes: set[str] = set()
    pages = 0
    handlers = 0
    for path in root.rglob("*.html"):
        text = path.read_text(encoding="utf-8", errors="replace")
        parser = WikiHTML()
        parser.feed(text)
        parser.close()
        if parser.hashes:
            pages += 1
        hashes |= parser.hashes
        handlers += parser.handlers
    return hashes, pages, handlers


def build(config: str, site_dir: Path) -> None:
    subprocess.run(
        [
            sys.executable,
            "-m",
            "mkdocs",
            "build",
            "-q",
            "-f",
            str(ROOT / config),
            "--site-dir",
            str(site_dir),
        ],
        check=True,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--mkdocs",
        action="append",
        default=[],
        metavar="CONFIG",
        help="mkdocs config to build (repeatable)",
    )
    parser.add_argument(
        "--site-dir",
        action="append",
        default=[],
        metavar="DIR",
        help="already-built site to scan (repeatable)",
    )
    parser.add_argument("--write", metavar="FILE", help="write the hash list")
    parser.add_argument("--check", metavar="FILE", help="verify against a hash list")
    args = parser.parse_args()

    if not args.mkdocs and not args.site_dir:
        parser.error("pass at least one --mkdocs or --site-dir")

    tmp = Path(tempfile.mkdtemp(prefix="wiki-csp-"))
    roots: list[Path] = []
    for index, config in enumerate(args.mkdocs):
        site_dir = tmp / f"site-{index}"
        print(f"building {config} -> {site_dir}")
        try:
            build(config, site_dir)
        except subprocess.CalledProcessError:
            print(f"ERROR: mkdocs build failed for {config}", file=sys.stderr)
            return 2
        roots.append(site_dir)
    roots.extend(Path(item) for item in args.site_dir)

    hashes: set[str] = set()
    total_pages = 0
    total_handlers = 0
    for root in roots:
        if not root.exists():
            print(f"ERROR: site directory not found: {root}", file=sys.stderr)
            return 2
        found, pages, handlers = scan_site(root)
        hashes |= found
        total_pages += pages
        total_handlers += handlers

    print(
        f"scanned {len(roots)} site(s), {total_pages} page(s); "
        f"{len(hashes)} distinct inline-script hash(es), "
        f"{total_handlers} inline event handler(s)"
    )
    if total_handlers:
        print(
            "ERROR: inline event handlers exist; a hash-only CSP cannot allow them "
            "without 'unsafe-hashes'",
            file=sys.stderr,
        )
        return 1

    if args.write:
        target = Path(args.write)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("\n".join(sorted(hashes)) + "\n", encoding="utf-8")
        print(f"wrote {target.relative_to(ROOT) if target.is_absolute() else target}")

    if args.check:
        listed = {
            line.strip()
            for line in Path(args.check).read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")
        }
        missing = sorted(hashes - listed)
        if missing:
            print(
                f"FAILED: {len(missing)} inline-script hash(es) are not in "
                f"{args.check}",
                file=sys.stderr,
            )
            for item in missing:
                print(f"  sha256-{item}", file=sys.stderr)
            print(
                "A hash-only CSP would block these scripts. Regenerate the list "
                "and review the theme change.",
                file=sys.stderr,
            )
            return 1
        print(f"OK: every inline-script hash is listed in {args.check}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
