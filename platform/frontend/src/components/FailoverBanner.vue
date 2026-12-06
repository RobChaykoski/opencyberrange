<template>
  <div v-if="identity && identity.failover" class="failover-banner" role="alert">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
      <path d="M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0Z" />
      <line x1="12" y1="9" x2="12" y2="13" />
      <line x1="12" y1="17" x2="12.01" y2="17" />
    </svg>
    <span class="failover-banner__text">
      <strong>Failover instance.</strong>
      This {{ identity.node || 'host' }} instance is serving in place of
      {{ identity.expected_primary || identity.promoted_from || 'the primary' }}.
      Data written here should be reconciled before the primary returns.
    </span>
    <router-link to="/admin?tab=system" class="failover-banner__link">
      View instance status
    </router-link>
  </div>
</template>

<script setup>
defineProps({
  identity: { type: Object, default: null },
})
</script>

<style scoped>
.failover-banner {
  display: flex;
  align-items: center;
  gap: 0.65rem;
  margin: 0;
  padding: 0.6rem 1.25rem;
  background: var(--danger, #ef4444);
  color: #fff;
  font-size: 0.8125rem;
  line-height: 1.4;
}

.failover-banner svg {
  width: 20px;
  height: 20px;
  flex-shrink: 0;
}

.failover-banner__text {
  flex: 1;
}

.failover-banner__link {
  flex-shrink: 0;
  color: #fff;
  font-weight: 700;
  text-decoration: underline;
  white-space: nowrap;
}

.failover-banner__link:focus-visible {
  outline: 2px solid #fff;
  outline-offset: 2px;
}

@media (max-width: 640px) {
  .failover-banner {
    flex-wrap: wrap;
  }

  .failover-banner__link {
    width: 100%;
  }
}
</style>
