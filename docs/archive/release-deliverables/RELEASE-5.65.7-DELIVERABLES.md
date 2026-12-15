# Release 5.65.7 deliverables

Date: 2026-12-05

A security release from the frontend audit, plus three operational guides.

## Security fixes

| Finding | Change |
|---|---|
| Instructor workbook could run script in a same-origin wiki | Wiki builder sanitizes every Markdown source with `nh3` before MkDocs renders it; script, iframe, event handlers, and `javascript:` URLs are removed, tables and formatting kept |
| Deploy used a stale wiki-builder image | `deploy-inplace.sh` builds the wiki-builder image before rebuilding the wiki volume |
| Logout left the refresh token and impersonation keys | `clearSession()` clears local and session storage; called on logout |
| Failed impersonation restored the admin session | No refresh token is saved; a failed exit clears storage and forces `/login` |
| Clipboard `postMessage` used `"*"` | Target and validation use `window.location.origin` |
| Unsanitised links | `Practice`, `ThreatAwareness`, `CareerAtlas`, and `Admin` release links use `safeHttpUrl` |
| `TicketPanel` bypassed the shared renderer | Uses `renderMarkdown` (DOMPurify) |
| Deprecated header | `X-XSS-Protection` removed |
| Wildcard `frame-src` | `https:` and `http:` removed from both CSP definitions |
| `npm audit` non-blocking | Job-level `continue-on-error` removed; Python audit stays a labelled baseline. `npm audit --omit=dev` reports **0 vulnerabilities** |
| Vite dev server on all interfaces | Bound to `127.0.0.1` |

Tests: 125 frontend, 3 wiki-sanitizer.

## Guides

| Page | Purpose |
|---|---|
| [Instructor workflow guide](../../INSTRUCTOR-WORKFLOW-GUIDE.md) | Term setup, weekly loop, assessment, end of term, escalation |
| [Privacy and data flow](../../PRIVACY-DATA-FLOW.md) | Data map, flow, suppression, consent and erasure, OpenGRC boundary |
| [OpenGRC evidence integration examples](../../OPENGRC-EVIDENCE-EXAMPLES.md) | Payload shapes, framework mapping, anti-patterns |

## Not included

- Wiki CSP `unsafe-inline` remains: the sanitizer removes the injection vector;
  the durable fix is the split-origin default (ADR 0011).
- LTI `frame-ancestors https:` is unchanged pending the registered LMS origins.
- Refresh token remains in `localStorage`; moving it to an HttpOnly cookie is a
  design change, not a patch.
- Development still builds wikis with a host-side script, so the sanitizer
  applies to production and any deployment using the wiki-builder image.

## Deployment

Production runs 5.65.6 when this patch is cut. Rollback is `pre-v5.65.7`.
