# Wiki CSP hardening

Status: **hash list and CI gate shipped; the CSP flip is pending.** RB-06
remains partial until `script-src 'unsafe-inline'` is removed after a browser
check.

## Problem

The generated wiki locations send:

```
script-src 'self' 'unsafe-inline'
style-src  'self' 'unsafe-inline'
```

`unsafe-inline` in `script-src` removes most of the protection a CSP provides.
The wiki is same-origin with the application on a normal install, so an
injection in generated content runs with the user's session.

The generator comment says a nonce or hash scheme "would need the site builder
to stamp each page". That is true for per-page nonces, but not for hashes: the
inline scripts are build output, so their hashes can be computed after the
build and emitted into the same generated nginx blocks.

## Measured

Built **all 14 sites** with the current toolchain (`mkdocs 1.6.1`,
Material 9.8.0): 4,215 pages, **14 distinct inline-script hashes**, and **0**
inline event handlers. The list is committed as
`tools/wiki-gen/csp-script-hashes.txt`; the count is small enough to review by
eye and stable across sites because the scripts come from the theme, not the
content.

| Site | Pages | Distinct hashes | Inline event handlers |
|---|---|---|---|
| `mkdocs-manual-lite.yml` | 122 | 10 | 0 |
| `mkdocs-webpt.yml` | 334 | 10 | 0 |
| all 14 sites | 4,215 | 14 | 0 |

## Gate

`scripts/check-wiki-csp-hashes.py` builds sites, extracts every inline
`<script>` body, hashes it, and fails when a hash is not in the committed list.
It also fails if any inline event handler appears, because a hash-only CSP
cannot allow those without `unsafe-hashes`. CI builds `mkdocs-manual-lite.yml`
and `mkdocs-webpt.yml` (the two that together cover the union) and runs the
check, so a Material upgrade that changes the scripts is a deliberate update
rather than a silent break.

`--write` regenerates the list after a reviewed theme change.

## Option A — build-time hash list (recommended)

1. After `mkdocs build` for every site, walk the HTML, collect the text of each
   `<script>` without `src`, and sha256 it.
2. Union the hashes and emit `script-src 'self' 'sha256-…' …` into the
   generated wiki CSP in `tools/wiki-gen/generate.py` and the committed
   `platform/frontend/nginx-ssl.conf`.
3. Add a `--check` mode that rebuilds one representative site and fails when
   the committed hash list differs, mirroring `scripts/check-csp-hash.py` for
   the SPA.
4. Keep `style-src 'unsafe-inline'`: Material emits inline styles on nearly
   every element, and styles cannot execute script. Track that as the residual
   risk rather than pretending it is gone.

Cost: one build pass in CI, a generated hash block about 14–30 entries long.
Risk: a Material upgrade changes hashes; the `--check` gate makes that a
deliberate update rather than a silent break. If the hash list is wrong, pages
fail closed (scripts blocked), which is visible immediately.

## Option B — separate origin

Serve the wiki from its own hostname (the `:8443` workbook origin already
demonstrates the pattern) instead of a path on the app origin. `frame-ancestors`
then controls embedding, and an injection in wiki content cannot read the
application's cookies or storage.

Cost: DNS/TLS for a second name, a deployment change, and a migration note for
institutions that hard-code URLs. This is the stronger boundary and the right
end state for internet-facing multi-tenant installs, but it is an operational
change, not just a config edit.

## Recommendation

Ship Option A first: it removes `unsafe-inline` from `script-src` with no
deployment change and a CI gate. Then evaluate Option B for institutions that
run the wiki on a public hostname. Until A ships, the current CSP is honest but
weak, and `docs/TRACKED-EXCEPTIONS.md` keeps RB-06 partial.

## Validation checklist for the implementation

- [x] Hash collector runs over every built site, not per page.
- [x] The committed hash list is checked in CI; a missing hash fails the build.
- [ ] A page with a deliberately modified inline script is blocked in a browser
      after the CSP flip.
- [x] `style-src` residual documented with the Material upgrade path.
- [x] No inline event handlers in any generated page (currently 0).
