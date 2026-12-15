<script setup>
import { computed } from 'vue'

// Shared inline alert. Errors announce assertively (role="alert") so a failed
// action is read even when focus stays on the button; everything else is a
// polite status. The close button is inside the alert so keyboard users do not
// have to leave the message to dismiss it.
const props = defineProps({
  variant: {
    type: String,
    default: 'error',
    validator: (value) => ['error', 'success', 'warning', 'info'].includes(value),
  },
  dismissible: { type: Boolean, default: false },
  dismissLabel: { type: String, default: 'Dismiss' },
})

const emit = defineEmits(['dismiss'])

const role = computed(() => (props.variant === 'error' ? 'alert' : 'status'))
const closeGlyph = '\u00d7'
</script>

<template>
  <div class="alert" :class="`alert--${variant}`" :role="role">
    <div class="alert__body">
      <slot />
    </div>
    <button
      v-if="dismissible"
      type="button"
      class="alert__close"
      :aria-label="dismissLabel"
      @click="emit('dismiss')"
    >
      <span aria-hidden="true">{{ closeGlyph }}</span>
    </button>
  </div>
</template>

<style scoped>
.alert {
  display: flex;
  align-items: flex-start;
  gap: 0.5rem;
  padding: 0.5rem 0.65rem;
  border: 1px solid transparent;
  border-radius: 6px;
  font-size: 0.82rem;
}
.alert__body {
  flex: 1;
  min-width: 0;
}
.alert--error {
  color: var(--danger);
  background: var(--danger-bg);
  border-color: var(--danger);
}
.alert--success {
  color: var(--success);
  background: var(--success-bg);
  border-color: var(--success);
}
.alert--warning {
  color: var(--warning-text);
  background: var(--warning-bg);
  border-color: var(--warning);
}
.alert--info {
  color: var(--accent-text);
  background: var(--accent-bg);
  border-color: var(--accent);
}
.alert__close {
  flex: none;
  min-width: 24px;
  min-height: 24px;
  padding: 0 0.25rem;
  border: none;
  border-radius: 4px;
  background: transparent;
  color: inherit;
  font-size: 1rem;
  line-height: 1;
  cursor: pointer;
}
.alert__close:hover {
  background: rgba(148, 163, 184, 0.15);
}
</style>
