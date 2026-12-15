# Release 5.65.13 deliverables

Date: 7 December 2026

A hardening patch. It bounds what an uploaded workbook page can do, makes SSO
email linking an explicit decision for SAML and LDAP, stops the backend from
following an identity-provider URL to a link-local address, repairs two deploy
safety nets, puts memory ceilings on the platform services, and brings support
tickets under tenant row-level security.

## Uploads

### One guard for every uploaded page

Workbook pages are compiled into a static site served from the platform origin
and framed by the app, so a page that reaches the browser as live HTML can read
the app's `localStorage`. Two paths wrote pages into the workbook from an
instructor upload: the chapter endpoint and the `walkthrough/` directory of a
lab ZIP. Both now pass through `app/services/upload_safety.py`.

- The archive is limited to `.md`/`.markdown`, 2 MB per page, 50 MB
  uncompressed, 500 entries, UTF-8 text only. Binary, non-UTF-8, oversized, and
  empty pages are refused or skipped with a reason.
- Member names are flattened to a filename; traversal, absolute paths, and
  drive letters are refused.
- Nothing is written until every page passes, so a refused archive leaves the
  chapter as it was.
- Active content is neutralised rather than only rejected: `script`, `style`,
  `iframe`, `form`, `object`, `meta`, `link`, `srcdoc`, `on*` handlers, and
  `javascript:`/`vbscript:`/`file:`/script-bearing `data:` targets. Markdown
  link, image, and reference targets are defused too, because they only become
  anchors after rendering and `nh3` never sees them.
- The result is re-scanned and the upload is refused if anything active
  survives, so the rewriter and the verifier cannot disagree.
- Fenced and inline code are left byte-identical: a lab that demonstrates
  `<script>` still uploads and still renders as an example.
- The chapter endpoint now reports which file and construct was refused, and the
  lab-ZIP response lists skipped walkthrough pages.

The host-side wiki builder defuses markdown link targets as well, which closes
the same gap in content that never passes through an upload.

## Identity

### Email linking is opt-in for SAML and LDAP

`link_existing_by_email` defaulted to true for every provider kind. Only OIDC
asserts an `email_verified` claim; a SAML attribute or an LDAP `mail` value is
supplied by the directory and does not prove the address belongs to the person
signing in. With the default on, whoever could edit that attribute could take
over any non-admin local account sharing the address. The default is now true
only for OIDC; SAML and LDAP require an explicit administrator opt-in. Admin
accounts were already refused, and provisioning is unchanged.

### Outbound identity-provider requests

Discovery, token, JWKS, and the provider test now go through `sso_http_request`,
which refuses a URL that resolves to a link-local address — where cloud metadata
services hand out instance credentials — and checks every redirect hop. A
redirect on the token endpoint is an error rather than a second POST, so a
client secret is never replayed to an unvalidated host. Private ranges remain
allowed: an institution may host its IdP at 10.x or 192.168.x.

### Impersonation session restore

The "View As" snapshot now includes the refresh token. Without it, a 401 during
impersonation restored an access token that could never be refreshed.

## Operations

### Deploy safety net

`deploy-inplace.sh` guarded the pre-deploy backup and the rollback tag with
`-x` but invokes both through `bash`. A checkout with mode-664 files therefore
silently skipped the backup and the rollback tag. The guard is now `-f`.
`--force` is passed to `tag-release-images.sh`, so re-deploying the same tag no
longer fails the "tag already points at another image" guard and no longer needs
the tag moved by hand.

### Memory ceilings

The database (8 GB), backend (2 GB), Valkey (512 MB), and frontend (256 MB) now
carry `mem_limit`, overridable per host through `DB_`, `BACKEND_`, `VALKEY_`, and
`FRONTEND_MEM_LIMIT`. Both hosts have 61 GiB, and the database already reserves
2 GB of shared buffers.

## Tenancy

`journey_tickets` names a learner and was filtered by the service layer only. It
is now in the tenant map: the trigger derives the tenant from the learner and a
caller cannot choose it, and the table carries forced row-level security like
the rest of the learner-owned set. Rows written before this release keep the
column default and are visible only in the system-administrator support view.

## Verification

- 1587 backend tests and 133 frontend tests pass.
- The signed supply-chain lock covers 906 files and 223 lab hashes.
- The OpenAPI export, content-alignment gate, documentation map, and publication
  audit pass.
