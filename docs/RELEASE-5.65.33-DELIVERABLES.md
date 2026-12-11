# Release 5.65.33 deliverables

Date: 10 December 2026

A workbook bandwidth patch. A chapter with a dozen figures made the browser
start all of them at once, on the same link a learner's RangeBox desktop uses.

## Workbook images defer below the fold

`platform/wiki-builder/build_wiki.py` gained a post-build pass over the
generated HTML:

- content images inside `<article>` get `loading="lazy"` and
  `decoding="async"`, so figures below the fold are fetched when they come near
  the viewport instead of during page load;
- the first figure in a chapter keeps `loading="eager"` (with async decoding),
  because it is usually the one above the fold;
- page chrome — the header logo and any image outside the article — is left
  untouched, so it is never deferred;
- an image that already declares `loading` or `decoding` is not modified, so a
  workbook author can override the default per figure.

The pass runs on the staged output before it replaces the live wiki volume, so
a failed build still publishes nothing.

## Measured result — read this before expecting a win

Counted on the development volume after the rebuild:

| Measure | Value |
|---|---:|
| Workbook content images (inside `<article>`) | 75, across 74 pages |
| First figure on a page, left eager | 74 |
| Later figures, made lazy | 1 |
| Content images without a hint | 0 |
| Other `<img>` tags in the tree | ~8,400 — the site mark in the header and footer chrome of every page, a single cacheable URL |

The premise for this work was a figure-heavy chapter pulling dozens of images.
The published workbook does not look like that: chapters carry roughly one
figure each. So this release sets a correct default for future content rather
than fixing a current hotspot, and the honest bandwidth saving today is one
deferred image. The bigger cost per page is the repeated chrome mark, which is
one URL and therefore one cacheable request, not a per-page download.

## Why not `width`/`height`

Reserving exact space needs each image's intrinsic size, which the builder does
not decode today. Lazy loading alone fixes the bandwidth contention; layout
stability for figures is left for a follow-up that reads the image headers.

## Verification

- 5 new tests in `platform/backend/tests/test_wiki_image_hints.py`: lead figure
  eager and the rest lazy, chrome untouched, existing attributes not
  duplicated, imageless page and non-HTML file untouched.
- `ruff` clean.
- The wiki volume is rebuilt by both deploy paths, so the hints take effect on
  the hosts with this release (confirmed against the served HTML; see the
  deployment statement).
- Signed supply-chain lock covers the wiki builder and the new test.

## Deployment

Backend image (the wiki builder ships in the platform tree), plus a wiki volume
rebuild that `deploy-inplace.sh` performs. No migration; Alembic stays at
`0081_webauthn`; no lab images change.
