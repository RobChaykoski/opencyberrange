<template>
  <div v-if="failed" class="error-boundary" role="alert">
    <div class="error-boundary__panel">
      <h1 class="error-boundary__title">Something went wrong</h1>
      <p class="error-boundary__body">
        This page hit an unexpected error. Your saved progress and evidence are
        not affected.
      </p>
      <p v-if="detail" class="error-boundary__detail">{{ detail }}</p>
      <div class="error-boundary__actions">
        <BaseButton variant="primary" @click="reload">Reload page</BaseButton>
        <BaseButton variant="secondary" @click="goHome">
          Back to dashboard
        </BaseButton>
      </div>
    </div>
  </div>
  <slot v-else />
</template>

<script setup>
import { onErrorCaptured, onMounted, onUnmounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import BaseButton from './ui/BaseButton.vue'

const router = useRouter()
const failed = ref(false)
const detail = ref('')

const capture = (error) => {
  failed.value = true
  detail.value = String(error?.message || error || '').slice(0, 300)
  console.error('UI error captured by the boundary:', error)
  // Stop the error propagating to the app-level handler and blanking the SPA.
  return false
}

onErrorCaptured(capture)

const onGlobalError = (event) => {
  if (event.detail?.error) capture(event.detail.error)
}
onMounted(() => window.addEventListener('ocr:app-error', onGlobalError))
onUnmounted(() => window.removeEventListener('ocr:app-error', onGlobalError))

const reload = () => window.location.reload()
const goHome = () => {
  failed.value = false
  detail.value = ''
  router.push('/dashboard')
}
</script>

<style scoped>
.error-boundary {
  display: flex;
  justify-content: center;
  padding: 4rem 1rem;
}
.error-boundary__panel {
  max-width: 560px;
  width: 100%;
  padding: 1.5rem;
  border: 1px solid var(--border-color);
  border-radius: 14px;
  background: var(--bg-secondary);
}
.error-boundary__title {
  margin: 0 0 0.5rem;
  font-size: 1.25rem;
  color: var(--text-primary);
}
.error-boundary__body {
  margin: 0 0 0.75rem;
  color: var(--text-secondary);
}
.error-boundary__detail {
  margin: 0 0 1rem;
  padding: 0.6rem 0.75rem;
  border-radius: 8px;
  background: var(--bg-tertiary);
  color: var(--text-muted);
  font-family: monospace;
  font-size: 0.8rem;
  overflow-wrap: anywhere;
}
.error-boundary__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}
</style>
