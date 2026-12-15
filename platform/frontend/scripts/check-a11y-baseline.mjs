#!/usr/bin/env node
/**
 * Baseline gate for the accessibility lint backlog.
 *
 * The component library predates eslint-plugin-vuejs-accessibility; four rule
 * families are kept at "warn" so the existing clickable divs and unassociated
 * labels do not block unrelated work. This gate fails CI when the total or any
 * single file grows beyond the recorded baseline, so new violations cannot slip
 * in. Rules outside the backlog are errors and fail `npm run lint` directly.
 *
 * Usage:
 *   node scripts/check-a11y-baseline.mjs
 *   node scripts/check-a11y-baseline.mjs --update
 */
import { execFileSync } from 'node:child_process'
import { existsSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname, join, relative } from 'node:path'
import { fileURLToPath } from 'node:url'

const HERE = dirname(fileURLToPath(import.meta.url))
const ROOT = dirname(HERE)
const BASELINE = join(HERE, 'a11y-baseline.json')
const PREFIX = 'vuejs-accessibility/'

const raw = execFileSync(
  process.execPath,
  [join(ROOT, 'node_modules', 'eslint', 'bin', 'eslint.js'), 'src', '--format', 'json'],
  { cwd: ROOT, encoding: 'utf8', maxBuffer: 256 * 1024 * 1024 }
)

const results = JSON.parse(raw)
const files = {}
let total = 0
for (const result of results) {
  const count = (result.messages || []).filter(
    (message) => message.ruleId && message.ruleId.startsWith(PREFIX)
  ).length
  if (!count) continue
  const name = relative(ROOT, result.filePath).split('\\').join('/')
  files[name] = count
  total += count
}

const current = { total, files }

if (process.argv.includes('--update')) {
  writeFileSync(BASELINE, `${JSON.stringify(current, null, 2)}\n`, 'utf8')
  console.log(`Wrote ${BASELINE}: ${total} a11y finding(s) across ${Object.keys(files).length} file(s).`)
  process.exit(0)
}

if (!existsSync(BASELINE)) {
  console.error(`Missing ${BASELINE}. Run: node scripts/check-a11y-baseline.mjs --update`)
  process.exit(1)
}

const baseline = JSON.parse(readFileSync(BASELINE, 'utf8'))
const growth = []
for (const [file, count] of Object.entries(files)) {
  const allowed = baseline.files?.[file] || 0
  if (count > allowed) growth.push(`${file}: ${count} > ${allowed}`)
}
for (const [file, allowed] of Object.entries(baseline.files || {})) {
  const count = files[file] || 0
  if (count < allowed) {
    console.log(`  decreased: ${file}: ${count} (baseline ${allowed}) - lower it with --update`)
  }
}

if (total > (baseline.total || 0) || growth.length) {
  console.error('Accessibility lint baseline failed:')
  console.error(`  total: ${total} (baseline ${baseline.total || 0})`)
  for (const line of growth) console.error(`  - ${line}`)
  console.error('Fix the new finding (keyboard handler/role on the element, or label the control).')
  process.exit(1)
}

console.log(
  `Accessibility lint baseline passed: ${total} finding(s) across ${Object.keys(files).length} file(s).`
)
