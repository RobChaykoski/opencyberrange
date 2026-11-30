import { wikiUrl } from './wikiUrl'

// Resolve a lab's workbook field to the wiki URL the learner can open.
//
// A namespaced value (wiki/range/... or wiki/course/...) resolves on its own.
// A bare path belongs to the active course workbook, so it only resolves when
// the caller has the course wiki slug. In that case returning an empty string
// is deliberate: the UI says the workbook is only available from the course
// instead of rendering a button that silently does nothing.
export function resolveWorkbookUrl(workbook, wikiSlug) {
  if (!workbook || typeof workbook !== 'string') return ''
  if (workbook.startsWith('wiki/range/') || workbook.startsWith('wiki/course/')) {
    return wikiUrl('/' + workbook)
  }
  if (wikiSlug) {
    return wikiUrl('/wiki/course/' + wikiSlug + '/' + workbook)
  }
  return ''
}

// Sandbox flags for the framed workbook.
//
// allow-same-origin is required, not optional: without it the frame has an
// opaque origin and the browser treats its CSS, scripts, and images as
// third-party requests. The wiki authorises those with the wiki_session
// cookie, so they redirect to /login and the workbook renders unstyled with no
// images. The trade-off is that a same-origin workbook can reach the SPA's
// localStorage; the separate wiki origin (decision 0011) removes that.
export function workbookSandbox(url) {
  const base =
    'allow-scripts allow-forms allow-popups allow-popups-to-escape-sandbox allow-downloads'
  return url ? `${base} allow-same-origin` : base
}
