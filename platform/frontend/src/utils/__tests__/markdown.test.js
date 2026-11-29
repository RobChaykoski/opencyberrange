import { describe, expect, it } from 'vitest'
import { renderLabMarkdown, renderMarkdown } from '../markdown'

describe('markdown rendering', () => {
  it('renders invented email addresses as plain text, not mailto links', () => {
    const html = renderMarkdown('Contact it@financecorp.local for help.')
    expect(html).toContain('it@financecorp.local')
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
    const html = renderLabMarkdown('Report it to soc@northwind.example today.')
    expect(html).toContain('soc@northwind.example')
    expect(html).not.toContain('mailto:')
  })
})
