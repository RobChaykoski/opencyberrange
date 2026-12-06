<template>
  <section
    v-if="identity"
    class="instance-card"
    :class="`instance-card--${mode}`"
    aria-labelledby="instance-card-title"
  >
    <div class="instance-card__head">
      <div>
        <h3 id="instance-card-title" class="section-title">This instance</h3>
        <p class="instance-card__summary">{{ summary }}</p>
      </div>
      <button
        type="button"
        class="btn btn--secondary btn--sm"
        :disabled="loading"
        @click="$emit('refresh')"
      >
        {{ loading ? 'Checking...' : 'Refresh' }}
      </button>
    </div>

    <dl class="instance-card__grid">
      <div class="instance-card__row">
        <dt>Instance</dt>
        <dd>{{ nodeLabel }}</dd>
      </div>
      <div class="instance-card__row">
        <dt>Environment</dt>
        <dd>{{ environmentLabel }}</dd>
      </div>
      <div class="instance-card__row">
        <dt>Mode</dt>
        <dd>
          <span class="instance-card__badge" :class="`instance-card__badge--${mode}`">
            {{ modeLabel }}
          </span>
        </dd>
      </div>
      <div class="instance-card__row">
        <dt>Release</dt>
        <dd>{{ identity.release || 'Unknown' }}</dd>
      </div>
      <div class="instance-card__row">
        <dt>Recorded by</dt>
        <dd>{{ sourceLabel }}</dd>
      </div>
      <div v-if="failoverAt" class="instance-card__row">
        <dt>Failover since</dt>
        <dd>{{ failoverAt }}</dd>
      </div>
    </dl>

    <p v-if="identity.note" class="instance-card__note">{{ identity.note }}</p>
    <p v-if="identity.detail" class="instance-card__detail">{{ identity.detail }}</p>
    <p v-if="!haAvailable" class="instance-card__hint">
      The optional HA collector has not written a replication snapshot on this
      host, so only the local identity is shown.
    </p>
  </section>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  identity: { type: Object, default: null },
  haAvailable: { type: Boolean, default: false },
  loading: { type: Boolean, default: false },
})

defineEmits(['refresh'])

const mode = computed(() => {
  const value = props.identity?.mode
  return ['primary', 'standby', 'failover'].includes(value) ? value : 'unknown'
})

const modeLabel = computed(() => {
  if (mode.value === 'primary') return 'Primary'
  if (mode.value === 'standby') return 'Standby'
  if (mode.value === 'failover') return 'Failover'
  return 'Not recorded'
})

const nodeLabel = computed(() => props.identity?.node || 'Not recorded')

const environmentLabel = computed(() => {
  const value = props.identity?.environment
  if (!value) return 'Unknown'
  return value.charAt(0).toUpperCase() + value.slice(1)
})

const sourceLabel = computed(() => {
  const value = props.identity?.source
  if (value === 'file') return 'Identity file'
  if (value === 'environment') return 'Environment variables'
  if (value === 'hostname') return 'Inferred from hostname'
  return 'No record'
})

const failoverAt = computed(() => props.identity?.promoted_at || '')

const summary = computed(() => {
  if (mode.value === 'failover') {
    return 'This is the failover instance. It is serving traffic in place of the primary.'
  }
  if (mode.value === 'standby') return 'This instance is a standby and is not serving traffic.'
  if (mode.value === 'primary') {
    if (props.identity?.recorded === false) {
      return 'This is the serving instance. Its identity is inferred; record it so a failover is unmistakable.'
    }
    return 'This is the primary instance for this environment.'
  }
  return 'This host has no recorded deployment identity.'
})
</script>

<style scoped>
.instance-card {
  margin-bottom: 1.25rem;
  padding: 1rem 1.25rem;
  border: 1px solid var(--border-color, #334155);
  border-left: 4px solid var(--text-secondary, #94a3b8);
  border-radius: 0.5rem;
  background: var(--bg-secondary, #1e293b);
}

.instance-card--primary {
  border-left-color: var(--success);
}

.instance-card--standby {
  border-left-color: var(--accent-text, #60a5fa);
}

.instance-card--failover {
  border-left-color: var(--danger);
  background: var(--danger-bg, rgba(239, 68, 68, 0.1));
}

.instance-card--unknown {
  border-left-color: var(--warning);
}

.instance-card__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 0.75rem;
}

.instance-card__summary {
  margin: 0.25rem 0 0;
  color: var(--text-secondary, #94a3b8);
  font-size: 0.875rem;
}

.instance-card__grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 0.65rem 1.25rem;
  margin: 0;
}

.instance-card__row {
  display: flex;
  flex-direction: column;
  gap: 0.15rem;
}

.instance-card__row dt {
  color: var(--text-secondary, #94a3b8);
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.instance-card__row dd {
  margin: 0;
  color: var(--text-primary, #e2e8f0);
  font-size: 0.875rem;
}

.instance-card__badge {
  display: inline-block;
  padding: 0.1rem 0.5rem;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 700;
  border: 1px solid currentColor;
}

.instance-card__badge--primary {
  color: var(--success);
}

.instance-card__badge--standby {
  color: var(--accent-text, #60a5fa);
}

.instance-card__badge--failover {
  color: var(--danger);
}

.instance-card__badge--unknown {
  color: var(--warning);
}

.instance-card__note,
.instance-card__detail,
.instance-card__hint {
  margin: 0.75rem 0 0;
  color: var(--text-secondary, #94a3b8);
  font-size: 0.8125rem;
}

.instance-card--failover .instance-card__detail {
  color: var(--danger);
  font-weight: 600;
}
</style>
