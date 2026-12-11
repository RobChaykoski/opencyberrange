# Release 5.65.35 deliverables

Date: 10 December 2026

The second slice of the Admin users split: the search bar, filters, table, and
pagination are now `AdminUserTable.vue`. `Admin.vue` keeps the create form, the
import/export panel, the data, and every request.

## What moved

- `AdminUserTable.vue` owns the view state — search, five filters, sort, page —
  plus the filtering, sorting, pagination, and label helpers that only this
  table uses.
- The component takes `users` as a prop and emits `view`, `unlock`, `approve`,
  `edit`, `toggle-active`, and `delete` with exactly the argument the old inline
  handlers passed. Authorization, confirmation, and refetching stay in
  `Admin.vue`.
- The rules that styled this markup lived in `Admin.vue`'s scoped style block,
  which cannot reach a child component. They moved with the markup: tables,
  action buttons, status badges, VPN ticks, the toolbar, the identity cell, the
  responsive card layout below 900 px, and the pagination row. `Admin.vue` keeps
  the shared base rules (`.data-table`, `.status-badge`, `.action-btn`,
  `.empty-row`) that its other tables still render; the `.user-*` rules it no
  longer matches are dead and are removed in the next slice.

## Behaviour kept, and two small improvements

- Filters and the current page survive leaving the tab, as they did when the
  state lived in the parent. They now also survive a reload: the view state is
  kept in `sessionStorage` under `ocr_admin_user_filters`.
- The attention landing's "View locked" shortcut and the "Review new
  registrations" flow still jump into the table; they call the component's
  exposed `setStatus` / `setSearch`.
- The search field now spans its column. It previously rendered at the browser's
  default input width even though its wrapper was full width, which cut off the
  placeholder. This was visible in the before screenshot taken on 5.65.34.

## Verification

- 9 new component tests: row and label rendering, search and status filtering,
  the clear-filters path, attention ordering, every emitted action, 25-row
  pagination, the empty state, the exposed setters, and state across a remount.
  Frontend total: 163 tests.
- Production build and eslint clean; the UI-string budget stays at 5917 across
  129 files, i.e. the text moved file rather than growing.
- Before/after screenshots of the live Users tab at 1440×900 on the dev host as
  an MFA-enrolled administrator (see the deployment statement).

## Deployment

Frontend only. No migration; Alembic stays at `0081_webauthn`; no lab images.
