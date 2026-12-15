# Release 5.65.38 deliverables

Date: 10 December 2026

A load check, and the two changes its first run justified. Full numbers and the
scaling note are in `docs/LOAD-TEST-BASELINE.md`.

## What the run found

At 20 virtual users the learner read path is healthy: p95 under 1 s except the
dashboard summary at 1.36 s, 1,348 requests in 30 s, no errors. At 40 users the
connection pool (16 + 16) is exhausted, requests wait 30 s and then fail, and
the pool timeout surfaces as a 500.

## pool_timeout

`DB_POOL_TIMEOUT_SECONDS` (default **5 s**, previously a hard-coded 30 s).
Waiting half a minute for a connection that never frees only deepens the queue;
five seconds refuses the request while the client can still retry usefully.
Deployments can raise it, but the default now fails fast.

## Saturated pool returns 503, not 500

A global handler for SQLAlchemy's pool `TimeoutError` answers:

```
503 {"detail": "The platform is busy. Please try again in a moment."}
Retry-After: 5
```

with a warning naming the path. A learner sees a retryable message instead of a
generic failure, and monitoring reads load rather than a defect.

The revocation check already behaved correctly under the same pressure and is
unchanged: it refuses to guess and returns 503, so a database hiccup does not
sign anyone out.

## Load harness

`scripts/load_check.py` is the tool used for these numbers: N threads, one
session each, a fixed read path, per-endpoint p50/p95/p99 and error counts, with
options to reuse a token (to set the per-IP sign-in limit aside) or to pass a
TOTP secret. It is deliberately *not* part of CI — it needs a live host.

## Verification

- 2 new backend tests: the handler returns 503 with `Retry-After` and logs the
  path.
- The full backend suite runs in CI on this commit.
- Re-run of the 40-user case on development after deploy (see the deployment
  statement): overload now produces fast 503s instead of 30-second stalls.

## Deployment

Backend only. No migration; Alembic stays at `0081_webauthn`; no lab images.
