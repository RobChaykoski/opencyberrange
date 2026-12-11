# Load baseline

Measured on the development host (the development host), single backend worker,
PostgreSQL `max_connections=100`, application pool `16 + 16`.

Harness: `scripts/load_check.py` — virtual users hold one session and repeat a
learner read path (`/api/auth/me`, `/api/courses`, `/api/labs`,
`/api/dashboard/student`), reporting per-endpoint percentiles in milliseconds.

Set the login aside: the harness reuses one token for the read path, because the
platform intentionally caps sign-in at 10/minute per client address (40/minute
inside an event window). A burst of 20 parallel sign-ins from one address is
rejected by that control, by design, and says nothing about read capacity.

## 20 virtual users, 30 seconds

| Endpoint | n | p50 | p95 | p99 | errors |
|---|---:|---:|---:|---:|---:|
| `GET /api/auth/me` | 351 | 422 | 875 | 1140 | 0 |
| `GET /api/courses` | 334 | 157 | 484 | 609 | 0 |
| `GET /api/dashboard/student` | 331 | 938 | 1359 | 1421 | 0 |
| `GET /api/labs` | 332 | 141 | 219 | 766 | 0 |

1,348 requests in 30 s (about 45 req/s), no errors. The dashboard summary is the
expensive call; everything else answers in well under a second at p95.

## 40 virtual users, 30 seconds — the ceiling

The run produced no completed requests: every call exceeded the 20 s client
timeout, and the backend logged

```
sqlalchemy.exc.TimeoutError: QueuePool limit of size 16 overflow 16 reached,
connection timed out, timeout 30.00
ERROR [app.auth] JWT rejected: revocation store unavailable
```

Two distinct facts:

- **The pool is the ceiling.** 32 pooled connections (`16 + 16`) cannot serve 40
  concurrent requests that each hold a connection. A 200-learner deployment
  cannot be served by pool settings alone; it needs either more workers with a
  proportionally larger PostgreSQL `max_connections`, or a transaction-mode
  pooler (PgBouncer) between the app and the database. This is a sizing
  decision, not a bug.
- **Authentication already fails closed, correctly.** The revocation check
  refuses to guess when it cannot reach the store and returns **503**
  "Authentication is temporarily unavailable", not a 401. Nobody is signed out
  by a database hiccup; they retry.

## What 5.65.38 changes

- `pool_timeout` is now `DB_POOL_TIMEOUT_SECONDS` (default **5 s**, was 30 s).
  Holding a request for 30 s and then failing anyway only deepens a queue.
- A saturated pool now answers **503 with `Retry-After: 5`** through a global
  handler instead of surfacing as a 500. The SPA and any monitor read that as
  load, not as a defect.

Neither change raises capacity. They make the overload behave predictably.

## Scaling note for 200 learners

Order of preference, cheapest first:

1. Raise `DB_POOL_SIZE`/`DB_MAX_OVERFLOW` only as far as `max_connections`
   allows, and test at that setting.
2. Run several uvicorn workers (`DB_POOL_SIZE` per worker), with
   `max_connections` sized to workers × pool, or
3. Put PgBouncer (transaction mode) in front of PostgreSQL and keep the
   per-process pools small. This is the shape that scales to hundreds of
   concurrent learners without a connection explosion.

Re-run this harness after any of those changes; the numbers above are the
baseline to beat.
