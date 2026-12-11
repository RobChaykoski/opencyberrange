# Release 5.65.36 deliverables

Date: 10 December 2026

Account deletion leaves the browser dialog. It was a `window.prompt` asking the
operator to type the username — blocking, unstyled, unlocalisable, and the only
place in the admin area where a mistyped name still deletes the wrong thing if
the prompt is copy-pasted past.

## ConfirmDialog gained a typed confirmation

- New optional props: `requireText` (the exact value needed) and `textLabel`.
- With `requireText` set, the dialog renders an input, focuses it on open, and
  keeps the confirm button disabled until the trimmed value matches exactly.
- The typed value is cleared every time the dialog opens, so a value from a
  previous attempt cannot carry over to a different account.
- The Escape handler now registers on mount as well as on open (an `immediate`
  watcher), which fixes dialogs that are created already open.

## Admin user deletion

- `deleteUser(id)` now resolves the account label and opens the dialog; the
  request runs in `confirmDeleteUser` with the same error handling as before,
  including the "account owns courses" message.
- The dialog shows the account name in the message and in the "Type … to
  confirm" label, and the button reads **Delete account** with a busy state.
- The pending-approvals tab's Reject button uses the same path, so it also asks
  for the typed name.

## Verification

- 6 new ConfirmDialog tests: modal semantics, confirm/cancel events, Escape
  when idle and when busy, the typed gate (partial, padded, exact), no input
  when not required, and clearing between opens. Frontend total: 169 tests.
- Production build and eslint clean; the UI-string baseline moved by one line.
- Live check on development after deploy: a disposable account is created,
  deleted through the dialog with a wrong name rejected and the right name
  accepted, and the row disappears (see the deployment statement).

## Deployment

Frontend only. No migration; Alembic stays at `0081_webauthn`; no lab images.
