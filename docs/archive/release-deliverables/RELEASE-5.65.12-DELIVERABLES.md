# Release 5.65.12 deliverables

Date: 6 December 2026

A security and content patch. It closes the lab-compose boundary gap, removes
the SSO link takeover path, makes the lab egress policy match its documentation,
restricts the RangeBox VNC port, and replaces copied defensive guidance across
the Web labs.

## Security

### Lab compose validation is an allowlist

`validate_lab_compose` was a denylist. A top-level `volumes` entry with
`driver_opts: {type: none, o: bind, device: /}` could mount a host path as a
named volume; `security_opt: seccomp=unconfined`, `uts: host`, `cgroup: host`,
`ipc: container:<name>`, `sysctls`, `extends`, `include`, and host-path
`env_file`/build contexts also passed. Instructor uploads only warned.

The validator now refuses unknown top-level and service keys, host-backed
volumes, non-`no-new-privileges` security options, unapproved sysctls, host
namespace sharing, and unsafe paths. Uploads run the validator and fail with
`ZipValidationError`. All 224 authored compose files pass.

### SSO email linking

Linking an existing local account by verified email now disables local password
login, rotates the password hash, bumps `security_version`, and revokes sessions
and refresh families. Pre-registering an address no longer survives the link.

### Lab egress

The `DOCKER-USER` policy no longer accepts lab-to-lab traffic. Only the shared
target networks (`172.30.0.0/16`, `10.150.0.0/24`) are allowed, and the
per-source final `DROP` handles cross-lab traffic. `harden-lab-egress.sh`
removes old cross-lab ACCEPTs, and `--audit` fails on cross-lab or duplicate
rules. A live probe on development did not reproduce cross-lab reachability:
Docker's per-container `iifname` rules dropped it while the ACCEPT counter
stayed at zero. The rules were still wrong and are now removed.

### RangeBox VNC

`RangeBox/entrypoint.sh` allows `NOVNC_PORT` only from loopback and the proxy
range (`OCR_PROXY_CIDR`, default `10.200.0.0/16`) and drops every other source.
The image must be rebuilt for this to take effect.

## Content

- 16 Web labs received vulnerability-specific defensive takeaways instead of
  the copied authorization/input-validation text.
- Late hints in `web-1-7`, `web-1-8`, `web-2-1`, `web-2-2`, `web-2-3`, and
  `web-2-5` were delayed and rewritten to name the technique instead of
  printing the payload or path.
- The SQL injection quiz bank grew from 6 to 14 questions, covering
  remediation, detection, business impact, and secure development.

## Documentation

- `docs/translation/fr-ca-glossary.md` is the Quebec French authority for UI,
  email, and legal wording.
- `docs/reviews/RANGEBOX-SERIES-REVIEW-2026-12-06.md` records the RangeBox,
  RemnuxBox, UbuntuBox, egress, pinned-client, and UI findings.
- `docs/reviews/WEB-LABS-CONTENT-REVIEW-2026-12-06.md` records the content pass
  and the remaining curriculum decisions.

## Verification

| Check | Result |
|---|---|
| Backend suite (`-m "not db"`) | 894 passed, 109 skipped, 536 deselected |
| Frontend suite | 131 passed (40 files) |
| `validate-lab.py --all` | 223 clean, 0 warnings, 0 errors |
| `validate_lab_metadata.py` | 223 valid |
| `check-quiz-banks.py` | 25/25 valid |
| Authored compose files | 224 pass the new validator |
| Documentation map | PASS, 447 documents |
| Link check (MkDocs) | 1397 files, no broken links |
| Publication audit | 0 findings |
| OpenAPI export | current, 541 paths / 605 operations |
| Release 6 coverage | foundation ready; capstones and badges unchanged |

## Operational notes

- The RangeBox image rebuild is separate from the platform deploy.
- The host firewall rules apply on the next platform start or explicit
  `harden-lab-egress.sh` run; the release does not edit host firewall state
  directly.
- The boot watchdog units from 5.65.10 still need their one-time privileged
  install on each host.
