# Release 5.65.49 deliverables

Date: 13 December 2026

The last piece of the admin users split: the user-details modal is its own
component, and the page keeps only whether it is open and which account it is
for.

## What moved

`AdminUserDetailsModal.vue` owns the account record: the identity header, the
four learning stats, the account facts, active sessions, the completion table
with its filter, and the per-exercise reset.

- **State:** `userDetails`, `loadingUserDetails`, `userCompletionFilter`,
  `resettingLab`.
- **Derived:** `filteredUserCompletions`, `userTrackCount`,
  `userHintsPerCompletion`.
- **Behaviour:** `load()` on open (watched on `open`/`userId`), `retryLoad()`,
  `resetLabForUser()`, and the role/status badge helpers, which had no other
  caller in the page.

The page keeps `showUserDetailsModal` and `userIdBeingViewed`, so the table's row
action is still `@view="openUserDetailsModal"` and the component takes `open` and
`userId` as props. Two events carry the rest:

- `edit` — the loaded account goes to the existing edit modal; the page closes
  the details view first, as before.
- `refreshed` — emitted after a reset so the users table refetches.
- `notify` — the page's toast channel, same as every other admin panel.

`Admin.vue`: 13,234 → 12,870 lines.

## Styles

The modal's rules were scattered across `Admin.vue`'s style block rather than
grouped, so they were lifted mechanically: a one-off script walked the scoped
block, kept every top-level rule whose selector mentions a class the modal uses,
and copied them into the component. The page keeps its copies because the users
table still uses several of them (`data-table`, `status-badge`, `user-track`).

## Verification

- **Before/after capture.** The capture script now also covers the users table
  and the details modal: it opens `/admin?tab=users`, screenshots the table,
  clicks the first row's **View details**, waits for the modal, and screenshots
  it. Baseline against 5.65.48: 9 of 9 surfaces (7 System sub-tabs, users table,
  details modal).
- Seven component tests: load on open, no fetch while closed, the completion
  filter and its clear action, reset behind a confirmation with the refetch and
  the two emits, Edit handing over the account, closing from the header and the
  footer, and a failed load with a retry that succeeds.
- 239 frontend tests pass; lint reports 0 errors; the UI-string budget is
  unchanged at 5937 (56 strings moved).
- Production build and the bundle budget pass.

## Deployment

Frontend only. No migration (Alembic stays at `0081_webauthn`); no lab images;
no configuration change.
