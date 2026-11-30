import { describe, expect, it } from 'vitest'

import { resolveWorkbookUrl, workbookSandbox } from '../workbook'

describe('workbookSandbox', () => {
  it('allows same-origin so the wiki cookie reaches CSS, scripts, and images', () => {
    // Without allow-same-origin the frame is an opaque origin; its subresources
    // are third-party, the wiki cookie is withheld, and every asset redirects
    // to /login. The workbook then renders unstyled with broken images.
    const sandbox = workbookSandbox('https://ctfd.swocts.com/wiki/range/linpt/ch/page/')
    expect(sandbox).toContain('allow-same-origin')
  })

  it('keeps scripts and forms enabled for the workbook', () => {
    const sandbox = workbookSandbox('https://ctfd.swocts.com/wiki/range/linpt/ch/page/')
    expect(sandbox).toContain('allow-scripts')
    expect(sandbox).toContain('allow-forms')
  })

  it('does not grant same-origin when no workbook is framed', () => {
    expect(workbookSandbox('')).not.toContain('allow-same-origin')
  })
})

describe('resolveWorkbookUrl', () => {
  it('keeps the trailing slash so relative assets resolve inside the chapter', () => {
    const url = resolveWorkbookUrl(
      'wiki/range/linpt/CH_LIN01_Linux_Service_Enumeration/03_Service_Interaction/',
    )
    expect(url.endsWith('/03_Service_Interaction/')).toBe(true)
  })

  it('returns an empty string for a bare path without a course context', () => {
    expect(resolveWorkbookUrl('CH_LIN01/page/')).toBe('')
  })
})
