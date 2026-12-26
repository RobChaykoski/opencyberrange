<template>
  <div class="route-loading" role="status" aria-live="polite" :aria-label="loadingLabel">
    <span class="route-loading__spinner" aria-hidden="true"></span>
    <span class="route-loading__bar" aria-hidden="true"></span>
    <span class="route-loading__bar route-loading__bar--short" aria-hidden="true"></span>
  </div>
</template>

<script setup>
const loadingLabel = 'Loading page'
</script>

<style scoped>
.route-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.65rem;
  padding: 3rem 1rem;
  color: var(--text-secondary);
}

.route-loading__spinner {
  width: 28px;
  height: 28px;
  border: 3px solid var(--border-color);
  border-top-color: var(--accent);
  border-radius: 50%;
  animation: route-spin 0.9s linear infinite;
}

.route-loading__bar {
  width: min(280px, 70vw);
  height: 10px;
  border-radius: 999px;
  background: var(--bg-tertiary);
  animation: route-pulse 1.4s ease-in-out infinite;
}

.route-loading__bar--short {
  width: min(190px, 48vw);
  animation-delay: 0.2s;
}

@keyframes route-spin {
  to {
    transform: rotate(360deg);
  }
}

@keyframes route-pulse {
  0%,
  100% {
    opacity: 0.55;
  }
  50% {
    opacity: 1;
  }
}

@media (prefers-reduced-motion: reduce) {
  .route-loading__spinner,
  .route-loading__bar {
    animation: none;
  }
}
</style>
