# Web labs content review — 6 December 2026

| | |
|---|---|
| Scope | `web-1-1` through `web-1-8`, `web-2-1` through `web-2-5`, `web-3-1` through `web-3-3`, and the `web-2-1` quiz bank |
| Method | Read-only content review of `lab.yaml`, `docker-compose.yml`, hints, tests, and quiz; no live learner walkthrough |
| Status | Copy fixes and hint timing applied; structural decisions recorded below as open |
| Reviewed against | `main` / `017df0dc` |

## What changed

### Defensive takeaways

Sixteen Web labs carried the same generic text: “Validate and encode input at
the server, enforce authorization on every object, and monitor unusual request
patterns.” That guidance belongs to IDOR and input-validation content, not to
reconnaissance, traversal, API, or command-injection labs. Each was replaced
with guidance specific to the vulnerability the learner actually exploited:

| Lab | Focus of the replacement |
|---|---|
| `web-1-1` | Directory listings, backup files, administrative paths |
| `web-1-2` | Version banners, default pages, patch level |
| `web-1-3` | Method allowlists, 405 responses, proxy parity |
| `web-1-4` | CSP, HSTS, `X-Content-Type-Options`, Referrer-Policy, Permissions-Policy; legacy `X-XSS-Protection` caveat |
| `web-1-5` | Asset inventory, forgotten services, CT-log monitoring |
| `web-1-6` | Inventory, disclosure minimisation, correlated enumeration |
| `web-1-7` | Path normalisation, allowlists, least privilege |
| `web-1-8` | Centralised file serving, one validation routine |
| `web-2-1` | Parameterised queries, least-privilege DB, password hashing |
| `web-2-2` | Object-level authz, debug endpoint removal, OWASP API Top 10 |
| `web-2-3` | Array-form process APIs, allowlists, process-creation monitoring |
| `web-2-4` | Auth consistency across API versions, RBAC, secrets, DB segmentation |
| `web-2-5` | Why blacklist filtering fails; native libraries, encoded/alternate separators |
| `web-3-1` | No reliance on hidden URLs, MFA, management-path alerting |
| `web-3-2` | Parameterised queries, DB least privilege, disabled file/command features |
| `web-3-3` | Defence in depth, segmentation, egress, post-exploitation monitoring |

### Hint timing

The later hints that reveal a working payload, exact path, or token location
were delayed. The text was left intact so a stuck learner still gets the same
support; it simply arrives later.

| Lab | Hint | Before | After |
|---|---|---:|---:|
| `web-1-7` | 2 (traversal example) | 16 | 20 |
| `web-1-7` | 3 (exact tokens) | 22 | 30 |
| `web-1-8` | 2 (depth concept) | 25 | 30 |
| `web-1-8` | 3 (exact paths) | 35 | 40 |
| `web-2-1` | 4 (payload list) | 15 | 25 |
| `web-2-1` | 5 (exact payload) | 20 | 30 |
| `web-2-1` | 6 (alternate syntax) | 25 | 35 |
| `web-2-1` | 7 (post-bypass) | 30 | 40 |
| `web-2-2` | 2 (which endpoint has tokens) | 18 | 25 |
| `web-2-2` | 3 (exact requests) | 24 | 32 |
| `web-2-3` | 2 (working payloads) | 16 | 22 |
| `web-2-3` | 3 (exact token commands) | 22 | 30 |
| `web-2-5` | 2 (`%0a` bypass) | 25 | 35 |
| `web-2-5` | 3 (token locations) | 35 | 42 |

### Hint text

The same late hints were rewritten to name the technique rather than supply a
working payload or exact path:

- traversal hints now describe walking up one directory at a time and matching
  an endpoint to its base directory, instead of printing
  `../../../etc/passwd` and the token paths;
- the SQLi hints describe quote, boolean, and comment techniques instead of
  listing `admin' --` and the other payloads;
- the API hints describe comparing documented, administrative, and debug
  endpoints and requesting them without an `Authorization` header, instead of
  printing the exact `curl` commands;
- the command-injection hints describe shell separators and a harmless `id`
  check, then point at the configuration and root-home locations, instead of
  printing the full `; cat ...` payloads;
- the filtered-injection hints describe an encoded newline and a raw query
  string, instead of printing `%0a` and `domain=example.com%0aid`.

The Week 3 hints received the same treatment:

| Lab | Hint | Change |
|---|---|---|
| `web-3-1` | 2 | describe an administrative path and page-source review; no tool command or portal name |
| `web-3-1` | 3 | delay 30→45; describe a default-credential pattern and the dashboard rather than print the credentials |
| `web-3-2` | 3 | delay 35→45; describe a UNION row that matches the column count, no payload |
| `web-3-3` | 3 | delay 60→70; describe the five-column UNION and the pivot, no payload |

### SQLi quiz

Added `secplus-sqli-7` through `secplus-sqli-14` to
`platform/labs/Web/web-2-1-basic-sql-injection-get/quiz.yaml`. The bank now has
14 questions and covers:

- why parameterised queries work;
- what causes SQL injection;
- detection and log indicators;
- business impact;
- least-privilege database accounts;
- remediation priority;
- secure-development detection;
- proof that a login bypass altered the query.

## Week 11 pass

The ten Week 11 labs still carried one generic takeaway ("Server-side
authorization, strict token validation, least-privilege runtime, and artifact
verification"). Each now names the controls for its own subject:

| Lab | Takeaway focus |
|---|---|
| `web-11-1` | API inventory, documentation auth, shadow APIs |
| `web-11-2` | Object- and function-level authorization, deny by default |
| `web-11-3` | Introspection off, field authz, depth/cost limits |
| `web-11-4` | Algorithm pinning, signature first, issuer/audience/expiry |
| `web-11-5` | Exact redirect URIs, state, PKCE, nonce, code reuse |
| `web-11-6` | Secret scanning, OIDC federation, workflow least privilege |
| `web-11-7` | Non-root, read-only FS, capability drop, no host mounts |
| `web-11-8` | RBAC, no privileged/hostPath, default-deny NetworkPolicy |
| `web-11-9` | SBOM, signature, provenance, deployment gate |
| `web-11-10` | Evidence-backed findings, control mapping, remediation |

`web-11-11` already had a specific ZAP-triage takeaway and was left unchanged.

## Checked, no change

- **`web-1-4` flag mismatch does not reproduce.** The lab definition and the
  automated test use the same `OCR{...}` value. There is no
  `OCR{REPLACE_ME}` in the current `lab.yaml`.
- **Difficulty labels were not changed.** See the open decisions below.

## Open decisions

1. **Difficulty labels.** The review argues `web-1-8`, `web-2-2`, and
   `web-2-3` read as beginner+ rather than intermediate. The schema has no
   beginner+ value, and changing the labels affects filters, analytics, and
   the visual level progression. Decide before the next pilot cohort.
2. **`web-1-5` title.** The lab teaches host and service discovery, not DNS
   subdomain enumeration. Renaming it to “Service Discovery” or “Attack Surface
   Discovery” changes the slug, workbook chapter, and pathway references, so it
   needs a coordinated change.
3. **`web-1-6` capstone.** The flag is reachable from a single
   `X-Internal-Path` header, so the other reconnaissance techniques are
   optional. Making the flag depend on multiple discoveries is a redesign, not
   a copy edit.
4. **Hints still name the technique.** The exact payloads and paths are gone,
   but a learner who waits still receives a strong nudge. Validate the new
   wording in a learner walkthrough before deciding whether to delay further.
5. **CTF-style artifacts.** Token files such as `token1.txt` and
   `/root/flag.txt` could become realistic configuration, export, or key files
   without changing the learning objective.
6. **`web-3-2` title.** The lab is called “SQL Injection to Shell” but the
   documented path stops at database access. Either rename it or add a real
   post-exploitation step; renaming changes the slug and pathway references.
7. **`web-3-3` topology.** The scenario says the database and internal host are
   unreachable from outside the application tier, but the topology allows direct
   access. Enforcing the segmentation is a runtime change, not a copy edit.

## Validation

| Check | Result |
|---|---|
| `validate-lab.py --all` | 223 labs clean, 0 warnings, 0 errors |
| `validate_lab_metadata.py` | 223 lab.yaml files valid against the schema |
| `check-quiz-banks.py` | 25/25 banks valid; 14 questions in the SQLi bank |
| YAML parse | all 223 lab.yaml files parse |

No learner walkthrough was performed, so the labs keep their existing
`review_status` value.
