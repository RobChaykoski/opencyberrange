<template>
  <transition name="toast-fade">
    <div
      v-if="state.visible"
      class="toast"
      :class="`toast--${state.type}`"
      :role="state.type === 'error' ? 'alert' : 'status'"
      :aria-live="state.type === 'error' ? 'assertive' : 'polite'"
      @mouseenter="pause"
      @mouseleave="resume"
      @focusin="pause"
      @focusout="resume"
    >
      <span class="toast__message">{{ state.message }}</span>
      <button
        type="button"
        class="toast__close"
        aria-label="Dismiss notification"
        @click="dismiss"
      >
        &times;
      </button>
    </div>
  </transition>
</template>

<script>
import { reactive } from 'vue'

// Global toast channel. Messages are queued rather than overwritten: a second
// call cannot erase the first message before it is read. Errors stay until the
// user dismisses them; other messages auto-dismiss and pause on hover/focus.
const state = reactive({ message: '', type: 'success', visible: false })
const queue = []
let timer = null
let remaining = 0
let startedAt = 0

function normalizeMessage(message) {
  if (Array.isArray(message)) {
    return message.map(err => {
      const field = err.loc?.[err.loc.length - 1] || 'field'
      const msg = err.msg?.replace(/^value is not /i, 'Not ').replace(/^Value error, /i, '') || 'Invalid value'
      return `${field.charAt(0).toUpperCase() + field.slice(1)}: ${msg}`
    }).join('. ')
  }
  if (typeof message === 'object' && message !== null) {
    return message.msg || message.detail || JSON.stringify(message)
  }
  return message
}

function stopTimer() {
  if (timer) clearTimeout(timer)
  timer = null
}

function startTimer(duration) {
  stopTimer()
  remaining = duration
  if (duration <= 0) return
  startedAt = Date.now()
  timer = setTimeout(() => {
    timer = null
    dismiss()
  }, duration)
}

function showNow(item) {
  state.message = item.message
  state.type = item.type
  state.visible = true
  if (item.type === 'error') {
    stopTimer()
    remaining = 0
  } else {
    startTimer(item.duration)
  }
}

function dismiss() {
  stopTimer()
  state.visible = false
  state.message = ''
  const next = queue.shift()
  if (next) showNow(next)
}

function pause() {
  if (!timer) return
  clearTimeout(timer)
  timer = null
  remaining = Math.max(0, remaining - (Date.now() - startedAt))
}

function resume() {
  if (timer || !state.visible || state.type === 'error') return
  startTimer(Math.max(800, remaining))
}

export function showToast(message, type = 'success', duration = 4000) {
  const item = {
    message: normalizeMessage(message),
    type,
    duration: type === 'error' ? 0 : duration,
  }
  if (state.visible) {
    queue.push(item)
  } else {
    showNow(item)
  }
}

// Test helper: forget every pending or visible message.
export function clearToasts() {
  stopTimer()
  queue.length = 0
  state.visible = false
  state.message = ''
  state.type = 'success'
}

export default {
  name: 'Toast',
  setup() {
    return { state, pause, resume, dismiss }
  }
}
</script>

<style scoped>
.toast {
  position: fixed;
  bottom: 2rem;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.75rem 1rem 0.75rem 1.5rem;
  border-radius: 8px;
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--text-primary);
  background: var(--bg-tertiary);
  border: 1px solid var(--border-color);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
  z-index: 2000;
  max-width: min(90vw, 480px);
  text-align: center;
}

.toast__message {
  flex: 1;
}

.toast__close {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 1.75rem;
  min-height: 1.75rem;
  padding: 0;
  border: none;
  border-radius: 6px;
  background: transparent;
  color: inherit;
  font-size: 1.1rem;
  line-height: 1;
  cursor: pointer;
}

.toast__close:hover,
.toast__close:focus-visible {
  background: color-mix(in srgb, currentColor 14%, transparent);
}

.toast--success {
  border-color: var(--success, #10b981);
}

.toast--error {
  border-color: var(--danger, #ef4444);
  color: var(--danger, #ef4444);
}

.toast--info {
  border-color: var(--accent, #3b82f6);
}

.toast-fade-enter-active,
.toast-fade-leave-active {
  transition: opacity 0.2s ease;
}

.toast-fade-enter-from,
.toast-fade-leave-to {
  opacity: 0;
}
</style>
