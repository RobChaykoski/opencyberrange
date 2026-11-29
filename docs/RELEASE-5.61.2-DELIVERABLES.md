# Release 5.61.2 deliverables

Release date: **2026-11-29**  
Tag: `v5.61.2`  
Base: `v5.61.1`

## Delivered

| Item | Evidence |
|---|---|
| Kasm clipboard bridge | KasmVNC delegates the clipboard to the embedding page. The RangeBox now shows its clipboard panel for the Kasm transport, receives `clipboardrx`, sends `clipboardsnd`, and validates the iframe source. |
| Clipboard tests | Three unit tests: source validation, action filtering, send action. Frontend **29 files / 90 tests**. |

## Verification

- Frontend tests: 90 passed; production build succeeds.
- Backend unchanged from 5.61.1 (706 passed / 599 skipped).
- Contracts, outcomes, queue, and NICE mappings unchanged.
- Alembic unchanged: `0070_lab_submissions`.
- Supply chain: 146 files, 223 lab hashes; signed lock verified.

## Residual

- The 17 stale contract attestations from 5.61.1 still need a click each in the
  review UI. The list is in `docs/COMPETENCY-REVIEW-GUIDE.md`.
- Lab hints still use `<target-ip>`-style placeholders in several guided labs.
  They are documented as fill-ins but are easy to paste literally; a content
  pass should replace them with uppercase tokens.
