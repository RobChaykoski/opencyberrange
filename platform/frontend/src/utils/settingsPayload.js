// Build the PUT /settings/ payload from the admin settings form.
//
// Only changed, editable settings are sent. The phase settings are read-only in
// the UI and production_control rejects any payload that contains them, so
// including them unchanged would make every batch save fail with 403.
export const PHASE_LOCKED_SETTING_KEYS = ['deployment_mode', 'data_collection_mode']

export function buildSettingsPayload(allSettings, edits, hiddenKeys = []) {
  const hidden = hiddenKeys instanceof Set ? hiddenKeys : new Set(hiddenKeys || [])
  const payload = {}
  for (const [key, item] of Object.entries(allSettings || {})) {
    if (hidden.has(key) || PHASE_LOCKED_SETTING_KEYS.includes(key)) continue
    const saved = String(item?.value ?? '')
    const current = edits?.[key]
    if (current === undefined || current === null) continue
    const next = String(current)
    if (next === saved || next === '••••••••') continue
    payload[key] = next
  }
  return payload
}
