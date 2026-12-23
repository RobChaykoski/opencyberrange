import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { describe, expect, it } from 'vitest'

const SRC = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..')

function vueFiles(dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const full = path.join(dir, entry.name)
    if (entry.isDirectory()) return vueFiles(full)
    return entry.name.endsWith('.vue') ? [full] : []
  })
}

describe('v-modal-dialog bindings', () => {
  it('always receives a handler reference, never an inline state assignment', () => {
    const bad = []
    for (const file of vueFiles(SRC)) {
      const source = fs.readFileSync(file, 'utf8')
      for (const match of source.matchAll(/v-modal-dialog="([^"]*)"/g)) {
        if (!/^[A-Za-z_$][\w$]*$/.test(match[1].trim())) {
          bad.push(`${path.relative(SRC, file)}: ${match[0]}`)
        }
      }
    }
    expect(bad).toEqual([])
  })
})
