# 2027 tracks — Identity and Access Management + Vulnerability Management

Source contract: `docs/CURRICULUM-TRACKS-2027.md` and the `planned` chapters in
`curriculum-manifest.yaml`. The existing Identity track already covers the
fundamentals (`IAM01`, six labs at levels 1–2). This file supplies one
flagship CTF-format lab for each planned chapter `IAM02`–`IAM09` and
`VM01`–`VM08`. Slugs are proposed here using the catalogue convention; keep
or adjust them when the manifest entries are created. All targets are local
containers or simulators; no live cloud tenant, directory, or production
scanner is used.

## Identity and Access Management (`identity`)

### `identity-3-1-active-directory-kerberos`

**Title:** Active Directory and Kerberos — Ticket Granting in a Simulated Domain · **Track/Level:** identity / 3 · **Difficulty:** intermediate · **Minutes:** 90 · **Points:** 350 · **Prerequisites:** `identity-1-1-secure-authentication`, `identity-1-2-oauth-oidc-sso`
**Flag:** `OCR{kerberoastable_service_account_principal}`
**Scenario:** `trailline.lab.example` is a fully simulated directory fixture (JSON/LDAP-like endpoint, no live domain). An over-privileged application service account has a weak password and is exposed through an SPN. Enumerate the directory, identify the Kerberoastable service principal, and state the tiering fix.
**Objective:** Explain Kerberos TGS-REP, find an exposed service principal, and propose tiered administration, gMSA, and strong key controls.
**Environment:** `ad-sim:8080` (`/directory/users`, `/directory/spns`, `/tickets/request`, `/directory/log`); synthetic `trailline.lab.example` users only.
**Tasks:** (1) Enumerate users/SPNs and find the account whose SPN is not a gMSA; (2) Explain what a service ticket reveals and what it does not; (3) Identify the privilege path from the account to a tier-1 asset; (4) Recommend gMSA/AES/strong password plus tier separation.
**Hints:** (10m) Filter `/directory/spns` for accounts with `msDS-GroupManagedServiceAccount: false`; (30m) A service ticket is offline-crackable only if the key is weak; (50m) Check the account's group membership against tier-1 nodes.
**Test steps:** `curl -fsS http://{target.ad_sim}:8080/directory/spns` returns rows; Python finds `svc-report` as non-gMSA SPN → `exposed_spn`; POST `{account, control}` to `/flag` → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `control_rationale`. Report questions: which identity or trust boundary failed, which evidence supports the conclusion, and what does the proposed control leave open?
**Workbook / quiz:** "AD and Kerberos": TGT/TGS flow; tiering table; 3-question quiz.
**Instructor key:** `svc-report` (non-gMSA, `PasswordNeverExpires`, member of `Reporting-Admins`) is the Kerberoastable path. Fix: convert to gMSA or 32+ char rotation, remove tier-1 membership, monitor 4769 anomalies.
**Alignment:** competencies `WIN-009`, `WIN-013`, `WIN-022`, `WIN-023`; NICE `PD-WRL-001`, `IO-WRL-005`, `IO-WRL-006`; ATT&CK `T1558.003`, `T1087.002`, `T1078.002`.
**Defensive takeaway:** Service accounts are identities; give them managed credentials, least privilege, and tier boundaries.

### `identity-3-2-entra-hybrid-identity`

**Title:** Entra ID and Hybrid Identity — Sync Trust and Conditional Access · **Track/Level:** identity / 3 · **Difficulty:** intermediate · **Minutes:** 90 · **Points:** 350 · **Prerequisites:** `identity-3-1-active-directory-kerberos`
**Flag:** `OCR{hybrid_sync_account_has_cloud_admin}`
**Scenario:** A simulated hybrid identity lab shows an on-premises directory synced to a mock cloud directory via the sync service account. Find the overly broad cloud role assignment, test a conditional-access gap, and recommend least-privilege role and sync scoping.
**Objective:** Explain hybrid identity trust, evaluate privileged role assignments, and design Conditional Access with break-glass exceptions.
**Environment:** `cloud-sim:8080` (`/entra/users`, `/entra/roles`, `/entra/sync/config`, `/entra/signin`); synthetic tenant `trailline-lab`.
**Tasks:** (1) Map synced accounts and their cloud roles; (2) Find the account with a privileged cloud role and its source; (3) Attempt a sign-in without MFA under a legacy policy; (4) Write a role/CA policy recommendation with a break-glass exception.
**Hints:** (10m) Compare `/entra/roles` with `/entra/sync/config` scope; (30m) Legacy authentication bypasses modern CA if not blocked; (55m) Break-glass accounts need monitoring, not exclusion forever.
**Test steps:** `curl -fsS http://{target.cloud_sim}:8080/entra/roles` returns rows; Python finds synced user with `Global Administrator`/`Privileged Role Administrator` → `overprivileged_sync`; CA fixture returns `legacy_bypass`; POST finding → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `control_rationale`. Report questions: which identity or trust boundary failed, which evidence supports the conclusion, and what does the proposed control leave open?
**Workbook / quiz:** "Entra ID and Hybrid Identity": sync scope diagram; CA policy matrix; 3-question quiz.
**Instructor key:** Synced `svc-sync-ops` holds `Privileged Role Administrator`; `legacy_auth_allowed=true` lets a password-only sign-in succeed. Fix: least-privilege sync account, PIM-eligible roles, block legacy auth, monitor break-glass.
**Alignment:** competencies `CLD-001`, `CLD-002`, `CLD-003`, `CLD-004`; NICE `IO-WRL-005`, `IO-WRL-006`, `PD-WRL-001`; ATT&CK `T1078.004`, `T1098.003`, `T1556`.
**Defensive takeaway:** Sync is a trust boundary; a compromised sync account can become cloud admin. Scope it tightly, require MFA for privileged roles, and monitor role changes.

### `identity-4-1-keycloak-oidc`

**Title:** Keycloak and OIDC — Clients, Mappers, and Token Trust · **Track/Level:** identity / 4 · **Difficulty:** intermediate · **Minutes:** 90 · **Points:** 400 · **Prerequisites:** `identity-1-2-oauth-oidc-sso`
**Flag:** `OCR{redirect_uri_wildcard_mapper_overclaims_role}`
**Scenario:** A mock OIDC provider modelled on a Keycloak realm issues tokens to a ground application. The client configuration uses a wildcard redirect URI and a mapper copies an untrusted group claim into an admin role. Identify both, demonstrate the impact in the simulator, and write the hardened client profile.
**Objective:** Validate OIDC redirect URIs and claim mappings, identify over-claiming, and design least-privilege mappers.
**Environment:** `idp-sim:8080` (`/realms/trailline/.well-known/openid-configuration`, `/clients`, `/token?client_id=...&redirect_uri=...`, `/roles`); no live Keycloak required.
**Tasks:** (1) Read client settings and flag wildcard redirect URIs; (2) Request a token through the mock endpoint and decode `realm_access`/custom claims; (3) Show the mapper turns a user-controlled group into admin; (4) Fix redirect URI, mapper source, and audience checks.
**Hints:** (10m) The discovery document names issuers and endpoints; (30m) Check `/clients` for `*`; (55m) Compare the claim source (`user attribute`) with the intended directory group claim.
**Test steps:** `curl -fsS http://{target.idp_sim}:8080/clients` returns clients; Python detects `redirectUris` containing `*` → `wildcard_redirect`; token decode shows `role=admin` from user attribute → `mapper_overclaim`; POST evidence → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `control_rationale`. Report questions: which identity or trust boundary failed, which evidence supports the conclusion, and what does the proposed control leave open?
**Workbook / quiz:** "Keycloak and OIDC": authorization-code flow; client hardening checklist; 3-question quiz.
**Instructor key:** Client `ground-console` has `redirect_uri: https://*.lab.example/callback` and mapper `role` from `user.attribute.team` defaulting to `admin`. Fix: exact redirect URIs, mapper from IdP-managed group with allowlist, audience validation.
**Alignment:** competencies `APP-008`, `APP-009`, `APP-010`, `WEB-007`; NICE `IO-WRL-005`, `IO-WRL-006`, `DD-WRL-003`; ATT&CK `T1550`, `T1078`, `T1548`.
**Defensive takeaway:** The IdP is authoritative only if the client validates redirects, audience, and claim mapping. Never derive privileged roles from user-controlled attributes.

### `identity-4-2-authentik-mfa`

**Title:** Authentik and MFA — Policy Bindings and Recovery Paths · **Track/Level:** identity / 4 · **Difficulty:** intermediate · **Minutes:** 75 · **Points:** 350 · **Prerequisites:** `identity-4-1-keycloak-oidc`
**Flag:** `OCR{application_unbound_mfa_bypass_via_recovery}`
**Scenario:** A mock Authentik-style policy engine protects an internal application. The application lacks a policy binding, and a recovery flow can reset MFA without re-verification. Find both gaps and write the hardened flow.
**Objective:** Apply policy bindings per application, evaluate MFA enforcement, and design a recovery flow that does not bypass assurance.
**Environment:** `auth-sim:8080` (`/applications`, `/policies`, `/flows/recovery`, `/auth/login`); synthetic users.
**Tasks:** (1) List applications and bound policies; find the unbound app; (2) Attempt login with password only and show it succeeds; (3) Walk the recovery flow and find the missing identity proof; (4) Recommend per-app binding, WebAuthn/TOTP fallback, recovery codes with re-auth.
**Hints:** (10m) An unbound application inherits no policy; (25m) Recovery should require the same assurance as login; (45m) Recovery codes are single-use and must alert on use.
**Test steps:** `curl -fsS http://{target.auth_sim}:8080/applications` lists apps; Python finds `hr-portal` with empty bindings → `unbound_app`; login without TOTP returns success → `mfa_bypass`; POST evidence → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `control_rationale`. Report questions: which identity or trust boundary failed, which evidence supports the conclusion, and what does the proposed control leave open?
**Workbook / quiz:** "Authentik and MFA": policy binding model; recovery hierarchy table; 3-question quiz.
**Instructor key:** `hr-portal` has no policy binding; `/flows/recovery` asks only for username. Fix: bind `swocts-staff` policy group, require TOTP or passkey, recovery code flow with re-auth and email alert.
**Alignment:** competencies `WEB-007`, `WIN-012`, `CLD-003`, `IR-002`; NICE `IO-WRL-005`, `IO-WRL-006`, `PD-WRL-001`; ATT&CK `T1078`, `T1556`, `T1110`.
**Defensive takeaway:** MFA is only enforced where policy is bound. Recovery is an authentication path and must meet the same assurance bar.

### `identity-5-1-saml-oidc-federation`

**Title:** Federation — SAML and OIDC Trust Boundaries · **Track/Level:** identity / 5 · **Difficulty:** advanced · **Minutes:** 90 · **Points:** 450 · **Prerequisites:** `identity-4-1-keycloak-oidc`, `identity-4-2-authentik-mfa`
**Flag:** `OCR{saml_assertion_not_signed_nameid_confusion}`
**Scenario:** A federated mock service trusts a SAML IdP; the SP accepts an unsigned assertion and matches the wrong NameID attribute. Demonstrate the trust flaw in the simulator, explain the OIDC equivalent, and write a federation hardening checklist.
**Objective:** Validate SAML signature and attribute mapping, compare OIDC validation, and apply least-privilege federation.
**Environment:** `sp-sim:8080` (`/saml/config`, `/saml/acs`, `/metadata`), `idp-sim:8080` (`/sso`, `/cert`); synthetic identities.
**Tasks:** (1) Inspect SP metadata and config for signature requirement; (2) Submit a synthetic unsigned assertion and observe acceptance; (3) Identify the NameID conflict and its authorization impact; (4) Write a checklist for SAML/OIDC trust.
**Hints:** (10m) Check `WantAssertionsSigned`; (30m) NameID should be immutable, not email; (55m) Compare the OIDC `sub`/`iss`/`aud` contract.
**Test steps:** `curl -fsS http://{target.sp_sim}:8080/saml/config` returns config; Python finds `want_assertions_signed=false` → `unsigned_saml_accepted`; ACS accepts crafted synthetic assertion → `accepted`; POST control tuple → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `control_rationale`. Report questions: which identity or trust boundary failed, which evidence supports the conclusion, and what does the proposed control leave open?
**Workbook / quiz:** "Federation: SAML and OIDC": assertion flow diagram; validation matrix; 3-question quiz.
**Instructor key:** `want_assertions_signed=false`, NameID mapped from `mail` which collides across two synthetic users. Fix: require signatures, bind NameID to immutable `sub`, validate audience/conditions, single logout/replay cache.
**Alignment:** competencies `APP-008`, `APP-009`, `APP-010`, `WEB-007`; NICE `IO-WRL-005`, `IO-WRL-006`, `DD-WRL-001`; ATT&CK `T1550`, `T1078`, `T1606`.
**Defensive takeaway:** Federation is a contract over signed assertions. Verify signatures, audience, conditions, and immutable identity; never trust an unsigned assertion or mutable email as identity.

### `identity-5-2-access-review-jml`

**Title:** Access Review and Joiner/Mover/Leaver · **Track/Level:** identity / 5 · **Difficulty:** intermediate · **Minutes:** 75 · **Points:** 350 · **Prerequisites:** `identity-2-1-identity-lifecycle`
**Flag:** `OCR{mover_keeps_stale_finance_privilege}`
**Scenario:** An employee moved from finance to engineering last quarter. The mock HR feed and access grants show a missing mover revocation. Run an access review, identify the stale entitlement, and write a JML checklist that prevents recurrence.
**Objective:** Perform an access review against a role model, detect mover/leaver drift, and design evidence-backed JML controls.
**Environment:** `iam-sim:8080` (`/hr/events`, `/entitlements`, `/reviews`, `/approvals`); synthetic employees.
**Tasks:** (1) Join HR events to current entitlements; (2) List entitlements that no longer match role; (3) Produce a review decision for each flagged row (revoke/retain with reason); (4) Write a JML control checklist with review cadence.
**Hints:** (10m) Compare `effective_role` with `entitlements`; (25m) The mover event lacks a revoke ticket; (45m) Access reviews need owner and evidence, not just a checkbox.
**Test steps:** `curl -fsS http://{target.iam_sim}:8080/hr/events` loads events; Python finds mover without revoke → `stale_entitlement`; POST `{user, entitlement}` → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `control_rationale`. Report questions: which identity or trust boundary failed, which evidence supports the conclusion, and what does the proposed control leave open?
**Workbook / quiz:** "Access Review and JML": JML state machine; review evidence table; 3-question quiz.
**Instructor key:** `priya` moved finance→engineering; `finance.reports:read` remains. Fix: event-driven deprovisioning from HR feed, quarterly owner review, audit trail of revoke decisions.
**Alignment:** competencies `WIN-002`, `WIN-012`, `PROF-003`, `PROF-001`; NICE `IO-WRL-005`, `IO-WRL-006`, `PD-WRL-001`; ATT&CK `T1078`, `T1530`, `T1562`.
**Defensive takeaway:** Joiners get access, movers change it, leavers lose it — automatically and with evidence. A stale entitlement is a standing breach waiting for an account compromise.

### `identity-6-1-openiam-governance`

**Title:** OpenIAM Identity Governance — Roles, SoD, and Certification · **Track/Level:** identity / 6 · **Difficulty:** advanced · **Minutes:** 120 · **Points:** 500 · **Prerequisites:** `identity-5-2-access-review-jml`
**Flag:** `OCR{role_mining_finds_sod_finance_approve_vendor}`
**Scenario:** A governance simulation models OpenIAM concepts: role definitions, entitlement mining, separation-of-duties policies, and access certification. Find the toxic role combination, run a certification campaign for a synthetic manager, and write the governance decision.
**Objective:** Model roles and entitlements, enforce separation of duties, and run an evidence-backed certification campaign.
**Environment:** `iga-sim:8080` (`/roles`, `/entitlements`, `/sod/policies`, `/certifications`); synthetic employees only.
**Tasks:** (1) Map roles to entitlements; (2) Find the role combo violating `approve_vendor` + `create_vendor`; (3) Launch a certification campaign and record one approve/revoke decision; (4) Write the SoD policy and compensating control.
**Hints:** (15m) Build a role-entitlement matrix first; (45m) The SoD policy names forbidden pairs; (80m) A compensating control needs owner and monitoring evidence.
**Test steps:** `curl -fsS http://{target.iga_sim}:8080/sod/policies` returns policies; Python detects a user holding both sides → `sod_violation`; certification endpoint accepts decision → `certified`; POST flag → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `control_rationale`. Report questions: which identity or trust boundary failed, which evidence supports the conclusion, and what does the proposed control leave open?
**Workbook / quiz:** "OpenIAM Identity Governance": role mining table; SoD policy design; 3-question quiz.
**Instructor key:** Synthetic user `jdoe` holds `vendor-requester` + `vendor-approver`. Fix: split roles, add SoD rule, require dual approval, quarterly certification, compensating monitoring of vendor master changes.
**Alignment:** competencies `PROF-003`, `PROF-001`, `WIN-002`, `CLD-007`; NICE `IO-WRL-005`, `IO-WRL-006`, `DD-WRL-001`; ATT&CK `T1078`, `T1098`, `T1562`.
**Defensive takeaway:** Governance turns identities into accountable decisions. Mine roles from real entitlements, define forbidden combinations, certify on a cadence, and keep the evidence.

### `identity-7-1-iam-capstone`

**Title:** IAM Capstone — Federated Access Incident · **Track/Level:** identity / 7 · **Difficulty:** advanced · **Minutes:** 150 · **Points:** 600 · **Prerequisites:** `identity-3-1-active-directory-kerberos`, `identity-3-2-entra-hybrid-identity`, `identity-4-1-keycloak-oidc`, `identity-4-2-authentik-mfa`, `identity-5-1-saml-oidc-federation`, `identity-5-2-access-review-jml`, `identity-6-1-openiam-governance`
**Flag:** `OCR{federated_incident_chain_with_containment_and_review}`
**Scenario:** A synthetic federated identity incident spans directory, IdP, SaaS application, and access review: a service account is compromised, a token is replayed through a wildcard redirect, and a stale entitlement enables data access. Reconstruct the chain, contain it, and produce an access-review remediation plan.
**Objective:** Correlate identity telemetry across the IAM stack, contain an active identity incident, and design governance remediation.
**Environment:** `iam-sim:8080` exposes logs from the previous labs (`/auth/log`, `/directory/log`, `/audit/grants`), read-only.
**Tasks:** (1) Build a UTC timeline from sign-in, token, directory, and entitlement events; (2) Identify the initial access and the three controls that failed; (3) Write containment actions in order (revoke sessions, disable account, rotate secret, restrict client); (4) Produce a remediation plan with owners and a verification step.
**Hints:** (20m) Start at the sign-in anomaly and follow token `jti`; (60m) A revoke is not complete until sessions and refresh tokens are invalid; (100m) The final report must cite at least four event IDs.
**Test steps:** `curl -fsS http://{target.iam_sim}:8080/auth/log` returns logs; Python validates report includes revocation, rotation, review markers → `report_complete`; POST report digest `{target}` → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `query_result`, `triage_note`, `control_rationale`. Report questions: which identity or trust boundary failed, which evidence supports the conclusion, and what does the proposed control leave open?
**Workbook / quiz:** "IAM Capstone": incident report template; containment order; 5-question concept check.
**Instructor key:** Compromised `svc-sync-ops` → wildcard redirect token replay → stale `finance.reports:read` used for access. Containment: revoke refresh tokens, disable account, rotate secrets, remove wildcard redirect, then review entitlements and SoD.
**Alignment:** competencies `WIN-012`, `APP-008`, `APP-011`, `IR-001`, `IR-004`, `PROF-010`; NICE `IO-WRL-005`, `IO-WRL-006`, `PD-WRL-003`; ATT&CK `T1078.004`, `T1550`, `T1110`, `T1078`.
**Defensive takeaway:** Identity incidents cross boundaries; containment must invalidate every token and secret, and remediation must fix the governance gap that let the stale entitlement exist.

## Vulnerability Management (`vm`)

### `vm-1-1-asset-inventory-and-exposure`

**Title:** Asset Inventory and Exposure · **Track/Level:** vm / 1 · **Difficulty:** beginner · **Minutes:** 60 · **Points:** 200 · **Prerequisites:** none
**Flag:** `OCR{shadow_asset_exposes_admin_interface}`
**Scenario:** A small organisation has a partial CMDB and a live /24 synthetic scan snapshot. Find the shadow asset missing from the inventory, record it with owner and criticality, and prioritise the exposed admin interface.
**Objective:** Build an authoritative asset inventory from discovery evidence and identify unmanaged exposure.
**Environment:** `vm-sim:8080` (`/inventory/cmdb`, `/scan/hosts`, `/scan/services`); documentation range 10.20.0.0/24 only.
**Tasks:** (1) Diff scan hosts against CMDB; (2) Enrich the missing host with services and a synthetic owner from the ticket system; (3) Rank exposures by criticality and reachability; (4) Write an inventory update and an exposure ticket.
**Hints:** (5m) Start with host names, not ports; (20m) One scan host has no CMDB row; (40m) An admin port reachable from the user VLAN is higher risk than an unknown device offline.
**Test steps:** `curl -fsS http://{target.vm_sim}:8080/scan/hosts` returns hosts; Python finds hosts absent from CMDB → `shadow_asset`; POST host + owner → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `inventory_or_scan`, `risk_decision`, `remediation_ticket`. Report questions: what asset and finding support the decision, how was it prioritised, and how was remediation verified?
**Workbook / quiz:** "Asset Inventory and Exposure": inventory fields; exposure scoring table; 3-question quiz.
**Instructor key:** Shadow host `10.20.0.44` (`print-srv-02`) exposes port 8080 admin UI; CMDB has no owner. Fix: register owner, restrict admin port to management VLAN, ticket.
**Alignment:** competencies `NET-034`, `PROF-003`, `PROF-001`, `NET-032`; NICE `PD-WRL-007`, `PD-WRL-004`, `IO-WRL-006`; ATT&CK `T1595`, `T1046`, `T1190`.
**Defensive takeaway:** You cannot manage what you cannot see. Reconcile discovery with CMDB regularly and give every asset an owner.

### `vm-2-1-openvas-authenticated-scanning`

**Title:** Authenticated Scanning with OpenVAS · **Track/Level:** vm / 2 · **Difficulty:** beginner · **Minutes:** 75 · **Points:** 250 · **Prerequisites:** `vm-1-1-asset-inventory-and-exposure`
**Flag:** `OCR{authenticated_scan_finds_missing_patch}`
**Scenario:** A synthetic scan console models an OpenVAS/Greenbone authenticated vs unauthenticated scan against a mock host. Compare findings, identify what credentials reveal, and write a scan scope + authorisation note.
**Objective:** Explain authenticated scanning value, interpret results, and document scope and credentials handling safely.
**Environment:** `vm-sim:8080` (`/scan/openvas/unauth`, `/scan/openvas/auth`, `/targets`); simulated only.
**Tasks:** (1) Compare unauth vs auth result counts and severity; (2) Name the OS patch-level finding visible only authenticated; (3) Explain credential risk and least-privilege scan account; (4) Write scope + authorisation statement.
**Hints:** (5m) Compare finding IDs, not just counts; (25m) Authenticated scans see package versions; (45m) A scan account needs only the minimum read permissions.
**Test steps:** `curl -fsS http://{target.vm_sim}:8080/scan/openvas/unauth` returns report; Python finds auth-only finding → `auth_only_finding`; POST CVE/finding + scan account note → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `inventory_or_scan`, `risk_decision`, `remediation_ticket`. Report questions: what asset and finding support the decision, how was it prioritised, and how was remediation verified?
**Workbook / quiz:** "Authenticated Scanning": scan lifecycle; credential handling; 3-question quiz.
**Instructor key:** Auth-only finding `openssl 3.0.x` outdated; risk is stored scan credentials; scope must list targets and window.
**Alignment:** competencies `PROF-003`, `NET-034`, `LIN-019`, `PROF-001`; NICE `PD-WRL-007`, `PD-WRL-004`, `IO-WRL-006`; ATT&CK `T1595`, `T1190`.
**Defensive takeaway:** Authenticated scanning finds what banners hide. Use least-privilege scan accounts, written scope, and treat scan data as sensitive.

### `vm-3-1-nessus-concepts-web-scanning`

**Title:** Nessus Concepts and Web Scanning with Nikto and ZAP · **Track/Level:** vm / 3 · **Difficulty:** intermediate · **Minutes:** 90 · **Points:** 350 · **Prerequisites:** `vm-2-1-openvas-authenticated-scanning`
**Flag:** `OCR{nikto_finding_confirmed_by_zap_baseline}`
**Scenario:** A mock web application serves synthetic headers and an exposed directory listing. Compare a Nikto-style result, a ZAP baseline, and a manual request; decide which is a true finding and write a remediation ticket.
**Objective:** Compare scanner evidence, confirm findings manually, and write a defensible remediation ticket with retest criteria.
**Environment:** `vm-sim:8080` (`/web/nikto`, `/web/zap`, `/web/target`); `webapp:8080` mock site; synthetic only.
**Tasks:** (1) Run the provided mock scanner endpoints and list findings; (2) Confirm the directory listing with a manual HTTP request; (3) Separate informational findings from risk findings; (4) Write ticket with severity, owner, fix, retest.
**Hints:** (5m) Scanner output includes false positives; (30m) Confirm by direct `curl`; (55m) A ticket without a retest step is incomplete.
**Test steps:** `curl -fsS http://{target.vm_sim}:8080/web/nikto` returns findings; Python finds directory listing; `curl -fsS http://{target.webapp}:8080/exports/` returns index HTML → `listing_confirmed`; POST ticket → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `inventory_or_scan`, `risk_decision`, `remediation_ticket`. Report questions: what asset and finding support the decision, how was it prioritised, and how was remediation verified?
**Workbook / quiz:** "Nessus and Web Scanning": scanner comparison; ticket template; 3-question quiz.
**Instructor key:** Nikto reports `/exports/` directory listing; ZAP baseline corroborates; manual GET shows filenames. Fix: disable autoindex, move files out of web root, retest with 404 check.
**Alignment:** competencies `WEB-017`, `PROF-003`, `PROF-001`, `NET-022`; NICE `PD-WRL-007`, `DD-WRL-005`, `IO-WRL-006`; ATT&CK `T1595.002`, `T1190`, `T1083`.
**Defensive takeaway:** Scanners are leads, not verdicts. Confirm manually, separate severity from noise, and close the loop with a retest.

### `vm-4-1-risk-scoring-and-prioritisation`

**Title:** Risk Scoring and Prioritisation · **Track/Level:** vm / 4 · **Difficulty:** intermediate · **Minutes:** 60 · **Points:** 300 · **Prerequisites:** `vm-3-1-nessus-concepts-web-scanning`
**Flag:** `OCR{cvss_77_kev_public_facing_prioritised_over_internal_medium}`
**Scenario:** A finding queue has four synthetic findings with CVSS, EPSS-style likelihood, CISA KEV flag, exposure, and asset criticality. Build a prioritised decision with owner and business context — not a bare score sort.
**Objective:** Combine CVSS with exploit likelihood, KEV, exposure, and business context to prioritise remediation with a stated rationale.
**Environment:** `vm-sim:8080` (`/findings`, `/assets`).
**Tasks:** (1) Read findings and assets; (2) Sort by CVSS then show why raw sort is wrong; (3) Rank by risk with business context and KEV; (4) Write a one-line justification per top two and an exception for the rest.
**Hints:** (5m) Read all fields first; (25m) A KEV on an internet-facing host outranks a higher CVSS inside; (45m) Your output needs an owner and a date.
**Test steps:** `curl -fsS http://{target.vm_sim}:8080/findings` returns four findings; Python validates ranking names KEV public-facing first → `priority_ok`; POST ranking + rationale → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `inventory_or_scan`, `risk_decision`, `remediation_ticket`. Report questions: what asset and finding support the decision, how was it prioritised, and how was remediation verified?
**Workbook / quiz:** "Risk Scoring and Prioritisation": CVSS/EPSS/KEV comparison table; decision memo; 3-question quiz.
**Instructor key:** Finding `CVE-2026-0001` (CVSS 7.7, KEV yes, public admin UI) outranks internal medium; justify by exploit availability and exposure.
**Alignment:** competencies `PROF-003`, `PROF-004`, `PROF-001`, `PROF-009`; NICE `PD-WRL-007`, `PD-WRL-001`, `DD-WRL-001`; ATT&CK `T1190`, `T1068`.
**Defensive takeaway:** Prioritisation is a risk decision with context. Scores inform it; exposure, exploitability, and business impact decide it.

### `vm-5-1-patch-validation`

**Title:** Patch Validation · **Track/Level:** vm / 5 · **Difficulty:** intermediate · **Minutes:** 75 · **Points:** 350 · **Prerequisites:** `vm-4-1-risk-scoring-and-prioritisation`
**Flag:** `OCR{patch_closed_service_and_regression_passed}`
**Scenario:** A simulated host exposes a vulnerable mock service version. Apply the provided synthetic patch configuration, verify the version and service state, and run the regression check to prove the fix did not break the service.
**Objective:** Verify remediation with before/after evidence and a regression test, and document rollback.
**Environment:** `vm-sim:8080` (`/patch/host`, `/patch/apply`, `/patch/verify`, `/patch/regression`).
**Tasks:** (1) Record pre-patch finding; (2) Apply simulated patch via documented endpoint; (3) Run verification and regression; (4) Write evidence and rollback plan.
**Hints:** (5m) Capture the before state; (25m) A closed port can mean patched or broken — check the service; (50m) Regression must test the business function.
**Test steps:** `curl -fsS http://{target.vm_sim}:8080/patch/host` returns version; POST apply → `patched`; `/patch/verify` returns `closed`; `/patch/regression` returns `pass`; POST evidence → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `inventory_or_scan`, `risk_decision`, `remediation_ticket`. Report questions: what asset and finding support the decision, how was it prioritised, and how was remediation verified?
**Workbook / quiz:** "Patch Validation": change record; verification checklist; 3-question quiz.
**Instructor key:** Old version `2.1.0` → `2.1.1`; verify service health + regression pass; rollback snapshot available.
**Alignment:** competencies `LIN-019`, `PROF-003`, `PROF-001`, `IR-006`; NICE `PD-WRL-004`, `PD-WRL-007`, `IO-WRL-006`; ATT&CK `T1190`, `T1068`.
**Defensive takeaway:** A patch is not validated until the vulnerability is closed and the business function still works. Record both.

### `vm-6-1-exceptions-and-remediation-workflow`

**Title:** Exceptions and Remediation Workflow · **Track/Level:** vm / 6 · **Difficulty:** intermediate · **Minutes:** 60 · **Points:** 300 · **Prerequisites:** `vm-5-1-patch-validation`
**Flag:** `OCR{exception_has_owner_expiry_and_compensating_control}`
**Scenario:** A legacy lab instrument cannot be patched this quarter. File a time-boxed exception with owner, business justification, compensating control, and expiry; reject a second request that lacks one of those fields.
**Objective:** Apply an exception policy, distinguish acceptable risk from deferred work, and track expiry.
**Environment:** `vm-sim:8080` (`/exceptions`, `/exceptions/{id}/decide`, `/legacy/instruments`).
**Tasks:** (1) Read both exception requests; (2) Approve the valid one and reject the deficient one with reason; (3) Define expiry, review date, and compensating control; (4) State what happens at expiry.
**Hints:** (5m) Every required field is in the policy; (20m) "No budget" is not a compensating control; (40m) An exception without expiry is a permanent vulnerability.
**Test steps:** `curl -fsS http://{target.vm_sim}:8080/exceptions` returns two requests; Python validates decision includes owner/expiry/control → `exception_ok`; POST decision → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `inventory_or_scan`, `risk_decision`, `remediation_ticket`. Report questions: what asset and finding support the decision, how was it prioritised, and how was remediation verified?
**Workbook / quiz:** "Exceptions and Remediation": exception form; acceptance criteria; 3-question quiz.
**Instructor key:** Request A approved with expiry 90 days, owner, network ACL compensating control; request B rejected (no expiry/control). At expiry it returns to remediation backlog automatically.
**Alignment:** competencies `PROF-003`, `PROF-008`, `PROF-001`, `PROF-009`; NICE `PD-WRL-001`, `PD-WRL-007`, `DD-WRL-001`; ATT&CK `T1200`, `T1190`.
**Defensive takeaway:** An exception is a documented, time-boxed risk decision — never a silent backlog deletion.

### `vm-7-1-host-hardening-with-lynis`

**Title:** Host Hardening with Lynis · **Track/Level:** vm / 7 · **Difficulty:** intermediate · **Minutes:** 75 · **Points:** 350 · **Prerequisites:** `vm-5-1-patch-validation`
**Flag:** `OCR{lynis_hardening_index_improved_after_ssh_fix}`
**Scenario:** A Linux hardening audit snapshot (synthetic Lynis-style output) shows a low hardening index driven by SSH root login, empty password auth, and world-writable web directories. Apply the config changes in the lab target, rerun the audit, and show the index improvement.
**Objective:** Interpret hardening audit findings, apply safe fixes, and prove improvement with a second audit.
**Environment:** `vm-sim:8080` (`/lynis/before`, `/lynis/apply`, `/lynis/after`); `host-sim` config model only, no real host SSH.
**Tasks:** (1) Identify the top three findings driving the index; (2) Apply the allowed hardening changes; (3) Rerun audit and compare; (4) Explain one change that could break operations.
**Hints:** (5m) Sort findings by warning severity; (25m) SSH root login and password auth are top fixes; (50m) A hardening change without a rollback plan is risky.
**Test steps:** `curl -fsS http://{target.vm_sim}:8080/lynis/before` returns index; POST apply returns `applied`; `/lynis/after` index > before → `improved`; POST evidence → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `inventory_or_scan`, `risk_decision`, `remediation_ticket`. Report questions: what asset and finding support the decision, how was it prioritised, and how was remediation verified?
**Workbook / quiz:** "Host Hardening with Lynis": audit finding-to-fix table; change safety; 3-question quiz.
**Instructor key:** Before index 62; fixes: `PermitRootLogin no`, `PasswordAuthentication no` with key access tested, chmod 755 web root. After index ≥ 80; rollback = snapshot/console access.
**Alignment:** competencies `LIN-019`, `LIN-021`, `PROF-003`, `PROF-001`; NICE `PD-WRL-004`, `DD-WRL-001`, `IO-WRL-006`; ATT&CK `T1078`, `T1110`, `T1021.004`.
**Defensive takeaway:** Hardening scores are guides, not goals. Fix the risks that matter, keep a console path, and measure before and after.

### `vm-8-1-vulnerability-management-capstone`

**Title:** Vulnerability Management Capstone · **Track/Level:** vm / 8 · **Difficulty:** advanced · **Minutes:** 120 · **Points:** 550 · **Prerequisites:** `vm-1-1-asset-inventory-and-exposure`, `vm-2-1-openvas-authenticated-scanning`, `vm-3-1-nessus-concepts-web-scanning`, `vm-4-1-risk-scoring-and-prioritisation`, `vm-5-1-patch-validation`, `vm-6-1-exceptions-and-remediation-workflow`, `vm-7-1-host-hardening-with-lynis`
**Flag:** `OCR{end_to_end_vm_cycle_with_risk_exception_and_validation}`
**Scenario:** One synthetic environment, one scan cycle: reconcile assets, triage findings, prioritise with business context, apply a patch and an exception, and deliver a vulnerability management report for a small-business owner.
**Objective:** Run the full vulnerability management loop with evidence, owners, exceptions, validation, and executive summary.
**Environment:** `vm-sim:8080` serves combined endpoints from the track labs.
**Tasks:** (1) Reconcile inventory and scope; (2) Prioritise findings; (3) Patch one, exception one, harden one; (4) Produce an executive summary plus technical evidence appendix; (5) State residual risk.
**Hints:** (15m) Do not start with the scanner; start with inventory; (45m) Every remediation has a verification step; (80m) The executive summary must be readable without the appendix.
**Test steps:** Python fetches all evidence endpoints → `sources_ok`; validates report contains inventory, priority, patch, exception, retest, residual risk → `report_complete`; POST digest → accepted.
**Evidence / assessment:** `analyst_finding_required: true`; evidence `inventory_or_scan`, `risk_decision`, `remediation_ticket`. Report questions: what asset and finding support the decision, how was it prioritised, and how was remediation verified?
**Workbook / quiz:** "Vulnerability Management Capstone": report template; decision log; 5-question concept check.
**Instructor key:** Owner-ready report with one patched CVE and regression pass, one time-boxed exception, one hardened host, and residual risk statement; grading rubric weights evidence 40%, prioritisation 25%, remediation 20%, communication 15%.
**Alignment:** competencies `PROF-003`, `PROF-009`, `PROF-010`, `NET-034`, `LIN-019`; NICE `PD-WRL-007`, `PD-WRL-001`, `DD-WRL-001`, `IO-WRL-006`; ATT&CK `T1190`, `T1068`, `T1078`.
**Defensive takeaway:** Vulnerability management is a loop: know assets, measure exposure, decide with context, fix and verify, and communicate residual risk.
