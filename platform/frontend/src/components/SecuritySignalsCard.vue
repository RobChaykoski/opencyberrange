<template>
  <section class="signals" aria-labelledby="security-signals-title">
    <div class="signals__head">
      <div>
        <h3 id="security-signals-title" class="signals__title">Security signals</h3>
        <p class="signals__intro">
          Control effectiveness, not availability. MFA counts cover the last
          24 hours; the process counters say how long they have been running.
        </p>
      </div>
      <button
        type="button"
        class="btn btn--secondary btn--sm"
        :disabled="loading"
        @click="load"
      >
        {{ loading ? 'Reading...' : 'Refresh' }}
      </button>
    </div>

    <p v-if="error" class="signals__error" role="status">{{ error }}</p>

    <div v-if="data" class="signals__grid">
      <article class="signal">
        <p class="signal__label">Failed MFA per 1,000 sign-ins</p>
        <p class="signal__value" :class="mfaClass">{{ data.mfa.failed_per_1000 }}</p>
        <p class="signal__note">
          {{ data.mfa.failed }} failed of {{ data.mfa.sign_ins }} sign-in{{ data.mfa.sign_ins === 1 ? '' : 's' }}
          in {{ data.mfa.window_hours }} h
        </p>
      </article>

      <article class="signal">
        <p class="signal__label">Revocation check p95</p>
        <p class="signal__value" :class="revocationClass">{{ data.revocation.p95_ms }} ms</p>
        <p class="signal__note">
          p50 {{ data.revocation.p50_ms }} ms over {{ data.revocation.samples }} check{{ data.revocation.samples === 1 ? '' : 's' }};
          {{ data.revocation.unavailable }} unavailable
        </p>
      </article>

      <article class="signal">
        <p class="signal__label">Wiki auth subrequests</p>
        <p class="signal__value">{{ data.wiki_auth.per_minute }}<span class="signal__unit">/min</span></p>
        <p class="signal__note">
          Cache misses and expiries in the last {{ data.wiki_auth.window_minutes }} min.
          A flat line while learners read means the cache is absorbing the load.
        </p>
      </article>

      <article class="signal">
        <p class="signal__label">Pool saturation events</p>
        <p class="signal__value" :class="poolClass">{{ data.pool.saturated_since_start }}</p>
        <p class="signal__note">
          Since the backend started. Each one was answered 503 with a retry
          hint, not a 500.
        </p>
      </article>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'

import axios from '../api/axios'

const data = ref(null)
const loading = ref(false)
const error = ref('')

const mfaClass = computed(() => (data.value?.mfa.failed_per_1000 > 50 ? 'signal__value--warn' : ''))
const revocationClass = computed(() => (data.value?.revocation.p95_ms > 250 ? 'signal__value--warn' : ''))
const poolClass = computed(() => (data.value?.pool.saturated_since_start > 0 ? 'signal__value--warn' : ''))

async function load() {
  loading.value = true
  error.value = ''
  try {
    const { data: payload } = await axios.get('/admin/system/security-metrics')
    data.value = payload
  } catch (e) {
    error.value = e.response?.data?.detail || 'Could not read the security signals.'
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.signals {
  margin: 1rem 0 1.25rem;
  padding: 1rem 1.1rem;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  background: var(--bg-secondary);
}
.signals__head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
  flex-wrap: wrap;
}
.signals__title {
  margin: 0 0 0.25rem;
  font-size: 1rem;
  color: var(--text-primary);
}
.signals__intro {
  margin: 0;
  max-width: 60ch;
  font-size: 0.8125rem;
  line-height: 1.5;
  color: var(--text-muted);
}
.signals__error {
  margin: 0.75rem 0 0;
  color: var(--danger);
  font-size: 0.8125rem;
}
.signals__grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 0.75rem;
  margin-top: 0.9rem;
}
.signal {
  padding: 0.75rem 0.85rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-tertiary);
}
.signal__label {
  margin: 0 0 0.35rem;
  font-size: 0.6875rem;
  font-weight: 600;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  color: var(--text-muted);
}
.signal__value {
  margin: 0 0 0.3rem;
  font-size: 1.5rem;
  font-weight: 600;
  color: var(--text-primary);
}
.signal__value--warn {
  color: var(--warning);
}
.signal__unit {
  margin-left: 0.15rem;
  font-size: 0.8125rem;
  font-weight: 500;
  color: var(--text-muted);
}
.signal__note {
  margin: 0;
  font-size: 0.75rem;
  line-height: 1.45;
  color: var(--text-muted);
}
</style>
