# OWASP ASVS 4.0 lab map

Status: **derived curriculum and assurance map** (January 2027). It maps
[OWASP Application Security Verification Standard (ASVS) 4.0](https://github.com/OWASP/ASVS/tree/master/4.0)
chapters to OpenCyberRange labs and platform evidence. It is not a
certification, an audit opinion, or a claim that every requirement in a chapter
is tested.

**Licence and attribution.** OWASP ASVS 4.0.3 is by the OWASP Application
Security Verification Standard Project and is licensed under CC BY-SA 4.0. This
derived map is shared under the same licence; see
[`THIRD_PARTY_LICENSES/OWASP-ASVS-4.0-CC-BY-SA-4.0-NOTICE.txt`](../THIRD_PARTY_LICENSES/OWASP-ASVS-4.0-CC-BY-SA-4.0-NOTICE.txt)
and [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md).

The machine-readable source is
`platform/backend/app/data/asvs-4.0-lab-map.yaml`. The backend test
`platform/backend/tests/test_asvs_lab_map.py` checks that every chapter is
present, every requirement ID is well formed, and every referenced lab slug and
platform evidence path exists.

## How to use this map

- **Instructors:** choose a chapter, pick a listed lab or platform check, and
  state in the assignment which requirements the evidence is meant to address.
- **Lab authors:** add new labs to the chapter list when they exercise a
  chapter; keep the verification scope narrower than the chapter title.
- **Reviewers:** treat a mapped lab as one piece of evidence, not as proof that
  the whole chapter is satisfied. Check the lab's competency contract,
  assessment criteria, and live-harness status.

## Chapter map

| Chapter | Key requirements | Labs | Platform evidence |
|---|---|---|---|
| **V1 Architecture, Design and Threat Modeling** | 1.1.2, 1.1.4, 1.4.1, 1.5.3, 1.14.3 | `web-11-6-devsecops-pipeline`, `software-security-3-4-negative-tests-and-evidence`, `platform-3-1-cicd-pipeline-security` | `docs/ARCHITECTURE.md`, `docs/LAB-METADATA-SCHEMA.md`, `platform/backend/tests/test_route_protection.py` |
| **V2 Authentication** | 2.1.1, 2.2.4, 2.4.1, 2.5.4, 2.6.1 | `identity-1-1-secure-authentication`, `identity-4-2-authentik-mfa`, `identity-5-1-saml-oidc-federation`, `web-11-4-jwt-security` | `platform/backend/tests/test_auth.py`, `platform/backend/tests/test_mfa.py`, `platform/backend/tests/test_jwt_validation.py` |
| **V3 Session Management** | 3.1.1, 3.2.1, 3.3.1, 3.4.1, 3.4.2, 3.5.3 | `identity-1-1-secure-authentication`, `web-11-4-jwt-security`, `web-12-2-token-claims-session-trust` | `platform/backend/tests/test_token_revocation.py`, `docs/TOKEN-STORAGE-RATIONALE.md`, `platform/frontend/nginx-ssl.conf` |
| **V4 Access Control** | 4.1.1, 4.1.3, 4.2.1, 4.2.2, 4.3.1, 4.3.2 | `web-11-2-api-bola-bfla`, `web-12-1-basket-object-authorization`, `web-12-5-function-level-authorization-admin-route`, `identity-6-1-openiam-governance` | `platform/backend/tests/test_idor_matrix.py`, `platform/backend/tests/test_route_authorization.py`, `platform/backend/tests/test_horizontal_privilege.py` |
| **V5 Validation, Sanitization and Encoding** | 5.1.2, 5.1.3, 5.2.4, 5.2.6, 5.3.4, 5.3.8 | `web-2-1-basic-sql-injection-get`, `web-2-3-command-injection`, `web-3-2-sql-injection-to-shell`, `web-3-5-webshell-upload-filter-bypass`, `web-11-3-graphql-security`, `web-12-7-ssrf-outbound-fetch-design`, `web-13-2-bunkerweb-crs-tuning-exceptions` | `platform/backend/tests/test_input_safety.py`, `scripts/lint_sql_safety.py`, `platform/backend/tests/test_scripts_hardening.py` |
| **V6 Stored Cryptography** | 6.2.2, 6.2.5, 6.3.1, 6.4.1 | `beginning-cybersecurity-4-2-crypto-rug-pull`, `linux-3-2-password-hash-cracking`, `web-11-4-jwt-security` | `docs/CBOM.md`, `platform/backend/tests/test_password_policy.py`, `docs/TOKEN-STORAGE-RATIONALE.md` |
| **V7 Error Handling and Logging** | 7.1.1, 7.1.3, 7.1.4, 7.2.1, 7.3.3, 7.4.1 | `detection-1-2-sysmon-process-tree`, `soc-5-1-alert-triage-case-management`, `web-13-1-bunkerweb-edge-baseline-tuning`, `web-13-3-bunkerweb-edge-incident-triage` | `platform/backend/tests/test_security_events.py`, `docs/SECURITY-EVENTS.md`, `scripts/audit-privacy-exclusions.py` |
| **V8 Data Protection** | 8.1.1, 8.2.1, 8.2.2, 8.3.1, 8.3.4, 8.3.5 | `web-1-4-header-analysis`, `web-12-3-mass-assignment-property-exposure`, `web-12-6-sensitive-flow-abuse-review` | `docs/DATA-CLASSIFICATION.md`, `docs/PRIVACY-AUDIT.md`, `platform/backend/tests/test_input_safety.py` |
| **V9 Communication** | 9.1.1, 9.1.2, 9.1.3, 9.2.1, 9.2.5 | `web-1-4-header-analysis`, `network-0-6-dnssec-chain-of-trust` | `platform/frontend/nginx-ssl.conf`, `platform/backend/tests/test_config_secrets.py`, `scripts/check-tls-expiry.sh` |
| **V10 Malicious Code** | 10.1.1, 10.2.1, 10.3.2, 10.3.3 | `web-11-7-container-security`, `web-11-9-supply-chain-integrity`, `software-security-3-4-negative-tests-and-evidence` | `scripts/supply_chain.py`, `scripts/check-licences.py`, `platform/backend/tests/test_software_integrity.py` |
| **V11 Business Logic** | 11.1.1, 11.1.3, 11.1.4, 11.1.5, 11.1.7 | `web-12-4-pagination-and-rate-limit-behaviour`, `web-12-6-sensitive-flow-abuse-review`, `web-12-10-unsafe-upstream-consumption` | `platform/backend/tests/test_ratelimit.py`, `platform/backend/tests/test_concurrency.py`, `docs/LOAD-TEST-BASELINE.md` |
| **V12 Files and Resources** | 12.1.1, 12.2.1, 12.3.1, 12.4.1, 12.5.2, 12.6.1 | `web-1-7-directory-traversal`, `web-1-8-traversal-scavenger-hunt`, `web-3-5-webshell-upload-filter-bypass`, `web-12-8-api-misconfiguration-review` | `platform/backend/tests/test_upload_safety.py`, `platform/backend/tests/test_image_validation.py`, `platform/frontend/nginx-ssl.conf` |
| **V13 API and Web Service** | 13.1.1, 13.1.3, 13.1.4, 13.1.5, 13.2.1, 13.2.2, 13.4.1 | `web-11-1-api-inventory`, `web-11-2-api-bola-bfla`, `web-11-4-jwt-security`, `web-11-5-oauth-abuse`, `web-12-1-basket-object-authorization`, `web-12-2-token-claims-session-trust`, `web-12-3-mass-assignment-property-exposure`, `web-12-4-pagination-and-rate-limit-behaviour`, `web-12-5-function-level-authorization-admin-route`, `web-12-7-ssrf-outbound-fetch-design`, `web-12-9-api-inventory-and-deprecation`, `web-12-10-unsafe-upstream-consumption` | `docs/API-SECURITY-LABS.md`, `docs/_project_overview/openapi.json`, `platform/backend/tests/test_route_authorization.py` |
| **V14 Configuration** | 14.1.3, 14.2.1, 14.2.5, 14.3.2, 14.3.3, 14.4.3, 14.4.4, 14.4.5, 14.5.1, 14.5.3 | `web-1-4-header-analysis`, `web-11-7-container-security`, `web-11-8-kubernetes-security`, `web-11-10-modern-appsec-capstone`, `web-11-11-zap-baseline-triage`, `web-11-12-kubelet-anonymous-api`, `web-13-1-bunkerweb-edge-baseline-tuning`, `web-13-2-bunkerweb-crs-tuning-exceptions`, `web-13-3-bunkerweb-edge-incident-triage` | `scripts/check-nginx-security-headers.py`, `platform/backend/tests/test_compose_security.py`, `deploy/bunkerweb/docker-compose.yml` |

## Coverage limits

- The map is chapter-level. ASVS has many requirements per chapter; the
  listed key requirements are starting points, not an exhaustive checklist.
- Lab evidence shows a learner practised a technique against a synthetic
  target. Platform evidence shows the deployed product has a control and
  regression coverage. Do not conflate the two.
- Some referenced platform test paths are maintained in the test suite; if a
  test is renamed, update the YAML map and this table together. The backend
  test enforces that every path exists.
- V2/V6/V9 platform claims are review-aids unless the platform evidence column
  names a concrete test or runbook.

## Review checklist for new web labs

- [ ] Add the lab slug to the YAML map and table under the closest chapter.
- [ ] State which ASVS requirement IDs the lab actually exercises.
- [ ] Check the chapter does not over-claim (e.g. a header lab is not full V14).
- [ ] Keep the ASVS attribution and CC BY-SA 4.0 licence notice with derived
      content.
- [ ] Run `pytest -q platform/backend/tests/test_asvs_lab_map.py` from
      `platform/backend` (or `python -m pytest` from the repo root with the
      backend environment) before committing.
