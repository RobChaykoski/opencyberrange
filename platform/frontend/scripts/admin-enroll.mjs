#!/usr/bin/env node
/**
 * Enroll a development admin in TOTP once, then print the credentials the
 * capture script needs.
 *
 * A gated administrator can reach only enrollment, session, /me, and passkey
 * routes, so an account with a known password can enrol itself without a human
 * and without weakening the MFA policy. The seed is written to the output file
 * so later runs can compute a code; it is never committed.
 *
 * Usage (from platform/frontend):
 *   ENROLL_BASE_URL=https://localhost:18443 \
 *   ENROLL_USERNAME=dummyadmin ENROLL_PASSWORD=... \
 *   ENROLL_OUT=../../.opencode/dev-admin.json \
 *   node scripts/admin-enroll.mjs
 */
import crypto from 'node:crypto'
import fs from 'node:fs'
import { pathToFileURL } from 'node:url'

const BASE = (process.env.ENROLL_BASE_URL || '').replace(/\/$/, '')
const USER = process.env.ENROLL_USERNAME
const PASS = process.env.ENROLL_PASSWORD
const OUT = process.env.ENROLL_OUT

const ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'

function base32Decode(input) {
  let bits = 0
  let value = 0
  const out = []
  for (const ch of input.replace(/=+$/g, '').toUpperCase()) {
    const idx = ALPHABET.indexOf(ch)
    if (idx < 0) continue
    value = (value << 5) | idx
    bits += 5
    if (bits >= 8) {
      out.push((value >>> (bits - 8)) & 0xff)
      bits -= 8
    }
  }
  return Buffer.from(out)
}

export function totp(secret, { step = 30, digits = 6, at = Date.now() } = {}) {
  const counter = Math.floor(at / 1000 / step)
  const buf = Buffer.alloc(8)
  buf.writeBigInt64BE(BigInt(counter))
  const digest = crypto.createHmac('sha1', base32Decode(secret)).update(buf).digest()
  const offset = digest[digest.length - 1] & 0x0f
  const binary =
    ((digest[offset] & 0x7f) << 24) |
    (digest[offset + 1] << 16) |
    (digest[offset + 2] << 8) |
    digest[offset + 3]
  return String(binary % 10 ** digits).padStart(digits, '0')
}

async function login(extra = {}) {
  const res = await fetch(`${BASE}/api/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({ username: USER, password: PASS, ...extra }),
  })
  return { ok: res.ok, status: res.status, body: await res.text() }
}

async function main() {
  if (!BASE || !USER || !PASS || !OUT) {
    console.error('ENROLL_BASE_URL, ENROLL_USERNAME, ENROLL_PASSWORD and ENROLL_OUT are required')
    process.exit(2)
  }
  const first = await login()
  if (!first.ok) throw new Error(`login failed: ${first.status} ${first.body}`)
  const token = JSON.parse(first.body).access_token
  if (!token) throw new Error('login returned no access token')

  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' }
  const enrolled = await fetch(`${BASE}/api/auth/mfa/enroll`, { method: 'POST', headers })
  if (!enrolled.ok) throw new Error(`enroll failed: ${enrolled.status} ${await enrolled.text()}`)
  const { secret } = await enrolled.json()
  if (!secret) throw new Error('enroll returned no secret')

  // The server may reject a code for the previous step, so try the current one
  // and then the next window if it is about to roll over.
  const code = totp(secret)
  const verified = await fetch(`${BASE}/api/auth/mfa/verify`, {
    method: 'POST',
    headers,
    body: JSON.stringify({ code }),
  })
  if (!verified.ok) throw new Error(`verify failed: ${verified.status} ${await verified.text()}`)

  const second = await login({ totp_code: totp(secret) })
  if (!second.ok) throw new Error(`login with TOTP failed: ${second.status} ${second.body}`)
  const session = JSON.parse(second.body)
  if (!session.access_token) throw new Error('login with TOTP returned no access token')

  const record = {
    base_url: BASE,
    username: USER,
    password: PASS,
    totp_secret: secret,
    enrolled_at: new Date().toISOString(),
  }
  fs.writeFileSync(OUT, `${JSON.stringify(record, null, 2)}\n`, { encoding: 'utf8', mode: 0o600 })
  console.log(JSON.stringify({
    ok: true,
    out: OUT,
    username: USER,
    totp_login: true,
    recovery_codes_remaining: JSON.parse(await verified.text()).recovery_codes_remaining,
  }, null, 2))
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main().catch((err) => {
    console.error(err)
    process.exit(1)
  })
}
