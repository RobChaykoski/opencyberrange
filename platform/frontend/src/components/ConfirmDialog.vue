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
          v-modal-dialog="cancel"
        >
          <h2 :id="titleId" class="confirm__title">{{ title }}</h2>
          <p :id="messageId" class="confirm__message">{{ message }}</p>
          <label v-if="requireText || prompt" class="confirm__field">
            <span class="confirm__field-label">{{ textLabel }}</span>
            <input
              v-model="typed"
              class="confirm__input"
              type="text"
              autocomplete="off"
              autocapitalize="off"
              spellcheck="false"
              data-autofocus
              :placeholder="placeholder"
              :aria-describedby="messageId"
            />
          </label>
          <p v-if="prompt && minLength > 1" class="confirm__help">
            {{ helpText }}
          </p>
          <div class="confirm__actions">
            <BaseButton variant="secondary" @click="cancel">
              {{ cancelLabel }}
            </BaseButton>
            <BaseButton
              :variant="danger ? 'danger' : 'primary'"
              :disabled="busy || !canConfirm"
              @click="confirm"
            >
              {{ busy ? busyLabel : confirmLabel }}
            </BaseButton>
          </div>
        </div>
      </div>
    </transition>
  </teleport>
</template>

<script setup>
import { computed, ref, watch } from 'vue'

import BaseButton from './ui/BaseButton.vue'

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
  // Free-text prompt mode: collect a value such as an audit reason.
  prompt: { type: Boolean, default: false },
  placeholder: { type: String, default: '' },
  minLength: { type: Number, default: 0 },
  helpText: { type: String, default: '' },
  initialValue: { type: String, default: '' },
})
const emit = defineEmits(['confirm', 'cancel'])

const typed = ref('')
const titleId = `confirm-title-${Math.random().toString(36).slice(2, 9)}`
const messageId = `confirm-message-${Math.random().toString(36).slice(2, 9)}`

const canConfirm = computed(() => {
  if (props.requireText) return typed.value.trim() === props.requireText
  if (props.prompt) return typed.value.trim().length >= props.minLength
  return true
})

function confirm() {
  if (props.busy || !canConfirm.value) return
  emit('confirm', props.prompt ? typed.value.trim() : undefined)
}

function cancel() {
  if (props.busy) return
  emit('cancel')
}

watch(
  () => props.open,
  (value) => {
    typed.value = value && props.prompt ? props.initialValue : ''
  },
)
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
.confirm__help {
  margin: -0.65rem 0 0.85rem;
  color: var(--text-muted);
  font-size: 0.78rem;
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
