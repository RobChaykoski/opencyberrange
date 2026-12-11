"""Generated workbook pages defer images that are below the fold."""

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

PAGE = """<!doctype html><html><body>
<header class="md-header"><img src="logo.png" alt="logo"></header>
<article class="md-content__inner md-typeset">
<h1>Chapter</h1>
<p><img src="figure-1.png" alt="lead figure"></p>
<p><img src="figure-2.png" alt="second"></p>
<p><img src="figure-3.png" alt="third"></p>
</article>
</body></html>
"""


def write_page(tmp_path, text=PAGE):
    page = tmp_path / "chapter" / "index.html"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(text, encoding="utf-8")
    return page


def test_lead_figure_stays_eager_and_the_rest_go_lazy(tmp_path):
    page = write_page(tmp_path)

    assert build_wiki.add_image_loading_hints(str(tmp_path)) == 1

    html = page.read_text(encoding="utf-8")
    assert '<img loading="eager" decoding="async" src="figure-1.png"' in html
    assert '<img loading="lazy" decoding="async" src="figure-2.png"' in html
    assert '<img loading="lazy" decoding="async" src="figure-3.png"' in html


def test_page_chrome_is_untouched(tmp_path):
    page = write_page(tmp_path)

    build_wiki.add_image_loading_hints(str(tmp_path))

    html = page.read_text(encoding="utf-8")
    assert '<img src="logo.png" alt="logo">' in html


def test_existing_attributes_are_not_duplicated(tmp_path):
    page = write_page(
        tmp_path,
        '<article><img src="a.png" loading="eager" decoding="sync">'
        '<img src="b.png" loading="lazy" decoding="async"></article>',
    )

    build_wiki.add_image_loading_hints(str(tmp_path))

    html = page.read_text(encoding="utf-8")
    assert html.count("loading=") == 2
    assert html.count("decoding=") == 2


def test_a_page_without_images_is_left_alone(tmp_path):
    page = write_page(tmp_path, "<article><p>No figures here.</p></article>")

    assert build_wiki.add_image_loading_hints(str(tmp_path)) == 0
    assert page.read_text(encoding="utf-8") == "<article><p>No figures here.</p></article>"


def test_non_html_files_are_ignored(tmp_path):
    (tmp_path / "notes.txt").write_text("<article><img src='x.png'></article>", encoding="utf-8")

    assert build_wiki.add_image_loading_hints(str(tmp_path)) == 0
    assert "loading=" not in (tmp_path / "notes.txt").read_text(encoding="utf-8")
