import { describe, expect, it } from 'vitest'
import { renderLabMarkdown, renderMarkdown } from '../markdown'

describe('markdown rendering', () => {
  it('renders invented email addresses as plain text, not mailto links', () => {
    const html = renderMarkdown('Contact it@trailline.local for help.')
    expect(html).toContain('it@trailline.local')
    expect(html).not.toContain('mailto:')
    expect(html).not.toContain('<a')
  })

  it('unwraps an explicit mailto anchor but keeps the text', () => {
    const html = renderMarkdown(
      'Email <a href="mailto:security@example.com">security@example.com</a>.',
    )
    expect(html).toContain('security@example.com')
    expect(html).not.toContain('mailto:')
    expect(html).not.toContain('<a')
  })

  it('keeps ordinary web links clickable', () => {
    const html = renderMarkdown('See [the docs](https://example.com/docs).')
    expect(html).toContain('href="https://example.com/docs"')
  })

  it('applies the same rule to lab prose', () => {
    const html = renderLabMarkdown('Report it to soc@trailline.example today.')
    expect(html).toContain('soc@trailline.example')
    expect(html).not.toContain('mailto:')
  })

  it('drops scripts, event handlers, inline styles, forms, and SVG/MathML', () => {
    const html = renderMarkdown(
      '<script>alert(1)</script>' +
        '<img src="x" onerror="alert(2)">' +
        '<div style="color:red" onclick="alert(3)">safe text</div>' +
        '<form><input value="x"><button>go</button></form>' +
        '<svg onload="alert(4)"><circle /></svg>' +
        '<math><mtext>x</mtext></math>',
    )
    expect(html).toContain('safe text')
    expect(html).not.toContain('<script')
    expect(html).not.toContain('onerror')
    expect(html).not.toContain('onclick')
    expect(html).not.toContain('style=')
    expect(html).not.toContain('<form')
    expect(html).not.toContain('<input')
    expect(html).not.toContain('<button')
    expect(html).not.toContain('<svg')
    expect(html).not.toContain('<math')
  })
})
