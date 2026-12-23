/**
 * Ask for the compliance reason before a report or data export.
 *
 * The backend records the reason in the audit log. Callers should stop when
 * this returns null so an export cannot be produced without a purpose.
 */
import { promptAction } from '../composables/useConfirm'

export async function requireExportReason(
  promptText = 'Why is this report being exported?',
  minimumLength = 5
) {
  const entered = await promptAction({
    title: 'Export reason required',
    message: `${promptText} This is recorded in the audit log.`,
    textLabel: 'Reason for export',
    placeholder: 'Explain why this export is needed',
    confirmLabel: 'Continue',
    minLength: minimumLength,
  })
  const reason = (entered || '').trim()
  return reason.length >= minimumLength ? reason : null
}
