# Compliance, post-quantum, and vector search recommendations — 22 December 2026

Status: **recommendations recorded, not implemented.** Regulatory summaries are
**not legal advice** and timelines move; verify current law with counsel before
relying on dates. Check every recommendation against the current tree before
acting.

## 1. Regulatory and compliance readiness

### What is moving

- **EU AI Act (education is a named high-risk area).** The Digital Omnibus on
  AI proposed delaying high-risk rules; reported deadlines include 2 December
  2027 for stand-alone high-risk systems and 2 August 2028 for high-risk systems
  embedded in products. Confirm formal adoption before relying on the later
  date. Education AI that evaluates learning outcomes or steers a learner's path
  raises high-risk questions.
- **EU Cyber Resilience Act (CRA).** Vulnerability and incident reporting is
  reported to apply from 11 September 2026 (actively exploited vulnerabilities
  and severe incidents to ENISA within 24 hours); essential requirements and
  remaining obligations from 11 December 2027; machine-readable SBOMs and at
  least five years of support are also cited for 2027. Free/open-source software
  that is not monetised generally falls outside the CRA; hosting, support, or a
  commercial edition may make the project a manufacturer. Classify the model
  with counsel.
- **GDPR adjustments, not replacement.** Proposals on the definition of personal
  data and AI training are still negotiated; do not plan around looser rules.
- **Canada: Bill C-36.** Introduced 15 June 2026 to replace Part 1 of PIPEDA;
  reported features include a regulator with binding orders, a private right of
  action, and attention to automated decision-making and children's data. It is
  a bill, not law; Quebec's Law 25 remains in force.
- **Ontario public sector.** Enhancing Digital Security and Trust Act regulations
  take effect 1 July 2026 for select public-sector organizations, including
  transparency for school boards' handling of children's data. Procurement
  clauses already ask suppliers for reasonable assistance.

### What the software should be prepared for

1. **Data and AI inventory.** Register every personal-data store and every AI or
   automated feature (for example exercise generation, competency/readiness
   scoring, navigation/career recommendations, evidence review, progress
   analytics): purpose, data used, who decides, and human override. Classify
   education-AI features with counsel. Keep the existing good practices:
   "estimated"/"unmeasured" labels, "not a job title" caveats, evidence appeals,
   and AI governance documentation.
2. **Human oversight and appeals.** No grade, certificate, eligibility, or
   recommendation should be final without human review, plain-language
   explanation, and appeal. Record inputs and rules/model versions; allow AI
   features to be disabled per institution.
3. **Vulnerability handling on a 24-hour clock (if CRA applies).** Documented
   intake (`SECURITY.md`, `security.txt`), on-call owner, exploitation
   assessment, pre-drafted notification template, and a register of who was
   told. The existing Trivy, CodeQL, Scorecard, Dependabot, and signed lock are
   a strong start.
4. **SBOM and supply-chain evidence on every release.** Machine-readable SBOM
   (CycloneDX or SPDX) for backend, front end, and each image; sign and publish
   with each release; VEX statements for non-exploitable findings; published
   support period and security-update delivery; secure-by-default startup checks.
5. **Privacy features as product features.** User-facing erasure request portal
   with status, standard-format export, correction/objection flows; per-institution
   and per-data-type retention enforced automatically; versioned consent and
   re-ask on wording changes; breach runbook (detect, assess, notify within legal
   deadlines, record incidents); sub-processor list and configurable hosting
   region.
6. **Children and student data.** Age-appropriate defaults (minimal data, no
   public leaderboards by real name, no marketing profiling), parent/guardian
   consent where required, and clear data explanations.
7. **Procurement readiness.** Security questionnaire answer set (HECVAT-style),
   DPA template, sub-processor list, accessibility conformance report,
   penetration-test summary, SBOMs, and incident/erasure procedures ready.
8. **Accessibility.** Keep contrast, keyboard, screen-reader, and axe-in-CI work
   moving; maintain an accessibility statement and reporting path. The EU
   Accessibility Act and public-sector rules apply to many education products.
9. **Audit trail and transparency.** Tamper-evident audit logs scoped per
   institution, free of unnecessary personal data, exportable for access
   requests, plus a plain-language privacy page and "how AI is used here" page.
10. **Make compliance configurable, not hard-coded.** Consent text, retention,
    age thresholds, AI features, hosting region, and language should be
    per-tenant settings so a new law is a configuration and document change.

### Practical next step

Build a one-page **compliance readiness register**: rows per law/standard,
columns for "applies to us (yes, no, unsure)", owner, date that matters, what
the product already does, and what is missing; leave the applicability column
for counsel to complete. Watch formal adoption of the AI Omnibus, CRA guidance
on hosted/open-source commercial support, GDPR Omnibus negotiations, Bill C-36's
committee stage, and provincial education-data rules.

## 2. Post-quantum cryptography migration

Target: complete high-priority systems by 2031 and remaining systems by 2035
(Canada), aligning with NIST IR 8547 (October 2026): classical public-key
algorithms deprecated after 2030 and disallowed after 2035; ML-KEM-768 default
for key establishment, ML-DSA/SLH-DSA for signatures. The priority is an
inventory, swappable algorithms, and hybrid key exchange already available.

### Current posture (verified from the repository at review time)

| Area | Today | Quantum exposure | Priority |
|---|---|---|---|
| Browser to nginx TLS | TLS 1.2/1.3, `nginx:alpine` pinned digest, self-signed or CA cert | Harvest-now-decrypt-later key exchange | High, easy |
| Lab VPN (WireGuard) | Curve25519; no preshared-key use found in `wireguard_manager.py` | Same harvest-now risk for student traffic | High |
| Open Badges credentials | Ed25519 JWT-VC with status endpoint | Long-lived signatures | High (long-lived) |
| Certificates and supply-chain lock | Hosted verification; PGP-signed lock | Long-lived signatures | Medium-high |
| Stored secrets (`crypto.py`) | Fernet (AES-128-CBC + HMAC), `v1:` envelope, key rotation | Symmetric is quantum-tolerant; 128-bit margin is lower | Medium |
| Session tokens | HS256 JWT, Argon2 passwords | Symmetric/hashing with long keys | Low |
| Passkeys (WebAuthn) | ES256/RS256/EdDSA credentials | Waiting on FIDO/W3C PQ algorithms | Watch |
| SSO: OIDC, SAML, LTI | RS256 and similar verified against partner keys | Partner controls | Watch; enforce allowlists |

Confidentiality (TLS, VPN, backups) is exposed to "harvest now, decrypt later"
and moves first. Short-lived authentication is less urgent; long-lived
signatures (badges, certificates, release signatures) need a plan because they
must stay trustworthy for years.

### Phase 0 — now (low effort, high value)

1. **Turn on hybrid TLS at the edge.** Standard hybrid X25519MLKEM768 key
   exchange (RFC 10024) is supported by nginx with OpenSSL 3.5+. Confirm the
   nginx image links OpenSSL 3.5+ (`nginx -V`), keep TLS 1.3 enabled, ensure no
   `ssl_ecdh_curve` or older proxy disables it, verify with
   `openssl s_client -connect <host>:443 -groups X25519MLKEM768`, and log
   `$ssl_curve` to measure adoption.
2. **Add WireGuard preshared keys** per peer (or evaluate Rosenpass) for
   quantum-resistant tunnel confidentiality; the peer config download flow
   exists.
3. **SSH and host tooling:** use OpenSSH versions defaulting to hybrid ML-KEM
   key exchange for host/admin access.
4. **Inventory (cryptographic bill of materials):** list every algorithm, key,
   library, certificate, and use, including partners (IdPs, LMS); keep it in the
   repo, update each release, and add a CI check failing when new algorithm
   names are introduced without being listed.

### Phase 1 — 2027 to 2028: build crypto-agility

- **One crypto layer:** route signing, verifying, key wrapping, and encryption
  through `app/crypto`; store algorithm identifier and key ID with signed or
  encrypted data; never infer; keep envelopes versioned (`v1:` prefix pattern).
  Add `v2:` for AES-256-GCM or hybrid-wrapped keys and a re-encryption script
  (there is already `reencrypt_secrets`).
- **Algorithm allowlists for inbound tokens** (OIDC, LTI, SAML), configured in
  settings, so PQ algorithms can be added and weak ones removed on schedule.
- **Routine key rotation**, including the badge issuer key (`kid` exists), with
  tested rotation.
- **Vetted libraries only:** pinned `cryptography==50.0.2` supports ML-KEM and
  ML-DSA when built against OpenSSL 3.5+. Verify wheels bundle a backend where
  the PQ modules import at build time; avoid experimental packages; do not write
  custom hybrid constructions.

### Phase 2 — 2028 to 2030: protect long-lived artefacts and stored data

- **Credentials/certificates:** hosted Open Badges can be re-signed with PQ or
  hybrid signatures; plan dual signatures (Ed25519 plus ML-DSA) for downloaded
  JWTs once credential standards define them, and append-only hashes of issued
  credentials to prove what existed at issue time. Treat hash-based SLH-DSA as
  the conservative long-lived option.
- **Release signing:** add a second PQ signature to the supply-chain lock and
  artefacts when tooling supports it, keeping PGP during overlap (also supports
  CRA SBOM/update-integrity expectations).
- **Backups and stored secrets:** wrap backup/database keys with hybrid KEM
  (X25519 + ML-KEM-768) instead of classical-only wrapping; use 256-bit
  symmetric keys for data confidential for 10+ years.
- **Internal traffic:** TLS 1.3 with hybrid key exchange between backend, DB,
  Redis, Docker proxy, and metrics where versions allow; avoid sensitive
  plaintext over Docker networks.
- **Optional internal PKI:** test ML-DSA certificates with `cryptography` or a
  private CA early.

### Phase 3 — 2030 to 2031: enforce and prove

Disable classical-only key exchange on high-priority paths (admin access, VPN,
backups, API) and require PQ-hybrid; deprecate RSA-2048 and P-256 on the NIST
schedule after 2030; publish a PQC status page; run a full key/algorithm
migration drill and record what breaks; track partner PQ status in contracts.

### What not to expect

Public website certificates stay classical for a while (Merkle Tree Certificates
are being developed by browsers/CA); passkeys and SSO signatures depend on
others; PQ signatures are large (roughly 2,420 bytes for ML-DSA-44 versus 64 for
ECDSA-P256), so avoid them where size is tight (cookies, URLs, QR badges) and
test older proxies/firewalls against larger ClientHello.

### Tests and evidence

CI check listing every algorithm in use and failing on unapproved ones; handshake
test requiring X25519MLKEM768 and a clean fallback until disabled; key-rotation
test per key type and re-encryption test for the `v2` envelope; performance check
of handshake time/CPU; short cryptographic-posture document for procurement.

### First steps

1. Check nginx OpenSSL version and confirm hybrid TLS with `openssl s_client`.
2. Add WireGuard preshared keys.
3. Write the crypto inventory and CI check.
4. Build the agility layer (Phase 1).

## 3. Vector search with pgvector

No vector or embedding code was found in the repository at review time; the
stack is PostgreSQL 17 plus Valkey. Start with the `pgvector` extension rather
than a separate vector database: vectors stay beside tenant columns and row-level
security, so isolation and course access rules apply, and erasure/backups cover
them without a new system. A dedicated vector service is only warranted at
millions of vectors or heavy filtered search.

### Where it helps, safest first

1. **Semantic search over public content (best first project).** Embed lab
   descriptions, workbook/wiki pages, quiz/question text, hints, and error-catalog
   messages for natural-language and cross-language search (a French query can
   find English content and vice versa). No student data, low privacy risk.
   Command palette (`Ctrl+K`) can search content, not just page names.
2. **Instructor tools.** Duplicate/near-duplicate detection for generated labs
   and questions; suggested tags and competency/NICE/ATT&CK mappings for human
   acceptance; related-lab suggestions for courses/workbooks.
3. **Support and help.** Match new tickets/errors to similar past tickets and
   help articles; embed the error catalog.
4. **Survey/feedback themes.** Cluster free-text answers, show counts and sample
   quotes with a human in the loop.
5. **Evidence review assistance.** Flag similar submissions as cues for
   reviewers, never automatic decisions.
6. **Grounded hints / study assistant (RAG).** Retrieve workbook sections and
   answer from them; most valuable and riskiest, do last.
7. **Content-based "what next" suggestions.** Recommend similar exercises;
   handle carefully because it profiles learners.

### How to build it

- **Schema:** table per content type with content ID, text hash,
  `embedding vector(N)`, embedding model name/version, tenant or course ID, and
  HNSW index; store model version for re-embedding.
- **Pipeline:** embed at release or on content change (compare hashes) in a
  background worker; do not compute embeddings in request handlers (the backend
  review found event-loop blocking already).
- **Hybrid search:** combine Postgres full-text with vector similarity; keywords
  win for CVE IDs, tool names, and flag formats, vectors win for intent.
- **Filter before ranking:** tenant, course visibility, and role filters in the
  same query so search never returns unpublished/restricted labs.
- **Model:** prefer a self-hosted open-weight multilingual embedding model to
  avoid third-party transfers (Law 25/GDPR/hosting-region questions); if using
  an external API, embed only public content.
- **Evaluate:** 50-100 real queries with expected results in CI; track hit rate
  when models/settings change.
- **Observe:** query counts, latency, zero-result searches without user
  identifiers.

### Privacy, safety, and compliance rules

- **Embeddings of personal data are personal data.** If embedding student free
  text (tickets, evidence, surveys), tie vectors to the owner with cascading
  delete, include them in erasure and ledger, retention, and subject-access
  exports; embeddings can leak information about the original text.
- **Keep flags and solutions out of any student-queryable index.** Use a
  separate instructor-only index for answer keys and never put them in a
  student assistant's retrieval context.
- **Defend against prompt injection** in retrieved content (instructor-uploaded
  workbooks are user content); keep the assistant read-only and apply upload
  sanitizing.
- **Access control at retrieval time**, not in the prompt.
- **Transparency and oversight:** tell users when AI is used, allow opting out
  of personalisation, keep humans responsible for grades/certificates/eligibility,
  classify learner-evaluating/path-steering features with counsel.
- **Do not rely on loosened GDPR rules**; AI-training legitimate-interest
  proposals are still being negotiated.

### What not to use vectors for

Exact lookups, authorization, flag checking, scoring/grading, deduplicating
users, or anything that must be explained and reproduced exactly.

### Suggested order

1. **Phase 1 (public content only):** pgvector + hybrid search for labs, wiki,
   questions, and error catalog, with the evaluation set.
2. **Phase 2:** instructor duplicate detection/tag suggestions and support
   matching.
3. **Phase 3:** grounded assistant and recommendations after governance, privacy
   review, and a per-institution AI feature switch.

### Applying the same pattern on an investigation platform

The same pgvector-first approach fits a separate investigation or discovery
platform (for example `OpenDiscoveryEngine`): store embeddings beside findings,
evidence, detector descriptions, and asset metadata in its existing PostgreSQL,
with `tenant_id` and role/visibility filters applied before ranking. Keep exact
identifiers, hashes, indicators, and flags out of vector-only paths. Confirm the
target repository before writing migrations or code there.

## Sources

Links supplied by the reviewer for follow-up verification (timelines and legal
text still need confirmation with counsel):

- [EU AI Omnibus — European Parliament legislative train](https://www.europarl.europa.eu/legislative-train/package-digital-package/file-digital-omnibus-on-ai)
- [CRA reporting — European Commission](https://digital-strategy.ec.europa.eu/en/policies/cra-reporting)
- [GDPR Omnibus status — European Parliament spotlight](https://www.europarl.europa.eu/legislative-train/spotlight-JD26/file-digital-package)
- [Canada Bill C-36 — DLA Piper summary](https://www.dlapiper.com/insights/publications/2026/06/canada-tables-bill-c36-the-protecting-privacy-and-consumer-data-act)
- [Ontario Enhancing Digital Security and Trust Act](https://www.ontario.ca/page/enhancing-digital-security-and-trust-act)
- [Canada post-quantum cryptography migration roadmap (ITSM.40.01)](https://www.cyber.gc.ca/en/guidance/roadmap-migration-post-quantum-cryptography-government-canada-itsm40001)
- [NIST IR 8547 — Transition to post-quantum cryptography standards](https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8547.pdf)
- [NGINX post-quantum cryptography support](https://blog.nginx.org/blog/pqc-nginx)
- [Shipping post-quantum cryptography to Python — Trail of Bits](https://blog.trailofbits.com/2026/06/30/shipping-post-quantum-cryptography-to-python/)

## Related

- [CI enforcement, secrets hygiene, and privacy operations recommendations](CI-SECRETS-AND-PRIVACY-RECOMMENDATIONS-2026-12-22.md)
- [Release safety and operations recommendations](RELEASE-SAFETY-RECOMMENDATIONS-2026-12-22.md)
- [Backend security and performance review](BACKEND-SECURITY-PERFORMANCE-REVIEW-2026-12-22.md)
- [Documentation update backlog](../DOCUMENTATION-UPDATE-BACKLOG.md)
