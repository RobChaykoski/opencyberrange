# Northwind API Gateway - Status Code Trust

A short web lab about the difference between routing and authorization.

- `403` on `/secret-panel` is a proxy decision, not a boundary: the app trusts
  `X-Forwarded-For` instead of the connection.
- `404` on `/api/v1/user` is routing: the collection is not addressable, the
  member route is.
- `405` on `POST /api/v1/user` is method shape, not absence.
- `/api/v1/admin` returns 403 for every variant: a decoy, so fuzzing alone
  cannot solve the lab.

Recover the analyst record at `/api/v1/user/1` and explain which status code
was misleading, what the proxy trusted, and which control prevents it.
