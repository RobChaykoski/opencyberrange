<template>
  <teleport to="body">
    <transition name="confirm-fade">
      <div v-if="open" class="confirm" @click.self="cancel" @keydown.esc="cancel">
        <div
          class="confirm__card"
          role="dialog"
          aria-modal="true"
          :aria-labelledby="titleId"
          :aria-describedby="messageId"
        >
          <h2 :id="titleId" class="confirm__title">{{ title }}</h2>
          <p :id="messageId" class="confirm__message">{{ message }}</p>
          <label v-if="requireText" class="confirm__field">
            <span class="confirm__field-label">{{ textLabel }}</span>
            <input
              ref="textInput"
              v-model="typed"
              class="confirm__input"
              type="text"
              autocomplete="off"
              autocapitalize="off"
              spellcheck="false"
              :aria-describedby="messageId"
            />
          </label>
          <div class="confirm__actions">
            <button ref="cancelButton" type="button" class="btn btn--secondary" @click="cancel">
              {{ cancelLabel }}
            </button>
            <button
              type="button"
              class="btn"
              :class="danger ? 'btn--danger' : 'btn--primary'"
              :disabled="busy || !canConfirm"
              @click="$emit('confirm')"
            >
              {{ busy ? busyLabel : confirmLabel }}
            </button>
          </div>
        </div>
      </div>
    </transition>
  </teleport>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  title: { type: String, default: 'Are you sure?' },
  message: { type: String, default: '' },
  confirmLabel: { type: String, default: 'Confirm' },
  cancelLabel: { type: String, default: 'Cancel' },
  busyLabel: { type: String, default: 'Working...' },
  busy: { type: Boolean, default: false },
  danger: { type: Boolean, default: false },
  // When set, the operator must type this exact value before confirming. Use it
  // for an irreversible action where a stray click must not be enough.
  requireText: { type: String, default: '' },
  textLabel: { type: String, default: 'Type to confirm' },
})
const emit = defineEmits(['confirm', 'cancel'])

const cancelButton = ref(null)
const textInput = ref(null)
const typed = ref('')
const titleId = `confirm-title-${Math.random().toString(36).slice(2, 9)}`
const messageId = `confirm-message-${Math.random().toString(36).slice(2, 9)}`

const canConfirm = computed(
  () => !props.requireText || typed.value.trim() === props.requireText,
)

function onKeydown(event) {
  if (event.key === 'Escape' && props.open && !props.busy) {
    event.preventDefault()
    cancel()
  }
}

function cancel() {
  if (props.busy) return
  emit('cancel')
}

watch(
  () => props.open,
  async (value) => {
    typed.value = ''
    if (value) {
      document.addEventListener('keydown', onKeydown)
      await nextTick()
      if (props.requireText) textInput.value?.focus()
      else cancelButton.value?.focus()
    } else {
      document.removeEventListener('keydown', onKeydown)
    }
  },
  { immediate: true },
)

onBeforeUnmount(() => document.removeEventListener('keydown', onKeydown))
</script>

<style scoped>
.confirm {
  position: fixed;
  inset: 0;
  z-index: 1200;
  display: grid;
  place-items: center;
  padding: 1.25rem;
  background: rgba(2, 6, 23, 0.62);
}
.confirm__card {
  width: min(440px, 100%);
  padding: 1.1rem 1.2rem;
  border-radius: 0.7rem;
  border: 1px solid var(--border-color);
  background: var(--bg-secondary);
  color: var(--text-primary);
  box-shadow: 0 24px 60px rgba(2, 6, 23, 0.45);
}
.confirm__title {
  margin: 0 0 0.4rem;
  font-size: 1.05rem;
}
.confirm__message {
  margin: 0 0 1rem;
  color: var(--text-secondary);
  font-size: 0.9rem;
  line-height: 1.5;
}
.confirm__field {
  display: block;
  margin: 0 0 1rem;
}
.confirm__field-label {
  display: block;
  margin-bottom: 0.35rem;
  color: var(--text-secondary);
  font-size: 0.8rem;
  font-weight: 600;
}
.confirm__input {
  width: 100%;
  box-sizing: border-box;
  padding: 0.45rem 0.6rem;
  border-radius: 6px;
  border: 1px solid var(--border-color);
  background: var(--bg-primary);
  color: var(--text-primary);
  font-size: 0.875rem;
}
.confirm__input:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 1px;
}
.confirm__actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.5rem;
}
.confirm-fade-enter-active,
.confirm-fade-leave-active {
  transition: opacity 120ms ease;
}
.confirm-fade-enter-from,
.confirm-fade-leave-to {
  opacity: 0;
}
</style>
