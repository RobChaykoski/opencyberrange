# ADR 0011: The workbook is same-origin through the proxy

Status: **Accepted**
Date: 2026-11-29
Related: [Wiki origin split](../WIKI-ORIGIN-SPLIT.md),
[Design review](../DESIGN-REVIEW-2026-11-29.md)

## Context

The workbook was framed from a split origin derived by the TLS frontend:
`https://<host>:8443` whenever `wiki_origin` was empty. On a proxied deployment
that port went around the proxy and presented the container's self-signed
certificate. The host had an HSTS policy with `includeSubDomains; preload`, so
the browser refused the frame and offered no bypass. The workbook became
unreachable for every learner who had visited the site, and a signed review of
the workbook could not be completed.

## Decision

The workbook is served **same-origin under `/wiki/`**, on the host and
certificate the proxy already serves. `wiki_origin` is empty by default; a split
is opt-in, must be a hostname with a certificate browsers trust, and is never
derived or advertised by the platform.

The `:8443` listener remains only as a legacy option for a deployment that
explicitly sets it, and is no longer announced to the SPA.

## Consequences

- Any deployment works: IP address, LAN name, proxy, self-signed host.
- The wiki shares the SPA origin, so a script in the wiki could read SPA storage.
  This is accepted for the default; deployments that need storage isolation set
  a certified split hostname and keep the HttpOnly wiki cookie.
- `frame-src` no longer needs a wildcard port allowance; the default is `'self'`.
- The platform must never invent a browser-facing origin. If an origin is not
  configured, use the request's own.
