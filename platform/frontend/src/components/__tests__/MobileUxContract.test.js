import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { describe, expect, it } from 'vitest'

const SRC = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..')
const REPO = path.resolve(SRC, '..', '..', '..')

function read(rel) {
  return fs.readFileSync(path.join(SRC, rel), 'utf8')
}

function repoRead(rel) {
  return fs.readFileSync(path.join(REPO, rel), 'utf8')
}

describe('mobile UX contract', () => {
  it('keeps the RangeBox phone workspace touch-friendly and scroll-safe', () => {
    const source = read('components/RangeBox.vue')
    expect(source).toContain('@media (max-width: 768px)')
    expect(source).toContain('.rangebox__flag-input')
    expect(source).toContain('font-size: 16px')
    expect(source).toContain('min-height: 44px')
    expect(source).toContain('env(safe-area-inset-bottom)')
    expect(source).toContain('overflow-x: auto')
    expect(source).not.toContain('Desktop recommended')
  })

  it('presents RangeBox on phones as a usable workspace, not a dead end', () => {
    const view = read('views/RangeBoxView.vue')
    const home = read('views/RangeBoxHome.vue')
    expect(view).toContain('Open phone workspace')
    expect(view).toContain('RangeBox on your phone')
    expect(view).not.toContain('unreliable')
    expect(home).toContain('Open phone workspace')
    expect(home).toContain('RangeBox phone workspace')
  })

  it('uses a single mobile navigation shell with safe-area and touch sizing', () => {
    const app = read('App.vue')
    const tabbar = read('components/MobileTabBar.vue')
    const sidebar = read('components/AppSidebar.vue')
    expect(app).toContain('overflow-x: clip')
    expect(app).toContain('env(safe-area-inset-top)')
    expect(app).toContain('font-size: 16px')
    expect(app).toContain('flex-wrap: nowrap;')
    expect(app).toContain('overflow-x: auto;')
    expect(tabbar).toContain('min-height: 52px')
    expect(tabbar).toContain('env(safe-area-inset-bottom)')
    expect(sidebar).toContain('height: 100dvh')
    expect(sidebar).toContain('min-height: 48px')
  })

  it('keeps workbook and manual pages readable without horizontal page scroll', () => {
    for (const rel of ['Workbook/stylesheets/extra.css', 'Manual-Lite/stylesheets/extra.css']) {
      const css = repoRead(rel)
      expect(css).toContain('overflow-x: auto')
      expect(css).toContain('max-width: 100%')
      expect(css).toContain('font-size: 16px')
    }
  })
})
