# Release 5.65.23 deliverables

Date: 10 December 2026

A navigation patch. It shortens the default sidebar and adds keyboard search,
without removing any destination.

## Sidebar

- The default sidebar keeps Workspace, Teaching, Learn, Your progress, and
  Administration visible.
- Tools, Explore, Governance, Operations, and Resources are behind a **More**
  toggle at the bottom. The choice is remembered in
  `localStorage` (`ocr.sidebar.more`).
- Nothing is deleted: opening **More** shows the previous navigation, and the
  search palette below reaches every page even when a section is collapsed.

## Command palette

- **Ctrl+K** (or **Cmd+K**) opens a search dialog from any page. It also opens
  from the sidebar's **Search pages** button.
- Destinations are filtered by the signed-in role, so a student never sees admin
  entries and an instructor sees reports and evidence review.
- Arrow keys move, Enter opens, Escape closes, and the list is exposed as a
  `listbox` with `aria-selected`.

## Verification

- Frontend: 136 passed, including updated sidebar tests for the default and the
  More toggle.
- Production build succeeds.
- Signed supply-chain lock covers 915 files and 223 lab hashes.
- Content-alignment, documentation map, publication audit, OpenAPI export, and
  release-proof gates pass.

## Deployment

No migration. Alembic stays at `0081_webauthn`. Both images are rebuilt for the
version bump; no lab images change.
