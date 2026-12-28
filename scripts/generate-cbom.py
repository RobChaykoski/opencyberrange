#!/usr/bin/env python3
"""Generate the Cryptography Bill of Materials (CBOM) and human-readable summary.

The CBOM is a CycloneDX 1.6 JSON document that records the algorithms,
protocols, key material, and cryptographic libraries used by the platform. It is
committed with the release artefacts and served from the About page alongside
the SBOMs. ``--check`` verifies both generated files are current.

Usage:
    python scripts/generate-cbom.py
    python scripts/generate-cbom.py --check
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import uuid
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
VERSIONS = ROOT / "versions.yaml"
REQUIREMENTS = ROOT / "platform" / "backend" / "requirements.txt"
CBOM_JSON = ROOT / "platform" / "backend" / "app" / "data" / "about" / "sbom" / "cbom.json"
CBOM_DOC = ROOT / "docs" / "CBOM.md"


def _requirements() -> dict[str, str]:
    values: dict[str, str] = {}
    for line in REQUIREMENTS.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^([A-Za-z0-9_.-]+)(?:\[[^\]]+\])?==([^\s;]+)", line.strip())
        if match:
            values[match.group(1).lower()] = match.group(2)
    return values


def _component(
    bom_ref: str,
    name: str,
    description: str,
    crypto_properties: dict,
    properties: list[dict[str, str]],
) -> dict:
    return {
        "type": "cryptographic-asset",
        "bom-ref": bom_ref,
        "name": name,
        "description": description,
        "cryptoProperties": crypto_properties,
        "properties": properties,
    }


def _props(use: str, location: str, quantum: str, note: str = "") -> list[dict[str, str]]:
    rows = [
        {"name": "swec:use", "value": use},
        {"name": "swec:location", "value": location},
        {"name": "swec:quantumRisk", "value": quantum},
    ]
    if note:
        rows.append({"name": "swec:migrationNote", "value": note})
    return rows


def _library(bom_ref: str, name: str, version: str, use: str) -> dict:
    return {
        "type": "library",
        "bom-ref": bom_ref,
        "name": name,
        "version": version,
        "description": use,
        "properties": [
            {"name": "swec:use", "value": use},
            {"name": "swec:source", "value": "platform/backend/requirements.txt"},
        ],
    }


def build_cbom() -> tuple[str, str]:
    versions = yaml.safe_load(VERSIONS.read_text(encoding="utf-8")) or {}
    platform = versions.get("platform") or {}
    version = str(platform.get("version", ""))
    release_date = str(platform.get("date", ""))
    req = _requirements()

    def rv(name: str, fallback: str = "") -> str:
        return req.get(name.lower(), fallback)

    algorithms = [
        _component(
            "crypto-alg-aes128-cbc-fernet",
            "AES-128-CBC",
            "Fernet symmetric encryption for stored secrets (v1 envelope, MultiFernet rotation).",
            {
                "assetType": "algorithm",
                "algorithmProperties": {
                    "primitive": "block-cipher",
                    "parameterSetIdentifier": "128",
                    "mode": "CBC",
                    "padding": "PKCS7",
                    "cryptoFunctions": ["encrypt", "decrypt"],
                    "classicalSecurityLevel": 128,
                    "nistQuantumSecurityLevel": 1,
                },
            },
            _props(
                "Encrypt TOTP secrets, WireGuard private keys, SSO/LTI secrets, backup/run secrets",
                "platform/backend/app/crypto.py; WG_ENCRYPTION_KEY",
                "symmetric-ok/limited-margin",
                "Symmetric keys resist Shor; 128-bit margin is below 256-bit target; plan v2 AES-256-GCM envelope.",
            ),
        ),
        _component(
            "crypto-alg-hmac-sha256",
            "HMAC-SHA-256",
            "Fernet authentication tag, audit ancestor hashing, and token/flag comparisons.",
            {
                "assetType": "algorithm",
                "algorithmProperties": {
                    "primitive": "mac",
                    "parameterSetIdentifier": "256",
                    "cryptoFunctions": ["sign", "verify"],
                    "classicalSecurityLevel": 256,
                    "nistQuantumSecurityLevel": 2,
                },
            },
            _props(
                "Fernet integrity, consent suppression hashes, constant-time comparisons",
                "platform/backend/app/crypto.py; app/consent/suppression.py; app/auth.py",
                "symmetric-ok",
            ),
        ),
        _component(
            "crypto-alg-argon2id",
            "Argon2id",
            "Password and recovery-code hashing (memory-hard); legacy bcrypt verifies and upgrades on login.",
            {
                "assetType": "algorithm",
                "algorithmProperties": {
                    "primitive": "key-derive",
                    "parameterSetIdentifier": "memory=64 MiB, iterations=3, parallelism=4, hash=32, salt=16",
                    "cryptoFunctions": ["key-derive"],
                    "classicalSecurityLevel": 128,
                    "nistQuantumSecurityLevel": 1,
                },
            },
            _props(
                "User password and MFA recovery-code hashes",
                "platform/backend/app/auth.py (ARGON2_*); app/services/mfa.py",
                "symmetric-ok",
            ),
        ),
        _component(
            "crypto-alg-bcrypt-legacy",
            "bcrypt",
            "Legacy password hash verification; successful logins upgrade to Argon2id.",
            {
                "assetType": "algorithm",
                "algorithmProperties": {
                    "primitive": "key-derive",
                    "parameterSetIdentifier": "bcrypt cost per pwdlib default",
                    "cryptoFunctions": ["key-derive"],
                    "classicalSecurityLevel": 128,
                    "nistQuantumSecurityLevel": 1,
                },
            },
            _props("Legacy password verification only", "platform/backend/app/auth.py", "symmetric-ok/legacy"),
        ),
        _component(
            "crypto-alg-jwt-hs256",
            "HMAC-SHA-256 JWT (HS256)",
            "Signed access, refresh-family, impersonation, LTI session, and password-reset tokens.",
            {
                "assetType": "algorithm",
                "algorithmProperties": {
                    "primitive": "mac",
                    "parameterSetIdentifier": "256",
                    "cryptoFunctions": ["sign", "verify"],
                    "classicalSecurityLevel": 256,
                    "nistQuantumSecurityLevel": 2,
                },
            },
            _props(
                "Session/access tokens, password reset tokens, LTI session tokens",
                "platform/backend/app/auth.py; app/services/password_reset.py; app/services/lti.py; JWT_SECRET / JWT_ALGORITHM",
                "symmetric-ok",
                "Algorithm is pinned to JWT_ALGORITHM and checked on decode.",
            ),
        ),
        _component(
            "crypto-alg-totp-hmac-sha1",
            "HMAC-SHA-1 (TOTP)",
            "Time-based one-time passwords (RFC 6238), 30-second step, six digits, one-step drift.",
            {
                "assetType": "algorithm",
                "algorithmProperties": {
                    "primitive": "mac",
                    "parameterSetIdentifier": "SHA-1 / 30s / 6 digits",
                    "cryptoFunctions": ["sign", "verify"],
                    "classicalSecurityLevel": 128,
                    "nistQuantumSecurityLevel": 1,
                },
            },
            _props(
                "Second factor for local accounts",
                "platform/backend/app/services/totp.py; app/services/mfa.py",
                "symmetric-ok",
                "SHA-1 is used only inside TOTP as specified by RFC 6238; accepted steps are replay-guarded.",
            ),
        ),
        _component(
            "crypto-alg-webauthn-es256",
            "ECDSA P-256 (ES256)",
            "Passkey/WebAuthn assertion and device signature algorithm.",
            {
                "assetType": "algorithm",
                "algorithmProperties": {
                    "primitive": "signature",
                    "parameterSetIdentifier": "P-256",
                    "curve": "P-256",
                    "cryptoFunctions": ["sign", "verify"],
                    "classicalSecurityLevel": 128,
                    "nistQuantumSecurityLevel": 0,
                },
            },
            _props(
                "Passkey second factor / sign-in",
                "platform/backend/app/services/webauthn_service.py; webauthn credentials",
                "quantum-vulnerable",
                "Shor breaks ECC; track FIDO/W3C post-quantum authenticator availability.",
            ),
        ),
        _component(
            "crypto-alg-webauthn-rs256",
            "RSASSA-PKCS1-v1_5 SHA-256 (RS256)",
            "Passkey/WebAuthn device signature algorithm when the authenticator uses RSA.",
            {
                "assetType": "algorithm",
                "algorithmProperties": {
                    "primitive": "signature",
                    "parameterSetIdentifier": "RSA >= 2048",
                    "cryptoFunctions": ["sign", "verify"],
                    "classicalSecurityLevel": 112,
                    "nistQuantumSecurityLevel": 0,
                },
            },
            _props(
                "Passkey second factor / sign-in",
                "platform/backend/app/services/webauthn_service.py; webauthn credentials",
                "quantum-vulnerable",
                "Shor breaks RSA; authenticator-side migration.",
            ),
        ),
        _component(
            "crypto-alg-webauthn-eddsa",
            "EdDSA Ed25519",
            "Passkey/WebAuthn device signature algorithm when the authenticator uses EdDSA.",
            {
                "assetType": "algorithm",
                "algorithmProperties": {
                    "primitive": "signature",
                    "parameterSetIdentifier": "Ed25519",
                    "curve": "Ed25519",
                    "cryptoFunctions": ["sign", "verify"],
                    "classicalSecurityLevel": 128,
                    "nistQuantumSecurityLevel": 0,
                },
            },
            _props(
                "Passkey second factor / sign-in",
                "platform/backend/app/services/webauthn_service.py; webauthn credentials",
                "quantum-vulnerable",
                "Shor breaks Ed25519; authenticator-side migration.",
            ),
        ),
        _component(
            "crypto-alg-wireguard-x25519",
            "X25519 key agreement",
            "WireGuard peer key exchange and WireGuard keypair generation.",
            {
                "assetType": "algorithm",
                "algorithmProperties": {
                    "primitive": "key-agree",
                    "parameterSetIdentifier": "Curve25519",
                    "curve": "Curve25519",
                    "cryptoFunctions": ["key-agree"],
                    "classicalSecurityLevel": 128,
                    "nistQuantumSecurityLevel": 0,
                },
            },
            _props(
                "Lab VPN tunnels (UDP 51820) and peer key generation",
                "platform/backend/app/services/wireguard_manager.py; host WireGuard",
                "quantum-vulnerable/harvest-now",
                "Add a preshared key per peer or evaluate Rosenpass/hybrid KEM; no PSK is configured today.",
            ),
        ),
        _component(
            "crypto-alg-wireguard-chacha20poly1305",
            "ChaCha20-Poly1305",
            "WireGuard transport encryption and authentication.",
            {
                "assetType": "algorithm",
                "algorithmProperties": {
                    "primitive": "ae",
                    "parameterSetIdentifier": "256",
                    "cryptoFunctions": ["encrypt", "decrypt"],
                    "classicalSecurityLevel": 256,
                    "nistQuantumSecurityLevel": 2,
                },
            },
            _props(
                "WireGuard transport",
                "WireGuard peer protocol (host)",
                "symmetric-ok",
            ),
        ),
        _component(
            "crypto-alg-open-badges-ed25519",
            "Ed25519 (Open Badges signing)",
            "JWT-VC signing for issued Open Badges 3.0 credentials and key thumbprints.",
            {
                "assetType": "algorithm",
                "algorithmProperties": {
                    "primitive": "signature",
                    "parameterSetIdentifier": "Ed25519",
                    "curve": "Ed25519",
                    "cryptoFunctions": ["sign", "verify"],
                    "classicalSecurityLevel": 128,
                    "nistQuantumSecurityLevel": 0,
                },
            },
            _props(
                "Long-lived Open Badges credential signatures",
                "platform/backend/app/services/open_badges.py; open_badge_signing_key",
                "quantum-vulnerable/long-lived",
                "Plan dual PQ signatures and append-only issuance hashes once credential standards settle.",
            ),
        ),
        _component(
            "crypto-alg-lti-rsa-rs256",
            "RSA-SHA256 (RS256/RS384)",
            "LTI 1.3 client assertions, LTI platform keys, and LTI OIDC token verification.",
            {
                "assetType": "algorithm",
                "algorithmProperties": {
                    "primitive": "signature",
                    "parameterSetIdentifier": "RSA (platform/partner keys)",
                    "cryptoFunctions": ["sign", "verify"],
                    "classicalSecurityLevel": 112,
                    "nistQuantumSecurityLevel": 0,
                },
            },
            _props(
                "LMS LTI 1.3 launch and grade passback",
                "platform/backend/app/services/lti.py; lti_platforms private keys (Fernet-encrypted)",
                "quantum-vulnerable/partner-controlled",
                "RS256/RS384/ES256/ES384 accepted for partners; migrate with LMS/PQ roadmap.",
            ),
        ),
        _component(
            "crypto-alg-saml-xml-dsig",
            "XML Digital Signature (RSA-SHA256)",
            "SAML 2.0 assertion signatures verified through python3-saml/xmlsec.",
            {
                "assetType": "algorithm",
                "algorithmProperties": {
                    "primitive": "signature",
                    "parameterSetIdentifier": "Partner IdP certificate (RSA/ECDSA)",
                    "cryptoFunctions": ["verify"],
                    "classicalSecurityLevel": 112,
                    "nistQuantumSecurityLevel": 0,
                },
            },
            _props(
                "Enterprise SAML SSO",
                "platform/backend/app/services/saml_auth.py; python3-saml/xmlsec",
                "quantum-vulnerable/partner-controlled",
            ),
        ),
        _component(
            "crypto-alg-oidc-idtoken",
            "OIDC ID-token verification (RS256/ES256)",
            "OIDC authorization-code flow token verification against the provider JWKS.",
            {
                "assetType": "algorithm",
                "algorithmProperties": {
                    "primitive": "signature",
                    "parameterSetIdentifier": "Provider JWKS (RSA/ECDSA)",
                    "cryptoFunctions": ["verify"],
                    "classicalSecurityLevel": 112,
                    "nistQuantumSecurityLevel": 0,
                },
            },
            _props(
                "Enterprise OIDC SSO",
                "platform/backend/app/services/oidc.py; provider JWKS",
                "quantum-vulnerable/partner-controlled",
            ),
        ),
        _component(
            "crypto-alg-sha256-integrity",
            "SHA-256",
            "Flag hashes, audit/evidence hash chains, cert/transcript/report digests, supply-chain lock and integrity manifest hashes.",
            {
                "assetType": "algorithm",
                "algorithmProperties": {
                    "primitive": "hash",
                    "parameterSetIdentifier": "256",
                    "cryptoFunctions": ["digest"],
                    "classicalSecurityLevel": 128,
                    "nistQuantumSecurityLevel": 1,
                },
            },
            _props(
                "Integrity digests, lab flag hashes, evidence/snapshot hashes, release lock",
                "platform/backend/app/* (hashlib/sha256); scripts/supply_chain.py; scripts/generate-integrity-manifest.py",
                "symmetric-ok",
            ),
        ),
        _component(
            "crypto-alg-legacy-recovery-sha256",
            "Unsalted SHA-256 (legacy recovery codes)",
            "Legacy recovery-code hashes still accepted and replaced with Argon2id on next use.",
            {
                "assetType": "algorithm",
                "algorithmProperties": {
                    "primitive": "hash",
                    "parameterSetIdentifier": "256",
                    "cryptoFunctions": ["digest"],
                    "classicalSecurityLevel": 128,
                    "nistQuantumSecurityLevel": 1,
                },
            },
            _props(
                "Legacy MFA recovery-code verification",
                "platform/backend/app/services/mfa.py",
                "symmetric-ok/legacy",
                "Migrate remaining legacy rows by regeneration/use; no new unsalted hashes are written.",
            ),
        ),
        _component(
            "crypto-alg-release-signing-ed25519",
            "Ed25519 (release signing)",
            "GnuPG Ed25519 detached signatures over release tags and supply-chain locks.",
            {
                "assetType": "algorithm",
                "algorithmProperties": {
                    "primitive": "signature",
                    "parameterSetIdentifier": "Ed25519",
                    "curve": "Ed25519",
                    "cryptoFunctions": ["sign", "verify"],
                    "classicalSecurityLevel": 128,
                    "nistQuantumSecurityLevel": 0,
                },
            },
            _props(
                "Release authenticity and supply-chain lock integrity",
                "Release key 68A817762C831475F00DB54E775050A4C4921814 (offline private key)",
                "quantum-vulnerable/long-lived",
                "Plan dual PQ signatures for releases as tooling supports.",
            ),
        ),
        _component(
            "crypto-alg-backup-openpgp-rsa3072",
            "OpenPGP RSA-3072 (offsite backups)",
            "GnuPG encryption of off-host backup dumps.",
            {
                "assetType": "algorithm",
                "algorithmProperties": {
                    "primitive": "pke",
                    "parameterSetIdentifier": "RSA-3072",
                    "cryptoFunctions": ["encrypt", "decrypt"],
                    "classicalSecurityLevel": 128,
                    "nistQuantumSecurityLevel": 0,
                },
            },
            _props(
                "Offsite encrypted backups",
                "OCR Offsite Backup key 84F6ACCD1A0E0CB0 (host/operator keyring)",
                "quantum-vulnerable/harvest-now",
                "Move backup wrapping to hybrid KEM/keywrap when tooling supports.",
            ),
        ),
    ]

    protocols = [
        _component(
            "crypto-proto-tls-edge",
            "TLS 1.2/1.3 (nginx edge)",
            "HTTPS edge terminates TLS in nginx for the SPA, API, wiki, and LTI pages.",
            {
                "assetType": "protocol",
                "protocolProperties": {
                    "type": "tls",
                    "version": "1.2/1.3",
                    "cipherSuites": ["HIGH:!aNULL:!MD5"],
                    "cryptoRefArray": ["crypto-alg-aes128-cbc-fernet", "crypto-alg-sha256-integrity"],
                },
            },
            _props(
                "Public HTTPS (443/TCP)",
                "platform/frontend/nginx-ssl.conf",
                "quantum-vulnerable/harvest-now",
                "Classical ECDHE today; verify nginx OpenSSL 3.5+ and enable hybrid X25519MLKEM768 (RFC 10024).",
            ),
        ),
        _component(
            "crypto-proto-wireguard",
            "WireGuard VPN",
            "Per-user lab VPN tunnel using X25519 and ChaCha20-Poly1305; no preshared key configured.",
            {
                "assetType": "protocol",
                "protocolProperties": {
                    "type": "wireguard",
                    "version": "1",
                    "cryptoRefArray": [
                        "crypto-alg-wireguard-x25519",
                        "crypto-alg-wireguard-chacha20poly1305",
                    ],
                },
            },
            _props(
                "Lab VPN (51820/UDP)",
                "WireGuard peer manager; platform/labs networks",
                "quantum-vulnerable/harvest-now",
                "Add per-peer preshared keys or evaluate Rosenpass/hybrid KEM.",
            ),
        ),
        _component(
            "crypto-proto-ssh-admin",
            "OpenSSH (host administration)",
            "Administrator SSH access to platform hosts with Ed25519/RSA host and user keys.",
            {
                "assetType": "protocol",
                "protocolProperties": {"type": "ssh", "version": "OpenSSH 2"},
            },
            _props(
                "Host administration and deploy transport",
                "Host sshd (outside repository)",
                "quantum-vulnerable/transitioning",
                "OpenSSH defaults on modern hosts negotiate hybrid mlkem768x25519-sha256; verify host versions.",
            ),
        ),
        _component(
            "crypto-proto-smtp-tls",
            "SMTP with STARTTLS/SSL",
            "Outbound account email over STARTTLS (587), implicit TLS (465), or plain SMTP (25, explicit dev opt-in).",
            {
                "assetType": "protocol",
                "protocolProperties": {"type": "smtp", "version": "TLS via Python ssl"},
            },
            _props(
                "Account notification email",
                "platform/backend/app/services/mail.py; mail_security setting",
                "quantum-vulnerable/relay-controlled",
            ),
        ),
        _component(
            "crypto-proto-oidc-saml-lti",
            "OIDC / SAML / LTI HTTPS federation",
            "Partner identity and LMS federation over HTTPS with signed assertions/tokens.",
            {
                "assetType": "protocol",
                "protocolProperties": {"type": "tls", "version": "1.2/1.3 (partner)"},
            },
            _props(
                "Institutional SSO and LMS integration",
                "platform/backend/app/services/{oidc,saml_auth,lti}.py",
                "partner-controlled",
            ),
        ),
    ]

    materials = [
        _component(
            "crypto-mat-wg-encryption-key",
            "WG_ENCRYPTION_KEY (Fernet key)",
            "32-byte urlsafe-base64 Fernet key protecting secret columns; previous keys supported for rotation.",
            {
                "assetType": "related-crypto-material",
                "relatedCryptoMaterialProperties": {
                    "type": "secret-key",
                    "state": "active",
                    "algorithmRef": "crypto-alg-aes128-cbc-fernet",
                    "size": 256,
                },
            },
            _props(
                "Envelope encryption of TOTP secrets, WireGuard private keys, SSO/LTI secrets, backup/run secrets",
                "Environment .env (WG_ENCRYPTION_KEY, WG_ENCRYPTION_KEY_PREVIOUS)",
                "symmetric-ok/limited-margin",
                "Rotate with app.scripts.reencrypt_secrets; plan AES-256-GCM v2.",
            ),
        ),
        _component(
            "crypto-mat-jwt-secret",
            "JWT_SECRET",
            "HMAC secret for HS256 session, reset, and impersonation tokens.",
            {
                "assetType": "related-crypto-material",
                "relatedCryptoMaterialProperties": {
                    "type": "secret-key",
                    "state": "active",
                    "algorithmRef": "crypto-alg-jwt-hs256",
                },
            },
            _props("Access/refresh/impersonation/reset token signing", "Environment .env (JWT_SECRET)", "symmetric-ok"),
        ),
        _component(
            "crypto-mat-user-totp-secrets",
            "Per-user TOTP secrets",
            "Base32 TOTP secrets encrypted at rest with Fernet; legacy plaintext rows re-encrypted at startup.",
            {
                "assetType": "related-crypto-material",
                "relatedCryptoMaterialProperties": {
                    "type": "secret-key",
                    "state": "active",
                    "algorithmRef": "crypto-alg-totp-hmac-sha1",
                },
            },
            _props("MFA enrollment", "users.totp_secret (Fernet-encrypted)", "symmetric-ok"),
        ),
        _component(
            "crypto-mat-password-hashes",
            "Password hashes",
            "Per-user Argon2id hashes; legacy bcrypt rows verified and upgraded on login.",
            {
                "assetType": "related-crypto-material",
                "relatedCryptoMaterialProperties": {
                    "type": "password",
                    "state": "active",
                    "algorithmRef": "crypto-alg-argon2id",
                },
            },
            _props("Local account authentication", "users.hashed_password", "symmetric-ok"),
        ),
        _component(
            "crypto-mat-recovery-code-hashes",
            "MFA recovery-code hashes",
            "Single-use recovery codes stored as Argon2id hashes in JSON; legacy unsalted SHA-256 accepted until replaced.",
            {
                "assetType": "related-crypto-material",
                "relatedCryptoMaterialProperties": {
                    "type": "secret-key",
                    "state": "active",
                    "algorithmRef": "crypto-alg-argon2id",
                },
            },
            _props("MFA recovery codes", "users.mfa_recovery_codes; mfa_recovery_generated_at", "symmetric-ok"),
        ),
        _component(
            "crypto-mat-wireguard-private-keys",
            "WireGuard private keys",
            "Per-user X25519 private keys encrypted with Fernet before storage.",
            {
                "assetType": "related-crypto-material",
                "relatedCryptoMaterialProperties": {
                    "type": "private-key",
                    "state": "active",
                    "algorithmRef": "crypto-alg-wireguard-x25519",
                },
            },
            _props("Lab VPN peers", "vpn_peers.private_key (Fernet-encrypted)", "quantum-vulnerable", "Add PSK for quantum-resistant tunnel confidentiality."),
        ),
        _component(
            "crypto-mat-open-badge-signing-key",
            "Open Badges issuer private key",
            "Per-deployment Ed25519 private key in platform settings; public JWK exposed for verification.",
            {
                "assetType": "related-crypto-material",
                "relatedCryptoMaterialProperties": {
                    "type": "private-key",
                    "state": "active",
                    "algorithmRef": "crypto-alg-open-badges-ed25519",
                },
            },
            _props("Open Badges 3.0 JWT-VC signing", "platform_settings.open_badge_signing_key; retired list", "quantum-vulnerable/long-lived"),
        ),
        _component(
            "crypto-mat-lti-platform-keys",
            "LTI platform private keys",
            "Per-platform RSA private keys for LTI client assertions, encrypted at rest with Fernet.",
            {
                "assetType": "related-crypto-material",
                "relatedCryptoMaterialProperties": {
                    "type": "private-key",
                    "state": "active",
                    "algorithmRef": "crypto-alg-lti-rsa-rs256",
                },
            },
            _props("LTI 1.3 sign-in and grade passback", "lti_platforms.* (Fernet-encrypted)", "quantum-vulnerable/partner-controlled"),
        ),
        _component(
            "crypto-mat-release-signing-key",
            "Release signing key (GnuPG)",
            "Offline Ed25519 release key signs tags and supply-chain locks; public key committed at docs/release-signing-key.asc.",
            {
                "assetType": "related-crypto-material",
                "relatedCryptoMaterialProperties": {
                    "type": "private-key",
                    "state": "active",
                    "algorithmRef": "crypto-alg-release-signing-ed25519",
                },
            },
            _props(
                "Release tags and supply-chain lock signatures",
                "Operator offline key 68A817762C831475F00DB54E775050A4C4921814",
                "quantum-vulnerable/long-lived",
            ),
        ),
        _component(
            "crypto-mat-backup-encryption-key",
            "Offsite backup OpenPGP key",
            "RSA-3072 OpenPGP key used by the backup pipeline to encrypt off-host database dumps.",
            {
                "assetType": "related-crypto-material",
                "relatedCryptoMaterialProperties": {
                    "type": "public-key",
                    "state": "active",
                    "algorithmRef": "crypto-alg-backup-openpgp-rsa3072",
                },
            },
            _props(
                "Offsite backup confidentiality",
                "Host/operator keyring 84F6ACCD1A0E0CB0; scripts/backup.sh",
                "quantum-vulnerable/harvest-now",
            ),
        ),
    ]

    libraries = [
        _library("crypto-lib-cryptography", "cryptography", rv("cryptography"), "Fernet, Ed25519, X25519, RSA/ECDSA primitives, X.509"),
        _library("crypto-lib-pyjwt", "pyjwt", rv("pyjwt"), "HS256 JWT signing/verification and LTI/OIDC token checks"),
        _library("crypto-lib-pwdlib", "pwdlib", rv("pwdlib"), "Argon2id password/recovery-code hashing and legacy bcrypt adapter"),
        _library("crypto-lib-bcrypt", "bcrypt", rv("bcrypt"), "Legacy password verification adapter"),
        _library("crypto-lib-pyotp", "pyotp", rv("pyotp"), "TOTP generation and verification (HMAC-SHA-1)"),
        _library("crypto-lib-webauthn", "webauthn", rv("webauthn"), "WebAuthn/passkey challenge and assertion verification"),
        _library("crypto-lib-python3-saml", "python3-saml", rv("python3-saml"), "SAML 2.0 assertion signature verification (xmlsec/lxml)"),
    ]

    components = algorithms + protocols + materials + libraries
    bom_refs = [c["bom-ref"] for c in components]
    cbom = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.6",
        "serialNumber": f"urn:uuid:{uuid.uuid5(uuid.NAMESPACE_URL, f'https://opencyberrange.local/cbom/{version}')}",
        "version": 1,
        "metadata": {
            "timestamp": f"{release_date}T00:00:00Z" if release_date else "1970-01-01T00:00:00Z",
            "tools": [
                {
                    "vendor": "SWOCTS",
                    "name": "generate-cbom.py",
                    "version": "1.0.0",
                }
            ],
            "component": {
                "type": "application",
                "bom-ref": "platform",
                "name": "SWOCTS Cyber Range",
                "version": version,
            },
            "properties": [
                {"name": "swec:cbomSchema", "value": "CycloneDX 1.6 cryptographic-asset profile"},
                {"name": "swec:inventoryScope", "value": "platform runtime, federation, edge, release, and backup cryptography"},
            ],
        },
        "components": components,
        "dependencies": [
            {"ref": "platform", "dependsOn": bom_refs[:6]},
        ],
    }
    cbom_text = json.dumps(cbom, indent=2, ensure_ascii=False) + "\n"

    def table(rows: list[tuple[str, str, str, str]]) -> str:
        lines = ["| Asset | Use | Location | Quantum posture |", "|---|---|---|---|"]
        lines.extend(f"| {a} | {b} | {c} | {d} |" for a, b, c, d in rows)
        return "\n".join(lines)

    alg_rows = []
    for comp in algorithms:
        props = {p["name"]: p["value"] for p in comp.get("properties", [])}
        alg_rows.append((comp["name"], props.get("swec:use", ""), props.get("swec:location", ""), props.get("swec:quantumRisk", "")))
    proto_rows = []
    for comp in protocols:
        props = {p["name"]: p["value"] for p in comp.get("properties", [])}
        proto_rows.append((comp["name"], props.get("swec:use", ""), props.get("swec:location", ""), props.get("swec:quantumRisk", "")))
    mat_rows = []
    for comp in materials:
        props = {p["name"]: p["value"] for p in comp.get("properties", [])}
        mat_rows.append((comp["name"], props.get("swec:use", ""), props.get("swec:location", ""), props.get("swec:quantumRisk", "")))

    doc = f"""# Cryptography Bill of Materials (CBOM)

Status: **current for release {version}** ({release_date}). Generated from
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

{table(alg_rows)}

## Protocols and certificates

{table(proto_rows)}

Edge TLS certificates and private keys are deployment-managed (self-signed, CA,
or ACME) and are not stored in this repository; see
[`TLS-RENEWAL.md`](TLS-RENEWAL.md). Partner IdP/LMS certificates are
institution-controlled.

## Key material and storage

{table(mat_rows)}

Secrets are encrypted with `app/crypto.py` (`v1:` Fernet envelope, additive
`MultiFernet` rotation with `WG_ENCRYPTION_KEY_PREVIOUS`), and the startup
validator refuses placeholder or malformed keys in production.

## Cryptographic libraries

| Library | Version | Role |
|---|---:|---|
""" + "\n".join(f"| {lib['name']} | {lib['version']} | {lib['description']} |" for lib in libraries) + f"""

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
"""
    return cbom_text, doc


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="exit 1 when files are stale")
    args = parser.parse_args()
    cbom_text, doc = build_cbom()
    if args.check:
        stale = []
        for path, text in ((CBOM_JSON, cbom_text), (CBOM_DOC, doc)):
            try:
                current = path.read_text(encoding="utf-8")
            except OSError:
                current = ""
            if current != text:
                stale.append(str(path.relative_to(ROOT)))
        if stale:
            print("CBOM is stale: " + ", ".join(stale))
            print("Run: python scripts/generate-cbom.py")
            return 1
        print("OK: CBOM and docs/CBOM.md are current")
        return 0
    CBOM_JSON.parent.mkdir(parents=True, exist_ok=True)
    CBOM_JSON.write_text(cbom_text, encoding="utf-8")
    CBOM_DOC.write_text(doc, encoding="utf-8", newline="\n")
    digest = hashlib.sha256(cbom_text.encode("utf-8")).hexdigest()
    print(f"Wrote {CBOM_JSON.relative_to(ROOT)} ({len(cbom_text.encode('utf-8'))} bytes, sha256 {digest[:16]}…)")
    print(f"Wrote {CBOM_DOC.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
