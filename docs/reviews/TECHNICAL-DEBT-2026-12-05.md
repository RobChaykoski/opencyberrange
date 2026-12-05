# Technical debt review — December 2026

| | |
|---|---|
| Scope | Backend, frontend, release process, content pipeline |
| Verified against | `5.65.3` / `02b98036` on 5 December 2026 |
| Previous review | [November 2026](TECHNICAL-DEBT-REVIEW-2026-11.md) |

This page retires what is done, records what is still real, and adds the debt
created by the last month of work. Counts are from the tree, not from the
previous review.

## Closed since November

| Item | Evidence |
|---|---|
| Frontend has no unit tests | **39** test files; Vitest runs in CI |
| Competency contracts unreviewed | **223 of 223 reviewed**, 0 pending |
| Sync DB/Docker work in async handlers (RB-01) | Handlers are sync so FastAPI runs them in the threadpool; test covers it |
| Generated docs stale | Regenerated; `generate-curriculum-docs.py --check` is green |
| Backup encryption fail-open (RB-08) | Fail-closed; round-trip verified |
| Release tags unverifiable | Preflight pins the key, verifies the lock, and requires every triggered gate green |
| Event card markup duplicated | Extracted to `EventCard.vue`; 4 component tests pass |
| Unmeasured contract ambiguous | `_score_label` names the display helper; `_rate` documents that the API keeps numbers; tests cover both |

## Still open

| Area | Now | Action |
|---|---|---|
| `Admin.vue` monolith | **15,785 lines** (was 14,389) — growing | Extract tabs; start with the quality tab added in 5.64 |
| `admin.py` router | **4,920 lines** (was 4,496) | Split by domain; same change as the tab extraction |
| `docker_manager.py` | 4,089 lines | Split lifecycle, networking, and transport |
| Runtime Postgres 15 vs CI 17 | `postgres:15-alpine` in both compose files | Plan a 16/17 upgrade window with a restore drill |
| JWT in `localStorage` | `axios.js` reads `token` and `refresh_token` | Move to HttpOnly cookie; CSP is the current mitigation, not a fix |
| Retention growth | `retention-dispose.py` and `purge_erased_accounts.py` exist | Add a prune for `activity_events` and flag attempts, or document why they are kept |
| ESLint/bare-string growth | 5,857 strings across 120 files, reviewed exceptions only | Extract on touch; never raise the baseline without an entry |
| Repo sprawl on the workstation | Four trees plus backups | Archive the non-active trees; they cause wrong-tree edits |
| Lab registration is not part of deploy | The pre-upgrade production dump had **0 labs**; `discover_labs` had to be run by hand, and `lab_nice_metadata` is still empty | Run discovery in the deploy health step; fail the deploy when the catalogue is empty |

## New debt from the last month

| Item | Why it matters | Retire by |
|---|---|---|
| `doctor.py` is unwired | Useful, but nothing runs it and no test covers the report/exit logic | Call it from `install-platform.sh` and add a unit test |
| Release records drift | 5.65.0 shipped without a verification section; I backfilled it in December | Make the statement update part of the deploy step |
| Generator writes CRLF on Windows | Every generation shows modified-but-unchanged files | Write LF explicitly in the generators |
| Naming drift | "OpenCyberRange", "OCR", and "SWOCTS Cyber Range" mixed in docs | One sweep, following the documentation skill |

## Retire first

1. **Postgres major upgrade** - schedule it; the longer it waits, the larger the
   restore risk.
2. **`Admin.vue` tab extraction** - the largest, but it grows every release; the
   quality tab is the natural first cut.

## Deliberately not debt

Temporary conditionals in the setup wizard, the `check-pins` ratchet with
`continue-on-error`, and the legacy development split layout are known,
documented, and scheduled. They are not hiding.
