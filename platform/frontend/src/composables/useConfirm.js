import { reactive } from 'vue'

/**
 * One application-wide confirmation/prompt dialog.
 *
 * Native window.confirm()/prompt() block the whole page and cannot show the
 * object being acted on, danger styling, or labelled validation. Callers wait
 * on these promises instead; ConfirmHost renders ConfirmDialog in App.vue.
 */

const DEFAULTS = {
  open: false,
  title: 'Confirm action',
  message: '',
  confirmLabel: 'Confirm',
  cancelLabel: 'Cancel',
  danger: false,
  requireText: '',
  textLabel: 'Enter a value',
  prompt: false,
  placeholder: '',
  minLength: 0,
  helpText: '',
  initialValue: '',
}

export const dialogState = reactive({ ...DEFAULTS })

let pending = null

function openDialog(options, prompt) {
  const normalized = typeof options === 'string' ? { message: options } : (options || {})
  if (pending) {
    const previous = pending
    pending = null
    previous.resolve(previous.prompt ? null : false)
  }
  Object.assign(dialogState, DEFAULTS, normalized, { prompt, open: true })
  if (prompt && dialogState.minLength > 1 && !normalized.helpText) {
    dialogState.helpText = `At least ${dialogState.minLength} characters.`
  }
  return new Promise((resolve) => {
    pending = { resolve, prompt }
  })
}

export function confirmAction(options) {
  return openDialog(options, false)
}

export function promptAction(options) {
  return openDialog(options, true)
}

export function resolveDialog(value) {
  const current = pending
  pending = null
  dialogState.open = false
  if (current) current.resolve(value)
}

export function cancelDialog() {
  resolveDialog(dialogState.prompt ? null : false)
}

export function useConfirm() {
  return { confirm: confirmAction, prompt: promptAction }
}
