# Release 5.65.45 deliverables

Date: 12 December 2026

Fourth slice of the `system` tab extraction: the backups sub-tab is its own
component. This release also fixes a defect that shipped in 5.65.41.

## The defect

`AdminSystemSoftwarePanel` lost its `v-if` when it was extracted in 5.65.41, so
the software-integrity view rendered under **every** System sub-tab — health,
metrics, integrity, backups, tester, stress — not only under Software. It was
never seen because no one has opened the admin panel since: both production
administrators are MFA-gated. The gate is restored
(`v-if="systemSubTab === 'software'"`), which also returns the panel to
fetching only when it is shown.

This is the clearest argument for the open decision about admin verification: a
one-line regression survived two releases because the before/after screenshot
practice could not run.

## What moved

`AdminSystemBackupsPanel.vue` owns the snapshot view: the list table, create,
download, restore, delete, the upload-restore form, and the year heatmap. State:
`backups`, `backupsLoading`, `creatingBackup`, `restoringBackup`, `calendarDays`,
`deletingBackup`, `showRestoreUpload`, the five `restoreUpload*` refs. Functions:
`fetchBackups`, `fetchActivityCalendar`, `createBackup`, `downloadBackup`,
`confirmRestore`, `restoreBackup`, `onRestoreUploadFile`, `uploadRestoreBackup`,
`confirmDeleteBackup`, `deleteBackup`, `formatBackupSize`, `backupHeatmapData`.
It fetches both endpoints on mount, so the `activeTab` watcher no longer calls
them.

`Admin.vue`: 14,620 → 14,058 lines.

## Destructive paths

Unchanged by design, and therefore verified by test rather than by hand:

- **Restore** still requires both confirmations; the second defaults to false in
  the test so a single "yes" cannot start it.
- **Delete** still requires its confirmation naming the filename.
- **Download** still requires a reason of at least five characters before the
  request is made.
- **Upload** still sends `restore_now` from the checkbox and still tells the
  operator to sign in with a snapshot account when it restored.
- Endpoints, payloads, messages, and the refetch after success are identical.

The panel reports `refresh-health` instead of calling the parent's functions, so
a snapshot still clears the "last backup was N days ago" warning on the header
dot and the health view immediately.

## Styles

`backup-actions`, `file-name`, the restore overlay and its spinner, and the whole
heatmap block moved with their markup and were deleted from `Admin.vue`. Shared
rules (`panel-section`, `create-form`, `form-actions`, `checkbox-label`, the
table and cell classes, `btn--xs`, `btn--warning`, and the slide transition) are
copied into the panel and kept in the parent, as in the earlier slices.

## Verification

- Nine component tests: list load with sizes, failed load, create-then-refresh,
  the download reason gate, a download with the reason, restore behind two
  confirmations, delete behind a confirmation, upload with `restore_now`, and
  the heatmap's cells, month labels, and count.
- 210 frontend tests pass; lint reports 0 errors; the UI-string budget is
  unchanged at 5937 (31 strings moved between files).
- Production build and the bundle budget pass.
- No live admin capture, and no live restore: a restore replaces the database,
  so the destructive paths were exercised in component tests only.

## Deployment

Frontend only. No migration (Alembic stays at `0081_webauthn`); no lab images;
no configuration change.
