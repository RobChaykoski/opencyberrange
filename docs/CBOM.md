# Cryptography Bill of Materials (CBOM)

Status: **current for release 5.65.105** (2027-01-02). Generated from
`scripts/generate-cbom.py`; do not edit by hand. The machine-readable CycloneDX
1.6 CBOM is committed at
`platform/backend/app/data/about/sbom/cbom.json` and is downloadable from the
About page alongside the SBOMs.

This is a working inventory for operators, security reviewers, and procurement.
It lists the algorithms, protocols, key material, and cryptographic libraries the
platform uses. It is not a certification or legal advice. Update it with
`python scripts/generate-cbom.py`; CI runs `--check` and fails when the
inventory or this page is stale.

## Algorithms

| Asset | Use | Location | Quantum posture |
|---|---|---|---|
| AES-128-CBC | Encrypt TOTP secrets, WireGuard private keys, SSO/LTI secrets, backup/run secrets | platform/backend/app/crypto.py; WG_ENCRYPTION_KEY | symmetric-ok/limited-margin |
| HMAC-SHA-256 | Fernet integrity, consent suppression hashes, constant-time comparisons | platform/backend/app/crypto.py; app/consent/suppression.py; app/auth.py | symmetric-ok |
| Argon2id | User password and MFA recovery-code hashes | platform/backend/app/auth.py (ARGON2_*); app/services/mfa.py | symmetric-ok |
| bcrypt | Legacy password verification only | platform/backend/app/auth.py | symmetric-ok/legacy |
| HMAC-SHA-256 JWT (HS256) | Session/access tokens, password reset tokens, LTI session tokens | platform/backend/app/auth.py; app/services/password_reset.py; app/services/lti.py; JWT_SECRET / JWT_ALGORITHM | symmetric-ok |
| HMAC-SHA-1 (TOTP) | Second factor for local accounts | platform/backend/app/services/totp.py; app/services/mfa.py | symmetric-ok |
| ECDSA P-256 (ES256) | Passkey second factor / sign-in | platform/backend/app/services/webauthn_service.py; webauthn credentials | quantum-vulnerable |
| RSASSA-PKCS1-v1_5 SHA-256 (RS256) | Passkey second factor / sign-in | platform/backend/app/services/webauthn_service.py; webauthn credentials | quantum-vulnerable |
| EdDSA Ed25519 | Passkey second factor / sign-in | platform/backend/app/services/webauthn_service.py; webauthn credentials | quantum-vulnerable |
| X25519 key agreement | Lab VPN tunnels (UDP 51820) and peer key generation | platform/backend/app/services/wireguard_manager.py; host WireGuard | quantum-vulnerable/harvest-now |
| ChaCha20-Poly1305 | WireGuard transport | WireGuard peer protocol (host) | symmetric-ok |
| Ed25519 (Open Badges signing) | Long-lived Open Badges credential signatures | platform/backend/app/services/open_badges.py; open_badge_signing_key | quantum-vulnerable/long-lived |
| RSA-SHA256 (RS256/RS384) | LMS LTI 1.3 launch and grade passback | platform/backend/app/services/lti.py; lti_platforms private keys (Fernet-encrypted) | quantum-vulnerable/partner-controlled |
| XML Digital Signature (RSA-SHA256) | Enterprise SAML SSO | platform/backend/app/services/saml_auth.py; python3-saml/xmlsec | quantum-vulnerable/partner-controlled |
| OIDC ID-token verification (RS256/ES256) | Enterprise OIDC SSO | platform/backend/app/services/oidc.py; provider JWKS | quantum-vulnerable/partner-controlled |
| SHA-256 | Integrity digests, lab flag hashes, evidence/snapshot hashes, release lock | platform/backend/app/* (hashlib/sha256); scripts/supply_chain.py; scripts/generate-integrity-manifest.py | symmetric-ok |
| Unsalted SHA-256 (legacy recovery codes) | Legacy MFA recovery-code verification | platform/backend/app/services/mfa.py | symmetric-ok/legacy |
| Ed25519 (release signing) | Release authenticity and supply-chain lock integrity | Release key 68A817762C831475F00DB54E775050A4C4921814 (offline private key) | quantum-vulnerable/long-lived |
| OpenPGP RSA-3072 (offsite backups) | Offsite encrypted backups | OCR Offsite Backup key 84F6ACCD1A0E0CB0 (host/operator keyring) | quantum-vulnerable/harvest-now |

## Protocols and certificates

| Asset | Use | Location | Quantum posture |
|---|---|---|---|
| TLS 1.2/1.3 (nginx edge) | Public HTTPS (443/TCP) | platform/frontend/nginx-ssl.conf | quantum-vulnerable/harvest-now |
| WireGuard VPN | Lab VPN (51820/UDP) | WireGuard peer manager; platform/labs networks | quantum-vulnerable/harvest-now |
| OpenSSH (host administration) | Host administration and deploy transport | Host sshd (outside repository) | quantum-vulnerable/transitioning |
| SMTP with STARTTLS/SSL | Account notification email | platform/backend/app/services/mail.py; mail_security setting | quantum-vulnerable/relay-controlled |
| OIDC / SAML / LTI HTTPS federation | Institutional SSO and LMS integration | platform/backend/app/services/{oidc,saml_auth,lti}.py | partner-controlled |

Edge TLS certificates and private keys are deployment-managed (self-signed, CA,
or ACME) and are not stored in this repository; see
[`TLS-RENEWAL.md`](TLS-RENEWAL.md). Partner IdP/LMS certificates are
institution-controlled.

## Key material and storage

| Asset | Use | Location | Quantum posture |
|---|---|---|---|
| WG_ENCRYPTION_KEY (Fernet key) | Envelope encryption of TOTP secrets, WireGuard private keys, SSO/LTI secrets, backup/run secrets | Environment .env (WG_ENCRYPTION_KEY, WG_ENCRYPTION_KEY_PREVIOUS) | symmetric-ok/limited-margin |
| JWT_SECRET | Access/refresh/impersonation/reset token signing | Environment .env (JWT_SECRET) | symmetric-ok |
| Per-user TOTP secrets | MFA enrollment | users.totp_secret (Fernet-encrypted) | symmetric-ok |
| Password hashes | Local account authentication | users.hashed_password | symmetric-ok |
| MFA recovery-code hashes | MFA recovery codes | users.mfa_recovery_codes; mfa_recovery_generated_at | symmetric-ok |
| WireGuard private keys | Lab VPN peers | vpn_peers.private_key (Fernet-encrypted) | quantum-vulnerable |
| Open Badges issuer private key | Open Badges 3.0 JWT-VC signing | platform_settings.open_badge_signing_key; retired list | quantum-vulnerable/long-lived |
| LTI platform private keys | LTI 1.3 sign-in and grade passback | lti_platforms.* (Fernet-encrypted) | quantum-vulnerable/partner-controlled |
| Release signing key (GnuPG) | Release tags and supply-chain lock signatures | Operator offline key 68A817762C831475F00DB54E775050A4C4921814 | quantum-vulnerable/long-lived |
| Offsite backup OpenPGP key | Offsite backup confidentiality | Host/operator keyring 84F6ACCD1A0E0CB0; scripts/backup.sh | quantum-vulnerable/harvest-now |

Secrets are encrypted with `app/crypto.py` (`v1:` Fernet envelope, additive
`MultiFernet` rotation with `WG_ENCRYPTION_KEY_PREVIOUS`), and the startup
validator refuses placeholder or malformed keys in production.

## Cryptographic libraries

| Library | Version | Role |
|---|---:|---|
| cryptography | 50.0.2 | Fernet, Ed25519, X25519, RSA/ECDSA primitives, X.509 |
| pyjwt | 2.15.1 | HS256 JWT signing/verification and LTI/OIDC token checks |
| pwdlib | 0.4.2 | Argon2id password/recovery-code hashing and legacy bcrypt adapter |
| bcrypt | 5.1.0 | Legacy password verification adapter |
| pyotp | 2.12.5 | TOTP generation and verification (HMAC-SHA-1) |
| webauthn | 3.1.0 | WebAuthn/passkey challenge and assertion verification |
| python3-saml | 1.16.0 | SAML 2.0 assertion signature verification (xmlsec/lxml) |

## Post-quantum posture and next steps

- **Symmetric and hashing:** AES-128-CBC/Fernet, HMAC-SHA-256, ChaCha20-Poly1305,
  Argon2id, and SHA-256 resist Shor; Grover lowers effective margins. The planned
  envelope upgrade is AES-256-GCM (`v2:`) with re-encryption tooling.
- **Public-key exposure:** TLS edge key exchange, WireGuard tunnels, Open Badges
  signatures, release signatures, LTI/SAML/OIDC federation, and offsite backup
  wrapping use classical RSA/ECDSA/Ed25519/X25519 and are exposed to
  harvest-now-decrypt-later or long-lived forgery. Priorities: hybrid
  X25519MLKEM768 at nginx (confirm OpenSSL 3.5+), per-peer WireGuard preshared
  keys or Rosenpass, dual PQ signatures for long-lived releases/badges, and
  hybrid backup key wrapping.
- **Watch items:** FIDO/W3C post-quantum passkeys, LMS IdP PQ roadmaps, and
  OpenPGP/PQ signature tooling. See
  [`reviews/COMPLIANCE-PQC-AND-SEARCH-RECOMMENDATIONS-2026-12-22.md`](reviews/COMPLIANCE-PQC-AND-SEARCH-RECOMMENDATIONS-2026-12-22.md).

## Sources

- `versions.yaml` release/date and backend pins
- `platform/backend/requirements.txt`
- `platform/backend/app/auth.py`, `app/crypto.py`, `app/services/mfa.py`,
  `app/services/open_badges.py`, `app/services/lti.py`,
  `app/services/wireguard_manager.py`, `app/services/webauthn_service.py`,
  `app/services/saml_auth.py`, `app/services/mail.py`
- `platform/frontend/nginx-ssl.conf`
- `scripts/supply_chain.py`, `scripts/generate-integrity-manifest.py`

## Refresh / verify

```bash
python scripts/generate-cbom.py
python scripts/generate-cbom.py --check
```
