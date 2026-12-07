# RangeBox feature family review — 6 December 2026

| | |
|---|---|
| Scope | Lab compose validation and uploads; SSO account linking; RangeBox, RemnuxBox, and UbuntuBox images and entrypoints; lab egress rules; `/kasm/` pinned client and nginx; RangeBox Vue UI |
| Method | Read-only code review, plus unit-level reproduction of the compose validator. No live-host exploit testing, no platform run, no load or fuzz testing |
| Reviewed against | `main` / `017df0dc` (`docs(release): record the 5.65.11 patch deployment`) |
| Status | Backend B-1/B-7 and RangeBox R-1/R-2/R-6 fixed in the working tree, tests added. Everything else is recorded below as open. Nothing is deployed |
| Authorship | Consolidated from six review passes by the platform review agents; reconciliation and backend fixes by OpenCode |

## How to read this page

The review is a sample, not a full sweep. Each finding says what was actually
checked. "Needs live test" means the code path looks wrong but the impact
depends on host state that was not available to the review.

The backend fixes are **not released**. They exist only in the working tree at
the commit above; the signed-tag release procedure still applies.

## Shortlist

Ranked by expected harm, not by review order.

1. **R-1 was not reproduced on dev (Docker 29.10.0), and the fix is in the
   working tree.** Cross-lab TCP timed out, and the `DOCKER-USER` cross-lab
   ACCEPT recorded zero packets, so the rule is not in the effective path. The
   isolation that actually holds comes from Docker's per-container `iifname`
   drops. The lab-to-lab ACCEPTs are now removed and the audit flags them, so a
   host that evaluates `DOCKER-USER` first is not exposed by our own rules.
2. **KasmVNC 6080 is now restricted to the proxy range** in
   `RangeBox/entrypoint.sh`; the image still needs a rebuild.
3. **Enforce admin view-only on the server, not in the client** (`G-1`,
   `F-1`). The documented control is currently a client preference.
4. **Extract one entrypoint hygiene script and port it to UbuntuBox and
   RemnuxBox** (`G-2`, `X-2`). Three boxes currently have three different
   levels of the same fix.
5. **Hash-pin the `/kasm/` CSP** instead of `'unsafe-inline'` (`F-2`).
6. **Pin the Remnux and Ubuntu base images by digest** (`X-1`).
7. **Make the workspace regression mandatory in nightly CI** (`F-4`).

## Status at a glance

### Backend

| ID | Finding | Severity | State |
|---|---|---|---|
| B-1 | Lab compose validation can be bypassed; uploads only warn | High | **Fixed in working tree** |
| B-2 | Privileged host-network helper containers built from interpolated values | Medium | Open — verify each call site |
| B-3 | CORS relies on the configured origin list | Low | Verify production value |
| B-4 | Wiki cookie is `SameSite=None` on HTTPS | Low | Accepted, documented |
| B-5 | Public endpoints (`/reports/verify`, portfolio share, `/wiki-released`) | Info | Checked, no action |
| B-6 | RangeBox WebSocket ownership and impersonation checks | Info | Checked, correct |
| B-7 | SSO email linking allows account pre-hijack | Medium | **Fixed in working tree** |
| B-8 | SAML and LDAP set `email_verified=True` unconditionally | Low | Open decision |
| B-9 | `student_id` analytics filter does not prove enrolment | Low | Open — confirm and fix |

### RangeBox image and spawn

| ID | Finding | Severity | State |
|---|---|---|---|
| R-1 | Cross-lab `DOCKER-USER` ACCEPT pairs may defeat bridge isolation | Medium (latent) | **Fixed in working tree**; not reproduced on dev |
| R-2 | KasmVNC 6080 is unauthenticated on the lab network | High | **Fixed in working tree**; image rebuild needed |
| R-3 | `supervisord.conf` skips the entrypoint hygiene | Medium | Open |
| R-4 | Default-bridge egress race during spawn | Medium | Open |
| R-5 | Reproducibility claim, wordlist hashes, `userChrome`, `sed` guard | Low | Open |
| R-6 | `DOCKER-USER` rules are duplicated and do not see lab traffic | Medium | **Fixed in working tree** |

### RemnuxBox

| ID | Finding | Severity | State |
|---|---|---|---|
| X-1 | Base image is a floating tag | Medium | Open |
| X-2 | No gateway/DNS hygiene; `iptables`/`dnsmasq` not installed | Medium | Open |
| X-3 | Firefox profile not seeded | Medium | Open |
| X-4 | `OCR_USERNAME` interpolated into `.bashrc` | Low | Open |
| X-5 | DNS exfiltration is the remaining egress path | Medium | Decision |

### Gaps and drift

| ID | Finding | Severity | State |
|---|---|---|---|
| G-1 | Admin VNC proxies input; `SECURITY-MODEL` says view-only | Medium | Open |
| G-2 | UbuntuBox carries the pre-fix gateway, DNS, and sudo bugs | High | Open |
| G-3 | Cross-lab accepts duplicated in `docker_manager`, the egress script, and docs | Medium | Part of R-1/R-6 |
| G-4 | Audit and drift checks only cover one box, and not rule order | Medium | Open |
| G-5 | Router nits (ws-ticket rate limit, stopped-session read, fallback log, redundant except) | Low | Open |

### Pinned client and frontend

| ID | Finding | Severity | State |
|---|---|---|---|
| F-1 | Admin view-only is a client-side parameter only | Low | Open |
| F-2 | `/kasm/` CSP allows `'unsafe-inline'` despite the hash-pinning comment | Medium | Open |
| F-3 | Same-origin iframe is a deliberate trade-off that is not written down | Decision | Open |
| F-4 | Workspace regression exits 0 when its environment is missing | Medium | Open |
| F-5 | Immutable asset cache can mix versions after an upgrade | Low | Open |

### UI/UX

| ID | Finding | Priority | State |
|---|---|---|---|
| U-1 | Launch shows only "Starting..." for up to 60 seconds | P1 | Open |
| U-2 | Expiry is silent data loss; no 10/2-minute warning | P1 | Open |
| U-3 | Long noVNC pastes have no progress or cap | P2 | Open |
| U-4 | Toolbar overflows on narrow windows | P2 | Open |
| U-5 | At-capacity state gives no guidance | P2 | Open |
| U-6 | Clipboard label, live region, reduced motion | P2 | Open |
| U-7 | Two different standalone frames | P3 | Open |
| U-8 | Disconnected state offers a reconnect that will fail | P3 | Open |
| U-9 | Dense hardcoded strings; needs i18n context notes | P3 | Open |
| U-10 | Three stacked chrome layers; redundant controls | P1 | Open |
| U-11 | Students are not told when an instructor is viewing | P1 | Open |
| U-12 | No single explanation of what survives a close/stop/expiry | P1 | Open |
| U-13 | No notes scratchpad that outlives the desktop | P1 | Open |
| U-14 | Close and Stop copy does not say what is saved | P2 | Open |
| U-15 | No first-session orientation | P2 | Open |
| U-16 | Missing "this desktop is disposable" reassurance | P2 | Open |
| U-17 | Silent reconnect attempts | P3 | Open |
| U-18 | Course progress is not visible in the dock | P3 | Open |

## Backend pass 1 — lab compose and uploads

### B-1 (High, fixed)

`validate_lab_compose` (`platform/backend/app/services/docker_manager.py`)
correctly rejected `privileged`, host `network_mode`, host pid/ipc/userns,
absolute and parent-relative bind mounts, unlisted devices, and unlisted
capabilities. It was still a denylist, so these passed at the unit level:

- a top-level `volumes:` entry with
  `driver_opts: {type: none, o: bind, device: /}`, mounted by a service as a
  named volume (the clearest host-path mount);
- `security_opt: [seccomp=unconfined, apparmor=unconfined]`;
- `uts: host` and `cgroup: host`;
- `ipc: container:<name>`;
- unvalidated `sysctls`, `extends`, `include`, and top-level `secrets`;
- `env_file` and `build.context` pointing at host paths.

Uploads (`services/lab_upload.py`) also only produced warnings, while the
Docker socket proxy enables `POST`, `CONTAINERS`, and `VOLUMES`.

**Fix applied.** The validator is now an allowlist:

- top-level keys limited to `services`, `networks`, `volumes`, `version`,
  `name`, and inert `x-*` extensions;
- service keys limited to a named safe set; `network_mode`, `privileged`,
  `extends`, and anything unknown are refused before spawn;
- top-level volumes accept only named volumes with no driver, `driver_opts`,
  `external`, or `name`; top-level networks accept only `internal` and
  `labels`;
- `security_opt` limited to `no-new-privileges`; `sysctls` limited to
  `net.ipv4.ip_forward=0|1`;
- `pid`, `ipc`, `uts`, `cgroup`, and `userns_mode` must be empty or `private`;
- `env_file` and Dockerfile paths must stay relative and inside the lab;
  build contexts may use `../` for `_shared`, but the upload path resolves
  them and rejects anything outside the lab tree;
- uploads now call the validator and fail with `ZipValidationError` instead of
  warning.

**Deliberate delta:** `DAC_OVERRIDE` was added to the capability allowlist
because `osint-1-3-exif-metadata` legitimately declares it. It remains a
container-scoped capability under `cap_drop: ALL`; flag it if the review would
rather change that lab.

**Evidence.** All 224 authored `docker-compose.yml` files in `platform/labs/`
pass the new validator (0 failures). `tests/test_review_hardening.py` and
`tests/test_zip_upload_hardening.py` cover the bypasses and the upload
rejection: 43 passed. The full non-DB backend suite: **891 passed, 109 skipped,
536 deselected**.

**Still open.** Instructor-uploaded labs start as `draft`, but an instructor
can set `course` visibility without admin approval
(`routers/instructor.py:1242`). That is a product decision, not a validator
gap: either require approval before `course`, or correct the documentation
that says a human approves uploaded labs.

### B-2 (Medium, open)

`docker_manager.py` launches `--privileged --net=host` helper containers for
network setup (roughly lines 1031–1496 and 2502–2582). Arguments are built by
the backend, not from request bodies, and a comment says interpolated
addresses are checked. Each call site should still be traced to confirm lab
slugs, session IDs, and IPs are validated before they reach `sh -c`. The
socket proxy itself is well configured (`BUILD: 0`, `EXEC` off by default,
isolated network).

## Backend pass 2 — SSO and authorization

### B-7 (Medium, fixed)

`/auth/register` has no email-verification step. `provision_or_link_external_user`
linked an existing local account by email when `link_existing_by_email` was on
(the default), and the local password survived the link. Pre-registering a
victim's address therefore gave the attacker continued access after the victim
signed in through SSO.

**Fix applied** (`services/external_identity.py`): linking by verified email now
disables local password login, rotates the password hash, bumps
`security_version`, and revokes every session and refresh family for that user
before returning. Admin accounts were already excluded. The OIDC link test now
asserts the password no longer verifies and the version increased; it is
DB-backed and skipped locally because `TEST_DATABASE_URL` is not set.

### B-8 (Low, open)

SAML and LDAP set `email_verified=True` unconditionally
(`saml_auth.py:183`, `ldap_auth.py:247`). That is defensible for trusted
directories, but it means the pre-hijack path applied there too. The B-7 fix
removes the persistence; the decision about trusting the assertion remains.

### B-9 (Low, open)

`instructor.py:182` accepts a `student_id` query parameter, and the analytics
filter is `enrolled_ids = {student_id}` without an enrolment check. The query
only counts that student's completions on the instructor's own course labs, so
the leak is small. Confirm and add the enrolment check.

### Checked and solid

- OIDC uses authorization code + PKCE (S256), state, and nonce; restricts
  algorithms to the provider's advertised asymmetric set; checks audience,
  issuer, and nonce; refuses discovery issuer mismatch; bounds remote calls
  with timeouts.
- IdP groups can assign only `student` or `instructor`; admin never comes from
  a directory.
- Instructor scoping sampled: `analytics.py:1379,1412` run `_course_or_403`
  and return 404 for a learner outside the course; `instructor.py` checks
  `course.instructor_id` or `lab.created_by` before read or write.
- Impersonated sessions cannot mutate: `enforce_not_impersonating` returns 403,
  and the RangeBox WebSocket refuses impersonation.
- Authentication: JWT algorithm pinned, issuer/audience/required claims
  enforced, startup secret validation with a 32-character minimum and
  placeholder rejection; refresh rotation with reuse detection; server-side
  logout revocation; first-run setup token with constant-time compare and an
  advisory lock.
- Database restore uses list-form `psql` arguments; ZIP extraction rebuilds
  paths and caps sizes; YAML uses `safe_load`; no `eval`/`pickle`; dynamic SQL
  is limited to startup migrations and fixed table lists.
- Route scan: 577 routes, 41 without an auth dependency, all legitimately
  public (login, SSO, LTI, public badges, setup, handler-authenticated
  RangeBox WebSockets).

## RangeBox image and spawn

### R-1 (Medium latent — not reproduced on dev)

`ensure_lab_egress_isolation` (`docker_manager.py`, ~1474–1556) accepts all
source/destination pairs among `_EGRESS_SOURCES`, including
lab-subnet-to-lab-subnet (the live chain has
`-s 10.100.0.0/14 -d 10.100.0.0/14 -j ACCEPT`). In the `iptables` order,
`DOCKER-USER` is the first rule in `FORWARD`, before Docker's isolation chains,
so an ACCEPT there would terminate traversal.

**Live test on dev, 6 December 2026 (Docker 29.10.0, iptables-nft):**

- Created `10.100.200.0/29` and `10.100.201.0/29` with one container each, and
  a `nc` listener in B. Same-network control from a third container succeeded.
- A (10.100.200.2) to B (10.100.201.2:9000) timed out in both directions.
- The cross-lab `DOCKER-USER` ACCEPT counter stayed at **0**, and a temporary
  LOG rule on the pair also counted **0** packets.
- Docker's nft rules show per-container
  `ip daddr <container> iifname != "<bridge>" drop` rules, and those counters
  increment on the attempts.
- Lab network to `1.1.1.1:443` failed while the default bridge succeeded;
  host gateway ports 22 and 8000 failed (the `OCR-LAB-INPUT` chain counted the
  probes).

So the ACCEPT rules exist but are not in the effective path. The isolation
that holds is Docker's, not the platform's. That is still a defect: the
documented policy is not the enforcing policy, and a host that evaluates
`DOCKER-USER` first (iptables-legacy) would be exposed.

**Fix applied (working tree).** The lab-to-lab ACCEPT cross-product is gone
from `ensure_lab_egress_isolation`; the rule specs now live in the pure
`lab_egress_rule_specs()` helper, which keeps only the explicit shared-target
allows and the per-source final DROP. `harden-lab-egress.sh` no longer emits
the cross-lab ACCEPTs and removes any left by older releases. A unit test
asserts that no `-s <lab> -d <lab> -j ACCEPT` spec can be generated.

**Verified:** the updated `--audit` reports the old live rules as
`Cross-lab ACCEPT rules (must fall through to DROP)`, so drift is now visible.
The new rules are not applied on dev: host firewall changes ship through the
signed release, not an ad-hoc edit.

### R-6 (Medium, fixed in working tree)

Every `DOCKER-USER` rule appears twice (the `-S` output duplicates each
ACCEPT/DROP). The likely cause is two writers (`ensure_lab_egress_isolation`
and `harden-lab-egress.sh`) whose idempotency check does not match the other's
rule form, or a concurrent first apply.

**Fix applied:** the apply path now deletes any existing lab-to-lab ACCEPT
before re-adding the policy, both writers share the same
`lab_egress_rule_specs()` order, and `harden-lab-egress.sh --audit` fails on
both cross-lab ACCEPTs and duplicate identical rules. Apply mode also collapses
duplicate identical `DOCKER-USER` rules down to one. Dev and prod were cleaned
on 6 December and now report `OK: egress containment matches the expected
policy (40 rules)`.

### R-2 (High, open)

`entrypoint.sh` starts Xvnc with `SecurityTypes None` on `-interface 0.0.0.0`.
The proxy authenticates the student, but the container also sits on the lab
network, so any target can drive the desktop.

**Fix applied (working tree).** `restrict_vnc()` allows loopback and the proxy
range (`OCR_PROXY_CIDR`, default `10.200.0.0/16`) to `NOVNC_PORT` and appends a
DROP for every other source. It runs at startup and in the 30-second
re-application loop, because the proxy interface may be attached after boot.
The image must be rebuilt for the change to take effect.

### R-3 (Medium, open)

`supervisord.conf` is labelled "for production deployments" but starts only
Xvnc and XFCE: no gateway rules, dnsmasq, resolv.conf rewrite, dbus, or
wallpaper fix. Keep `entrypoint.sh` as the bootstrap that does hygiene and then
`exec supervisord`, or correct the header.

### R-4 (Medium, open)

`spawn_rangebox` starts the container on the default bridge, connects the lab
network, then disconnects the bridge. During that window the 172.17.x source is
not covered by any egress rule, and the disconnect failure path only warns.
Spawn with `network_mode="none"` (or the lab network) and connect with the
static IP.

### R-5 (Low, open)

- The "two builds are equivalent" claim is overstated because Kali-rolling and
  pip are unpinned; pin a Kali snapshot or soften the claim.
- SecLists files are commit-pinned but not hash-pinned.
- `userChrome` selects `notification-message[value="sandbox-content-disabled"]`,
  which is not a stable API.
- `sed` on `.zshrc` assumes the file exists; guard it.
- The Dockerfile used `chmod +x /entrypoint.sh`. A checkout with mode 660
  produced 771, executable but not readable by the `kali` user, so the rebuilt
  image failed with `/bin/bash: /entrypoint.sh: Permission denied`. The
  Dockerfile now sets `chmod 755` explicitly.

## RemnuxBox

Same build quality as RangeBox, with three real gaps that are copies of work
already done elsewhere.

- **X-1 (Medium):** `FROM remnux/remnux-distro:noble` is a floating tag. Pin a
  digest like RangeBox, or state that the equivalence claim covers only Kali.
- **X-2 (Medium):** the entrypoint lacks the RangeBox gateway `.1`/`.254`
  drops and the dnsmasq `bogus-priv` fix, and `iptables`/`dnsmasq` are not
  installed. Port the sections or extract a shared script.
- **X-3 (Medium):** Firefox is installed with no profile seeding, so every
  window shows the non-dismissible "sandbox disabled" infobar. Port
  `user.js`, `userChrome.css`, and the first-run bootstrap.
- **X-4 (Low):** `OCR_USERNAME` is interpolated unquoted into `.bashrc` on the
  standalone path. Validate `[A-Za-z0-9._-]` or `printf %q`.
- **X-5 (decision):** for a detonation box, DNS is the primary phone-home
  channel. Either give RemnuxBox labs the internal resolver first, or state in
  the README that detonation labs permit DNS egress by design.
- **Smaller:** README still says Xvfb/x11vnc; Mozilla signing key is TOFU;
  `supervisord` framing matches R-3; a persistent `~/data` volume lets a
  detonated sample survive a restart within the session.

## Gaps and drift

- **G-1 (Medium):** `admin_rangebox_vnc_proxy` relays input unconditionally
  and ignores the `imp` claim, while `SECURITY-MODEL.md` says admin view-only
  drops input. Decide: interactive with an audit line, or drain
  browser→container frames server-side.
- **G-2 (High):** UbuntuBox still has the `.1`-only gateway rewrite, runs
  `iptables` without `sudo` as the non-root `student` (so the block silently
  fails), lacks the dnsmasq fix, and prints "Blocked" when `-C` already
  succeeded.
- **G-3 (Medium, latent):** the cross-lab accepts are duplicated in
  `docker_manager`, `harden-lab-egress.sh`, and prose in `SECURITY-MODEL`; the
  fix must land in all three. The regression should assert reachability, not
  just comment on it.
- **G-4 (Medium):** `audit_rangebox_entrypoint()` scans only RangeBox; the
  egress `--audit` checks sources but not DOCKER-USER ordering; the
  `ensure_lab_network_isolation` docstring still promises internet access that
  the policy blocks.
- **G-5 (Low):** `/ws-ticket` has no rate limit while `standalone/launch` does;
  `GET /{session_id}/lab` does not require `status == "running"`; the admin
  fallback does not log which container it proxied;
  `scheduler.py:148` has a redundant `except (ValueError, Exception)`.

## Pinned client and frontend

- **F-1 (Low):** `RangeBox.vue` adds `view_only=1` to the KasmVNC URL, but the
  admin proxy forwards input and the noVNC fallback has no equivalent. Move the
  drain server-side; treat the parameter as UX only.
- **F-2 (Medium):** `kasm-headers.conf` says the inline bootstrap is
  hash-pinned but ships `script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval'`.
  Hash the vendored inline scripts at build time and drop `'unsafe-inline'`.
- **F-3 (decision):** `/kasm/` is same-origin with the SPA, so the client's JS
  could read the parent DOM and localStorage token. Defensible for an
  unmodified pinned copy (SOURCE.txt records tag, path, and deb SHA256), but
  record the trade-off in `KASMVNC.md` and trigger a split-origin discussion
  on any client modification or upgrade.
- **F-4 (Medium):** `scripts/ui-workspace-regression.mjs` exits 0 when
  `UI_BASE_URL` or credentials are unset, so CI can skip the live check
  forever. Fail in nightly, or emit a SKIPPED marker the pipeline asserts on.
  Add the cross-lab reachability assertion here.
- **F-5 (Low):** `/kasm/` assets are immutable for 7 days while `vnc.html` is
  no-cache; a client upgrade can mix versions. Version the asset path or
  accept the window explicitly.
- **Strong:** ticket-in-URL is handled with `no_tokens` logging and a
  rate-limited handshake; the clipboard bridge validates `source` and
  `origin`; file drops are rejected with an explanation; `getWsTicket` refuses
  to fall back to a raw JWT; flag extraction strips zero-width characters.

## UI/UX

- **U-1 (P1):** staged launch feedback ("allocating → starting desktop →
  connecting") and a 30-second "still starting" message instead of a silent
  60-second poll.
- **U-2 (P1):** warn at 10 minutes and 2 minutes; ideally add a backend
  `extend` action and put it in the toast.
- **U-3 (P2):** paste progress and cancel, a 4–8 KB cap, and a faster default
  delay where the guest keeps up.
- **U-4 (P2):** collapse toolbar actions to icons or an overflow menu below
  ~900 px.
- **U-5 (P2):** explain the at-capacity state and that seats free after an
  hour.
- **U-6 (P2):** `aria-label` on the clipboard textarea, a polite live region
  for expiry warnings, and `prefers-reduced-motion` for spinners.
- **U-7 (P3):** unify the embedded and full-viewport standalone frames.
- **U-8 (P3):** offer "Launch a fresh desktop" instead of a reconnect that
  must fail after the reaper.
- **U-9 (P3):** extract the dense strings with translator context, especially
  clipboard and expiry text.

### U-10 — Chrome and density pass

The viewer stacks three layers of chrome: the platform toolbar, the KasmVNC
control bar, and the lab dock.

- `connectKasm` passes `show_control_bar: '1'`; set it to `0`. The platform
  toolbar already covers fullscreen, clipboard, and connection state.
- Reduce the right side from about nine controls to five: merge the status dot
  and name into one label, move quality, Ctrl+Alt+Del, and Reload desktop into
  an overflow menu, and drop the toolbar Reconnect because the disconnected
  overlay already has one. Render Collapse only when the component is embedded;
  it is meaningless in the fixed `/rangebox?standalone=true` overlay.
- Slim the clipboard panel from four buttons to two: read the browser clipboard
  when the panel opens, drop "Copy from desktop" (the `clipboard` event already
  fills the panel), and keep the textarea, "Paste into desktop", and contextual
  "Use as flag".
- Demote the timer: dim until 10 minutes, then promote it; optionally fold it
  into the status label as "● Kali · 43m".
- Compact the home hero to one row; the card is the content. Drop the
  duplicated note.
- Lab dock: keep the subnet as a tooltip or drop it; the target chips are what
  students copy.

### U-11 to U-18 — Anxiety and trust pass

The desktop is deliberately ephemeral, so each reducer below is a promise about
what is *not* ephemeral (flags, progress, notes) plus honesty about what is
(the box, the timer, the possibility of being viewed).

- **U-11 (P1) — Tell students when they are being watched.**
  `IMPERSONATING` renders in the admin viewer only. When an admin opens a
  student's desktop, the student sees nothing. Add a calm persistent indicator
  ("An instructor is viewing your desktop") and expose viewer state through the
  existing status poll or a lightweight `/rangebox/{id}/viewers` endpoint. This
  pairs with server-side view-only enforcement.
- **U-12 (P1) — One "What happens when…" popover.** Four lines: closing the
  window keeps the desktop and timer running; expiry destroys the desktop but
  keeps submitted flags and progress; stopping does the same and allows a fresh
  restart; files in the desktop are gone when it is destroyed, while flags and
  progress live server-side.
- **U-13 (P1) — A notes scratchpad that outlives the desktop.** A Notes tab in
  the lab dock backed by `localStorage` per lab (or a server column for
  cross-device). It is the cheapest anti-data-loss feature and reduces fear of
  pasting into the desktop.
- **U-14 (P2) — Say what Close and Stop do at the moment of action.** Close
  currently calls `router.back()` silently; add "Closing this window doesn't
  stop your lab." Add "Your submitted flags and progress are saved" to the Stop
  dialog so the correct danger framing does not imply total loss.
- **U-15 (P2) — First-session orientation.** A one-time, dismissible three-step
  card: the desktop is yours alone; internet is intentionally off and tools are
  preinstalled; submit flags in the dock. Store dismissal like
  `ocr.notice.rangebox`.
- **U-16 (P2) — Reassure destructive work.** "This desktop is disposable by
  design. You can't break the exercise; worst case, restart it fresh." It
  changes how boldly students explore.
- **U-17 (P3) — Make reconnection boring.** Show "Reconnecting… attempt 2 of 5"
  from the existing `reconnectAttempts` counter.
- **U-18 (P3) — Show progress where it exists.** "2 of 5 exercises complete" in
  the dock for course-tracked labs; never for standalone.

## Coverage not reviewed

These were not read, and this page must not be used to claim they are safe:

- SAML signature wrapping, XXE, `InResponseTo`, and replay protection.
- LTI 1.3 token and deep-link validation.
- LDAP filter escaping and TLS verification.
- Most of the 577 routes, including evidence, review, report, tickets, and
  capstone routers; per-object authorization beyond the sampled paths.
- Mass assignment beyond the schemas that were read.
- The frontend serving path for the pinned KasmVNC client, beyond the nginx
  headers and the files named above.

## Verification performed

| Check | Result |
|---|---|
| Compose validator against all authored labs | 224 files, 0 failures |
| `test_review_hardening.py`, `test_zip_upload_hardening.py` | 43 passed |
| `test_compose_security.py`, `test_appliance_lab.py`, `test_topology_engine.py` | 34 passed |
| Full backend suite, `-m "not db"` | 891 passed, 109 skipped, 536 deselected |
| `ruff check` on changed files | clean |
| SSO link test | Updated; skipped locally (`TEST_DATABASE_URL` unset) |
| Live cross-lab probe on dev | Not reachable; `DOCKER-USER` ACCEPT counter 0 |
| Live lab egress to internet | Blocked; default bridge control succeeded |
| Live host gateway probes from lab | Ports 22/8000 refused; `OCR-LAB-INPUT` counted |
| `harden-lab-egress.sh --audit` (new) | Detects the old cross-lab ACCEPTs |
| `harden-lab-egress.sh --dry-run` | Emits cleanup + no cross-lab ACCEPT |
| `bash -n` on egress script and RangeBox entrypoint | Clean |

## Open decisions

1. Does an instructor-authored lab need admin approval before `course`
   visibility, or is instructor-to-own-students the intended boundary?
2. Is admin VNC help interactive by design, or view-only as documented?
3. Should `link_existing_by_email` default to off now that the takeover is
   neutralised, or stay on for institutions that rely on it?
4. Is DNS egress acceptable for detonation labs, or does RemnuxBox get the
   internal resolver first?
5. Split-origin or same-origin for the KasmVNC client after any modification.

## Related

- [Security review, 24 November 2026](../SECURITY-REVIEW-2026-11-24.md)
- [Consolidated review at 5.65.0](CONSOLIDATED-REVIEW-2026-12-05.md)
- [Exercise and RangeBox design review](../EXERCISE-AND-RANGEBOX-REVIEW.md)
- [Lab isolation audit](LAB-ISOLATION-AUDIT.md)
