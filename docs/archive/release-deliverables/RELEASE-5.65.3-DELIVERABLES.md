# Release 5.65.3 deliverables

Date: 2026-12-05

A patch that supersedes 5.65.2 before deployment. It carries the events archive,
the trilingual glossary, and the unmeasured-export fix in one deploy instead of
two.

## Why 5.65.3 exists

`v5.65.2` was signed and pushed, then two things happened before it reached a
host:

1. The export fix below landed on `main`.
2. The `v5.65.2` CI run was cancelled while in progress and re-run for the
   record; its code was already newer than the tag's tree.

Rather than deploy a tag missing a fix and immediately deploy again, `v5.65.3`
is cut from the current tree. `v5.65.2` remains signed and is not moved.

## What ships

| Change | Files |
|---|---|
| Analytics PDFs print a dash for a zero denominator, with a legend that says it means no evidence, not zero | `platform/backend/app/services/report_pdf.py` |
| Portfolio export reads **Not measured** for a missing score, with the same legend in Markdown and HTML | `platform/backend/app/services/portfolio.py` |
| Regression test for both rules | `platform/backend/tests/test_unmeasured_exports.py` |
| Release 6 scope corrected: 223 of 223 contracts reviewed (not 197 pending), 241 competencies, coverage audit `READY`, authentication hardening added to the remaining work | `docs/RELEASE-6-SCOPE.md` |
| `v5.65.2` content: events highlight and past archive, trilingual glossary, 188-term OQLF import, i18n plan | see [5.65.2 deliverables](RELEASE-5.65.2-DELIVERABLES.md) |

## Limit of the fix

The API JSON still returns `0.0` for a zero-denominator rate. Several callers do
arithmetic on it, and the UI already renders its own unmeasured state. The export
layer is where the rule is visible, so the change stops there rather than
altering analytics semantics.

## Verification at tag time

| Check | Result |
|---|---|
| `pytest tests/test_unmeasured_exports.py` | 4 passed |
| `supply_chain.py --check` | OK, 893 files / 223 labs |
| `documentation_map.py --check` | PASS |
| `check-links.py --mkdocs` | PASS |
| CI on `e20016f4` | see the tag run |

## Not included

- No database migration. Alembic remains `0080_beginning_level_names`.
- No French or Spanish UI.
- No change to authorization, tenancy, or lab runtime.

## Deployment

Development and production run 5.65.1 when this patch is cut. Rollback is
rebuilding `v5.65.1`; no data rollback is required.
