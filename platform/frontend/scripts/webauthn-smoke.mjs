/**
 * End-to-end passkey smoke test.
 *
 * Runs against a deployed instance through an SSH tunnel so the browser origin
 * is https://localhost:<port>, which is a valid WebAuthn relying party. A
 * virtual authenticator is installed over CDP, so no hardware key is needed.
 *
 * Required:
 *   UI_BASE_URL          e.g. https://localhost:8443
 *   UI_SMOKE_USERNAME    a password account with no second factor
 *   UI_SMOKE_PASSWORD
 *
 * Optional:
 *   UI_ARTIFACT_DIR      screenshot directory (default ui-smoke-artifacts)
 */
import fs from 'node:fs'
import path from 'node:path'
import { chromium } from 'playwright'

const BASE = (process.env.UI_BASE_URL || '').replace(/\/$/, '')
const USERNAME = process.env.UI_SMOKE_USERNAME || ''
const PASSWORD = process.env.UI_SMOKE_PASSWORD || ''
const OUT = process.env.UI_ARTIFACT_DIR || 'ui-smoke-artifacts'

if (!BASE || !USERNAME || !PASSWORD) {
  console.log('passkey smoke skipped: UI_BASE_URL, UI_SMOKE_USERNAME, and UI_SMOKE_PASSWORD are required.')
  process.exit(0)
}

fs.mkdirSync(OUT, { recursive: true })

const browser = await chromium.launch()
const context = await browser.newContext({ ignoreHTTPSErrors: true })
const page = await context.newPage()
const cdp = await context.newCDPSession(page)
await cdp.send('WebAuthn.enable')
const { authenticatorId } = await cdp.send('WebAuthn.addVirtualAuthenticator', {
  options: {
    protocol: 'ctap2',
    transport: 'internal',
    hasResidentKey: true,
    hasUserVerification: true,
    isUserVerified: true,
    automaticPresenceSimulation: true,
  },
})

const step = async (name, fn) => {
  process.stdout.write(`- ${name} ... `)
  await fn()
  console.log('ok')
}

try {
  await step('password sign-in', async () => {
    await page.goto(`${BASE}/login`, { waitUntil: 'domcontentloaded' })
    await page.fill('#username', USERNAME)
    await page.fill('#password', PASSWORD)
    await page.click('button.login-button')
    await page.waitForURL(/\/(dashboard|discover|profile|admin)/, { timeout: 30000 })
  })

  await step('open Profile security', async () => {
    await page.goto(`${BASE}/profile?tab=security`, { waitUntil: 'domcontentloaded' })
    await page.getByRole('button', { name: 'Add a passkey' }).waitFor({ timeout: 20000 })
  })

  await step('register a passkey', async () => {
    await page.getByRole('button', { name: 'Add a passkey' }).click()
    await page.getByText('Added', { exact: false }).first().waitFor({ timeout: 20000 })
    await page.screenshot({ path: path.join(OUT, 'passkey-registered.png'), fullPage: true })
  })

  await step('clear the local session', async () => {
    await page.evaluate(() => {
      localStorage.clear()
      sessionStorage.clear()
    })
    await page.goto(`${BASE}/login`, { waitUntil: 'domcontentloaded' })
  })

  await step('sign in with the passkey', async () => {
    await page.getByRole('button', { name: 'Sign in with a passkey' }).waitFor({ timeout: 20000 })
    await page.fill('#username', USERNAME)
    await page.getByRole('button', { name: 'Sign in with a passkey' }).click()
    await page.waitForURL(/\/(dashboard|discover|profile|admin)/, { timeout: 30000 })
  })

  await step('session is authenticated', async () => {
    const token = await page.evaluate(() => localStorage.getItem('token'))
    if (!token) throw new Error('no access token after passkey sign-in')
    await page.screenshot({ path: path.join(OUT, 'passkey-signed-in.png'), fullPage: true })
  })

  const credentials = await cdp.send('WebAuthn.getCredentials', { authenticatorId })
  console.log(`credentials on the virtual authenticator: ${credentials.credentials.length}`)
  console.log('PASS: passkey registration and sign-in')
} catch (error) {
  await page.screenshot({ path: path.join(OUT, 'passkey-failure.png'), fullPage: true }).catch(() => {})
  console.error(`\nFAIL: ${error.message}`)
  process.exitCode = 1
} finally {
  await browser.close()
}
