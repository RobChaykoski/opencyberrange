#!/usr/bin/env node
/**
 * Capture the admin System sub-tabs in a real browser.
 *
 * The admin panel is the one surface the automated UI smoke cannot reach: both
 * production administrators are MFA-gated and the smoke account is a student.
 * This script fills that gap on a development host with a dedicated admin
 * identity, so a refactor can be compared before and after.
 *
 * Usage (from platform/frontend):
 *   UI_BASE_URL=https://localhost:18443 \
 *   ADMIN_CAPTURE_USERNAME=dummyadmin \
 *   ADMIN_CAPTURE_PASSWORD=... \
 *   UI_ARTIFACT_DIR=../../.tmp-admin-capture/before \
 *   UI_BROWSER_EXECUTABLE="C:/Users/.../chrome.exe" \
 *   node scripts/admin-capture.mjs
 *
 * Environment:
 *   UI_BASE_URL              required, origin only (no trailing slash)
 *   ADMIN_CAPTURE_USERNAME   required
 *   ADMIN_CAPTURE_PASSWORD   required
 *   UI_ARTIFACT_DIR          optional, default ./admin-capture
 *   UI_BROWSER_EXECUTABLE    optional; playwright-core needs a browser path
 *
 * Exit code is non-zero when a sub-tab cannot be opened or its marker is
 * missing, so this can gate a refactor.
 */
import fs from 'node:fs'
import path from 'node:path'

import { chromium } from 'playwright-core'

import { totp } from './admin-enroll.mjs'

const BASE = (process.env.UI_BASE_URL || '').replace(/\/$/, '')
const CREDENTIALS = process.env.ADMIN_CAPTURE_CREDENTIALS
const stored = CREDENTIALS && fs.existsSync(CREDENTIALS)
  ? JSON.parse(fs.readFileSync(CREDENTIALS, 'utf8'))
  : null
const USER = process.env.ADMIN_CAPTURE_USERNAME || stored?.username
const PASS = process.env.ADMIN_CAPTURE_PASSWORD || stored?.password
const SECRET = process.env.ADMIN_CAPTURE_TOTP_SECRET || stored?.totp_secret || ''
const OUT = process.env.UI_ARTIFACT_DIR || 'admin-capture'

if (!BASE || !USER || !PASS) {
  console.error('UI_BASE_URL and admin credentials (ADMIN_CAPTURE_CREDENTIALS or username/password) are required')
  process.exit(2)
}

// selector: an element the panel renders once its data is in, so a capture
// proves the panel mounted rather than that a word is somewhere on the page.
// gated: only captured when the corresponding module flag exposes the sub-tab.
const TABS = [
  { key: 'health', label: 'Health', selector: '.security-checks-grid' },
  { key: 'metrics', label: 'Metrics', selector: '.metrics-grid' },
  { key: 'integrity', label: 'Integrity', selector: '.integrity-metrics' },
  { key: 'backups', label: 'Backups', selector: '.backup-heatmap-card' },
  { key: 'software', label: 'Software', selector: '.integrity-banner' },
  { key: 'tester', label: 'Exercise Tester', selector: '.tester-lab-picker', gated: true },
  { key: 'stress', label: 'Stress Tester', selector: '.diagnostics-terminal', gated: true },
]

async function login(attempt = 1) {
  const form = { username: USER, password: PASS }
  if (SECRET) form.totp_code = totp(SECRET)
  const res = await fetch(`${BASE}/api/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams(form),
  })
  const text = await res.text()
  // The server refuses a TOTP step at or below the last accepted one, so two
  // runs inside the same 30-second window would collide. Wait out the step and
  // retry once rather than fail a capture for timing.
  if (res.status === 401 && SECRET && text.includes('Invalid MFA code') && attempt === 1) {
    const wait = (Math.floor(Date.now() / 30000) + 1) * 30000 - Date.now() + 2000
    await new Promise((resolve) => setTimeout(resolve, wait))
    return login(2)
  }
  if (!res.ok) throw new Error(`login failed: ${res.status} ${text}`)
  const payload = JSON.parse(text)
  if (!payload.access_token) throw new Error('login returned no access token')
  return payload
}

async function main() {
  fs.mkdirSync(OUT, { recursive: true })
  const session = await login()

  const browser = await chromium.launch({
    executablePath: process.env.UI_BROWSER_EXECUTABLE || undefined,
  })
  const context = await browser.newContext({ ignoreHTTPSErrors: true, viewport: { width: 1440, height: 900 } })
  await context.addInitScript(({ token, refresh, user }) => {
    localStorage.setItem('token', token)
    if (refresh) localStorage.setItem('refresh_token', refresh)
    localStorage.setItem('user', JSON.stringify(user))
  }, {
    token: session.access_token,
    refresh: session.refresh_token,
    user: session.user,
  })

  const page = await context.newPage()
  const pageErrors = []
  page.on('pageerror', (err) => pageErrors.push(String(err)))
  page.on('console', (msg) => {
    if (msg.type() === 'error') pageErrors.push(msg.text())
  })

  await page.goto(`${BASE}/admin?tab=system`, { waitUntil: 'domcontentloaded' })

  // The automation account starts unacknowledged, and the acknowledgment dialog
  // blocks every click. Accepting it changes nothing about the account's
  // choices: the optional profiles stay off by default. Wait for either the
  // dialog or the page, because the dialog mounts after the route renders.
  await page.waitForFunction(
    () => Boolean(document.querySelector('.pa-overlay')) || document.body.innerText.includes('System'),
    null,
    { timeout: 20000 },
  )
  const acknowledge = page.getByRole('button', { name: 'I understand', exact: true })
  if ((await acknowledge.count()) && (await acknowledge.first().isVisible())) {
    await acknowledge.first().click()
    await page.locator('.pa-overlay').waitFor({ state: 'detached', timeout: 15000 }).catch(() => {})
  }

  await page.getByRole('heading', { name: 'System', exact: true }).first().waitFor({ timeout: 20000 })

  const results = []
  for (const tab of TABS) {
    const button = page.getByRole('button', { name: tab.label, exact: true })
    if (!(await button.count())) {
      if (tab.gated) {
        results.push({ tab: tab.key, status: 'skipped', reason: 'not exposed by the module flags' })
        continue
      }
      results.push({ tab: tab.key, status: 'failed', reason: 'sub-tab button missing' })
      continue
    }
    await button.first().click()
    try {
      await page.locator(tab.selector).first().waitFor({ timeout: 20000 })
      await page.waitForTimeout(400)
      await page.screenshot({ path: path.join(OUT, `system-${tab.key}.png`), fullPage: true })
      results.push({ tab: tab.key, status: 'ok' })
    } catch {
      await page.screenshot({ path: path.join(OUT, `system-${tab.key}-missing.png`), fullPage: true })
      results.push({ tab: tab.key, status: 'failed', reason: `selector not found: ${tab.selector}` })
    }
  }

  // Users tab and the user-details modal. The modal is where the users split
  // finishes, so it gets its own capture: opening it must stay a click on the
  // table row, and the modal must render the account summary.
  await page.goto(`${BASE}/admin?tab=users`, { waitUntil: 'domcontentloaded' })
  try {
    await page.getByRole('table').first().waitFor({ timeout: 20000 })
    await page.waitForTimeout(600)
    await page.screenshot({ path: path.join(OUT, 'users-table.png'), fullPage: true })
    results.push({ tab: 'users-table', status: 'ok' })

    const view = page.getByRole('button', { name: 'View details', exact: true }).first()
    await view.waitFor({ timeout: 15000 })
    await view.click()
    await page.locator('#user-details-title').waitFor({ timeout: 15000 })
    // A dialog that renders without its overlay rules still has a visible title,
    // which is how an unstyled modal passed this check once. Require the overlay
    // to actually cover the viewport.
    const overlay = page.locator('.modal-overlay').first()
    await overlay.waitFor({ timeout: 15000 })
    const box = await overlay.boundingBox()
    const viewport = page.viewportSize()
    if (!box || !viewport || box.width < viewport.width * 0.8 || box.height < viewport.height * 0.8) {
      throw new Error(`modal overlay does not cover the viewport: ${JSON.stringify(box)}`)
    }
    await page.waitForTimeout(600)
    await page.screenshot({ path: path.join(OUT, 'user-details.png'), fullPage: true })
    results.push({ tab: 'user-details', status: 'ok' })

    const close = page.getByRole('button', { name: 'Close', exact: true })
    if (await close.count()) await close.last().click()
    await page.locator('#user-details-title').waitFor({ state: 'detached', timeout: 10000 }).catch(() => {})
  } catch (err) {
    await page.screenshot({ path: path.join(OUT, 'users-failed.png'), fullPage: true }).catch(() => {})
    results.push({ tab: 'user-details', status: 'failed', reason: String(err).split('\n')[0] })
  }

  await browser.close()

  const captured = results.filter((r) => r.status === 'ok').length
  const summary = { base: BASE, out: OUT, results, pageErrors, captured }
  fs.writeFileSync(path.join(OUT, 'capture.json'), `${JSON.stringify(summary, null, 2)}\n`, 'utf8')
  console.log(JSON.stringify(summary, null, 2))

  const failed = results.filter((r) => r.status === 'failed')
  if (failed.length || captured === 0) process.exit(1)
}

main().catch((err) => {
  console.error(err)
  process.exit(1)
})
