# Release 5.65.39 deliverables

Date: 11 December 2026

The first two items from the TOGAF/SABSA gap analysis: the threat register now
has owners and expiry, and the health view shows four control-effectiveness
signals instead of availability only.

## 1. Risk ownership in the threat register

`docs/ARCHITECTURE.md` keeps the STRIDE/DREAD register unchanged and adds:

- **How this register is governed** — one accountable role per threat, a
  decision of `Tracked` / `Mitigate` / `Accept`, and an acceptance that expires
  (High ≤ 90 days, Medium ≤ 1 year, Low until the next review). An expired
  acceptance is treated as unreviewed and blocks the next release until renewed.
- **Review triggers** — re-score when a boundary, a control, or the deployment
  shape changes, not only on the calendar; host-boundary rows (T07, T09, T15)
  are re-checked whenever firewall or container policy changes.
- **Risk ownership and review** — a table of all twenty threats with the owning
  role, the decision, the review date, and a one-line note.

Six rows carry `Accept (proposed)`: the evidence supports carrying the residual
risk, but the named role has not signed it. The document says plainly that a
proposed acceptance counts as unreviewed and cannot be cited in a procurement
answer until the signature is recorded — the same discipline the three stale
contract re-attestations need, and the reason they are stale.

Owners are roles (`Backend lead`, `Operations lead`, `Security lead`, `Content
lead`, `Platform lead`) rather than names, so the file does not go stale when
staff change; the deploying organisation maps them to people in its own risk
register.

## 2. Security signals on the health view

A new card in **Admin → System → Health** reads
`GET /api/admin/system/security-metrics` (admin only) and shows four signals:

| Signal | Source | Window |
|---|---|---|
| Failed MFA per 1,000 sign-ins | `security_events` (`auth.mfa_failed`, `auth.login`) | last 24 h |
| Revocation check p95 (and p50) | in-process sample of the revocation query | since process start |
| Wiki auth subrequests per minute | `/api/auth/*` calls carrying nginx's `X-Original-URI` | last 15 min |
| Pool saturation events | the 503 handler and the fail-closed revocation path | since process start |

Each tile states its window, so a since-start counter is never read as a
24-hour figure. Thresholds colour two of them: an MFA failure rate above 50 per
1,000 and a revocation p95 above 250 ms turn amber.

The wiki number is deliberately the *subrequest rate*, not a cache hit ratio:
nginx cannot export its cache counters without extra plumbing, and the rate is
the outcome that matters — while the cache works, a class reading a chapter
produces a trickle of misses (one per cookie per 30 s) instead of one per asset.

Counters are per worker process, which matches the supported single-worker
deployment; the module docstring says a scale-out deployment should read these
from its metrics stack instead.

## Verification

- 5 backend tests for the counter windows (percentiles, unavailable counting as
  saturation, per-minute rate, bounded sample size, zeroed empty state).
- 3 frontend tests for the card (all four signals with windows, threshold
  colouring, unreadable response).
- 179 frontend tests pass; backend suite runs in CI; `ruff` and `eslint` clean.
- Live check on development after deploy: the card renders four tiles from the
  real endpoint as an MFA administrator (see the deployment statement).

## Deployment

Backend and frontend. No migration; Alembic stays at `0081_webauthn`; no lab
images.
