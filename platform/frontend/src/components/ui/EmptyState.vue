<script setup>
// Shared empty state. The rule sets it replaces were copy-pasted across views
// and panels, often twice inside one file where only the last copy won. Each
// variant below is one of the rendered values found in those files, so a
// converted call site looks the same:
//   compact  2rem / 0.9rem   panel default
//   tight    2rem / 0.85rem  admin and instructor lists
//   default  3rem            page-level, inherited size
//   page     3rem / 0.95rem  course list
//   large    4rem 2rem / 1.1rem, secondary text
//   inline   0.5rem 0 / 0.85rem, for a line inside a table or form
//   error    2rem / 0.9rem, danger colour
// layout="stacked" adds the flex column used by the icon-and-copy states.
defineProps({
  as: { type: String, default: 'div' },
  variant: {
    type: String,
    default: 'compact',
    validator: (value) =>
      ['compact', 'tight', 'default', 'page', 'large', 'inline', 'error', 'card', 'card-page'].includes(
        value
      ),
  },
  layout: {
    type: String,
    default: 'inline',
    validator: (value) => ['inline', 'stacked'].includes(value),
  },
  spaceParagraphs: { type: Boolean, default: false },
  role: { type: String, default: '' },
})
</script>

<template>
  <component
    :is="as"
    class="empty-state"
    :class="[
      `empty-state--${variant}`,
      { 'empty-state--stacked': layout === 'stacked', 'empty-state--spaced': spaceParagraphs },
    ]"
    :role="role || undefined"
  >
    <slot name="icon" />
    <p v-if="$slots.title" class="empty-state__title"><slot name="title" /></p>
    <p v-if="$slots.hint" class="empty-state__hint"><slot name="hint" /></p>
    <slot />
    <div v-if="$slots.actions" class="empty-state__actions">
      <slot name="actions" />
    </div>
  </component>
</template>

<style scoped>
.empty-state {
  text-align: center;
  color: var(--text-muted);
}
.empty-state--compact {
  padding: 2rem;
  font-size: 0.9rem;
}
.empty-state--tight {
  padding: 2rem;
  font-size: 0.85rem;
}
.empty-state--default {
  padding: 3rem;
}
.empty-state--page {
  padding: 3rem;
  font-size: 0.95rem;
}
.empty-state--large {
  padding: 4rem 2rem;
  font-size: 1.1rem;
  color: var(--text-secondary);
}
.empty-state--inline {
  padding: 0.5rem 0;
  font-size: 0.85rem;
}
.empty-state--error {
  padding: 2rem;
  font-size: 0.9rem;
  color: var(--danger);
}
.empty-state--stacked {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.3rem;
}
/* Icon-and-copy cards: the trophy wall, competitions and the dashboard. */
.empty-state--card,
.empty-state--card-page {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.3rem;
  color: var(--text-secondary);
}
.empty-state--card {
  padding: 1.5rem 1rem;
  --empty-icon-size: 34px;
  --empty-title-size: 0.86rem;
}
.empty-state--card-page {
  padding: 3rem 1rem;
  --empty-icon-size: 36px;
  --empty-title-size: 0.9rem;
}
:slotted(.empty-state__icon) {
  width: var(--empty-icon-size, 34px);
  height: var(--empty-icon-size, 34px);
  margin-bottom: 0.35rem;
  color: var(--text-muted);
}
.empty-state__title {
  margin: 0;
  color: var(--text-primary);
  font-size: var(--empty-title-size, 0.86rem);
  font-weight: 600;
}
.empty-state__hint {
  margin: 0;
  color: var(--text-muted);
  font-size: 0.74rem;
}
.empty-state__actions {
  display: flex;
  justify-content: center;
  gap: 0.5rem;
  margin-top: 0.75rem;
}
.empty-state--spaced :slotted(p) {
  margin-bottom: 0.5rem;
}
</style>
