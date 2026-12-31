<template>
  <section v-if="visible" class="first-win" aria-labelledby="first-win-title">
    <div class="first-win__body">
      <p class="first-win__eyebrow">First flag saved</p>
      <h2 id="first-win-title" class="first-win__title">You finished your first exercise</h2>
      <p class="first-win__lede">
        Your completion is recorded. Your analyst finding and workbook evidence live in
        your evidence record, and your Cyber DNA has started to form.
      </p>
    </div>
    <div class="first-win__actions">
      <router-link v-if="nextLink" :to="nextLink" class="btn btn--primary btn--sm">
        {{ nextLabel }}
      </router-link>
      <router-link
        to="/my-evidence"
        class="btn btn--sm"
        :class="nextLink ? 'btn--secondary' : 'btn--primary'"
      >
        Open evidence record
      </router-link>
      <router-link to="/profile?tab=skill-tree" class="btn btn--secondary btn--sm">
        See Cyber DNA
      </router-link>
      <button type="button" class="first-win__dismiss" @click="$emit('dismiss')">
        Hide this
      </button>
    </div>
  </section>
</template>

<script setup>
defineProps({
  visible: { type: Boolean, default: true },
  nextLink: { type: [String, Object], default: '' },
  nextLabel: { type: String, default: 'Next exercise' },
})
defineEmits(['dismiss'])
</script>

<style scoped>
.first-win {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.85rem 1.25rem;
  flex-wrap: wrap;
  margin: 1.25rem 0;
  padding: 1rem 1.15rem;
  border: 1px solid var(--border-color);
  border-left: 3px solid var(--success);
  border-radius: 12px;
  background: var(--bg-secondary);
}

.first-win__body {
  min-width: 0;
  flex: 1 1 320px;
}

.first-win__eyebrow {
  margin: 0 0 0.2rem;
  color: var(--success-text, var(--success));
  font-size: 0.66rem;
  font-weight: 800;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.first-win__title {
  margin: 0;
  color: var(--text-primary);
  font-size: 1rem;
  font-weight: 700;
}

.first-win__lede {
  margin: 0.25rem 0 0;
  color: var(--text-secondary);
  font-size: 0.8rem;
  line-height: 1.5;
}

.first-win__actions {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.first-win__dismiss {
  display: inline-flex;
  align-items: center;
  min-height: 32px;
  padding: 0.25rem 0.5rem;
  border: 0;
  border-radius: 6px;
  background: transparent;
  color: var(--text-secondary);
  font: inherit;
  font-size: 0.75rem;
  font-weight: 600;
  cursor: pointer;
}

.first-win__dismiss:hover {
  color: var(--text-primary);
  background: var(--hover-bg);
}

.first-win__dismiss:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}
</style>
