<template>
  <div class="attention">
    <div class="attention__head">
      <h2 class="attention__title">Needs attention</h2>
      <p class="attention__lede">
        The short list of things that usually need an administrator. Open a card
        to go straight to the relevant tab.
      </p>
    </div>

    <div class="attention__grid">
      <button
        type="button"
        class="attention__card"
        :class="{ 'attention__card--alert': pending > 0 }"
        @click="$emit('navigate', 'pending')"
      >
        <span class="attention__label">Pending approvals</span>
        <strong class="attention__value">{{ pending }}</strong>
        <span class="attention__hint">
          {{ pending ? 'Accounts waiting for a decision' : 'Nothing waiting' }}
        </span>
      </button>

      <button
        type="button"
        class="attention__card"
        :class="{ 'attention__card--warn': locked > 0 }"
        @click="$emit('navigate', 'users')"
      >
        <span class="attention__label">Locked accounts</span>
        <strong class="attention__value">{{ locked }}</strong>
        <span class="attention__hint">
          {{ locked ? 'Unlock from the user table' : 'No locked accounts' }}
        </span>
      </button>

      <button
        type="button"
        class="attention__card"
        @click="$emit('navigate', 'monitoring')"
      >
        <span class="attention__label">Active labs</span>
        <strong class="attention__value">{{ activeLabs }}</strong>
        <span class="attention__hint">Sessions and activity</span>
      </button>

      <button type="button" class="attention__card" @click="$emit('navigate', 'security')">
        <span class="attention__label">Security console</span>
        <span class="attention__hint">Events, alerts, and break-glass</span>
      </button>

      <button type="button" class="attention__card" @click="$emit('navigate', 'system')">
        <span class="attention__label">System health</span>
        <span class="attention__hint">Services, integrity, backups</span>
      </button>

      <button type="button" class="attention__card" @click="$emit('navigate', 'quality')">
        <span class="attention__label">Content quality</span>
        <span class="attention__hint">Coverage and competency evidence</span>
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  stats: {
    type: Object,
    default: () => ({}),
  },
})

defineEmits(['navigate'])

const pending = computed(() => Number(props.stats?.pending_users || 0))
const locked = computed(() => Number(props.stats?.locked_users || 0))
const activeLabs = computed(() => Number(props.stats?.active_labs || 0))
</script>

<style scoped>
.attention {
  display: grid;
  gap: 1rem;
}
.attention__head {
  display: grid;
  gap: 0.3rem;
}
.attention__title {
  margin: 0;
  font-size: 1.25rem;
  color: var(--text-primary);
}
.attention__lede {
  margin: 0;
  color: var(--text-secondary);
  font-size: 0.9rem;
  max-width: 70ch;
}
.attention__grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 0.85rem;
}
.attention__card {
  display: grid;
  gap: 0.35rem;
  align-content: start;
  padding: 1rem;
  min-height: 112px;
  text-align: left;
  border: 1px solid var(--border-color);
  border-radius: 12px;
  background: var(--bg-secondary);
  color: inherit;
  font: inherit;
  cursor: pointer;
  transition: border-color 0.15s ease, transform 0.15s ease;
}
.attention__card:hover {
  border-color: var(--accent);
  transform: translateY(-1px);
}
.attention__card--alert {
  border-color: var(--danger, #ef4444);
}
.attention__card--warn {
  border-color: var(--warning, #d97706);
}
.attention__label {
  color: var(--text-secondary);
  font-size: 0.8rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.03em;
}
.attention__value {
  color: var(--text-primary);
  font-size: 1.9rem;
  line-height: 1.1;
}
.attention__hint {
  color: var(--text-muted);
  font-size: 0.82rem;
}
</style>
