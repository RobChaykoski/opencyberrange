<script setup>
import { computed, ref } from 'vue'

// Shared button. It reuses the global .btn scale in App.vue so a converted
// button keeps the same padding and colour as its neighbours, and adds the
// three things every call site was re-implementing: an explicit type (so a
// button inside a form does not submit by accident), a 24px minimum target,
// and an aria-busy state while a request is in flight.
const props = defineProps({
  variant: { type: String, default: '' },
  size: { type: String, default: '' },
  type: { type: String, default: 'button' },
  disabled: { type: Boolean, default: false },
  loading: { type: Boolean, default: false },
  block: { type: Boolean, default: false },
  ariaLabel: { type: String, default: '' },
})

defineEmits(['click'])

// Callers that move focus programmatically (ConfirmDialog focuses its cancel
// button on open) hold a ref to the component, so expose the DOM focus call.
const el = ref(null)
defineExpose({ focus: () => el.value?.focus() })

const classes = computed(() => [
  props.variant ? `btn--${props.variant}` : '',
  props.size ? `btn--${props.size}` : '',
  { 'btn--block': props.block },
])
</script>

<template>
  <button
    ref="el"
    :type="type"
    class="btn"
    :class="classes"
    :disabled="disabled || loading"
    :aria-busy="loading || undefined"
    :aria-label="ariaLabel || undefined"
    @click="$emit('click', $event)"
  >
    <slot />
  </button>
</template>

<style scoped>
/* WCAG 2.5.8 asks for a 24x24 pointer target. The smallest global size
   (btn--xs) is under that, so the floor lives here rather than in padding. */
.btn {
  min-height: 24px;
  min-width: 24px;
}
.btn--block {
  width: 100%;
}
</style>
