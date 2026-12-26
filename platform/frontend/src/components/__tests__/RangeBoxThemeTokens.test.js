import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { describe, expect, it } from 'vitest'

const SRC = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..')
const RANGEBOX = path.join(SRC, 'components', 'RangeBox.vue')

function styleBlock(source) {
  const match = source.match(/<style[^>]*>([\s\S]*?)<\/style>/)
  return match ? match[1] : ''
}

describe('RangeBox theme tokens', () => {
  it('uses theme CSS variables instead of hardcoded colours', () => {
    const style = styleBlock(fs.readFileSync(RANGEBOX, 'utf8'))

    // The VNC viewport and Kasm iframe stay black in every theme: that is the
    // desktop canvas letterbox, not a themed surface.
    const canvasOnly = style.replace(
      /(\.rangebox__viewport\s*\{[^}]*?background:\s*)#000(;)/,
      '$1var(--rangebox-canvas)$2',
    ).replace(
      /(\.rangebox__kasm\s*\{[^}]*?background:\s*)#000(;)/,
      '$1var(--rangebox-canvas)$2',
    )

    const hardcoded = canvasOnly
      .split('\n')
      .map((line, index) => ({ line: line.trim(), number: index + 1 }))
      .filter(({ line }) => /#[0-9a-fA-F]{3,8}\b|\brgba?\(|\bhsla?\(/.test(line))

    expect(hardcoded).toEqual([])
  })

  it('keeps the VNC canvas black in every theme', () => {
    const style = styleBlock(fs.readFileSync(RANGEBOX, 'utf8'))
    const blackBackgrounds = style.match(/background:\s*#000\s*;/g) || []
    expect(blackBackgrounds.length).toBe(2)
  })
})
