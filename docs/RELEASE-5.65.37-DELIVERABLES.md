# Release 5.65.37 deliverables

Date: 10 December 2026

The edit-user modal leaves `Admin.vue`, and the styles the users tab no longer
uses are deleted.

## AdminUserEditModal

- The modal is now `AdminUserEditModal.vue`: identity fields, role and account
  state, privacy and age, the privileged password reset, and its own scoped
  styles.
- It takes `open` and `user` as props and emits `close`, `saved` (the parent
  refetches), and `notify` (the parent shows the toast). It owns the form state,
  validation, the partial-update payload, re-authentication, and the reset
  request, so a change to the flow touches one file.
- The form is hydrated when the modal opens or the account changes, and the
  privileged reset state is cleared on every close.
- Saving still sends only the fields that changed; the request, its error
  mapping, and the one-second close-after-save behaviour are unchanged.

## Shared helpers

Four helpers were duplicated between the two user modals and the page, so they
moved to modules both can import:

- `utils/userDisplay.js` — `displayName`, `userInitials`,
  `userAccountStatusLabel`
- `utils/apiErrors.js` — `parseApiError`
- `utils/passwordChecks.js` — `validatePasswordComplexity` (the length and
  character-class half of the admin rules)

`utils/passwordPolicy.js` keeps its own, stricter client mirror for
registration and self-service changes; the two are deliberately separate.

## Dead styles removed

`Admin.vue` still carried the rules for the extracted users table
(`.user-toolbar*`, `.user-table*`, `.filter-field*`, `.user-identity*`,
`.last-login*`, `.password-change-badge`, `.user-pagination`, `.link-button`,
and the 900 px card layout). Nothing in the template matched them any more;
177 lines are gone. The `.user-*` rules the edit modal still needs went with it
into the component.

## Verification

- 7 new component tests: pre-filled form, close without saving, partial-update
  payload, invalid email rejected before the API, under-13 consent required, the
  reset gate on username plus admin password, and the self-account path hiding
  the privileged reset. Frontend total: 176 tests.
- Production build and eslint clean; the UI-string budget stays at 5918.
- Live before/after screenshots of the modal at 1440×900 on the dev host with a
  real account (see the deployment statement).

## Deployment

Frontend only. No migration; Alembic stays at `0081_webauthn`; no lab images.
