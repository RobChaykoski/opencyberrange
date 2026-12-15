<template>
  <div class="panel">
    <h2 class="panel-title">Pending Approvals</h2>
    <EmptyState v-if="users.length === 0" layout="stacked">
      <template #icon>
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="empty-icon">
          <polyline points="20 6 9 17 4 12"/>
        </svg>
      </template>
      <p><strong>You’re all caught up</strong></p>
      <p>No registrations are waiting for approval.</p>
    </EmptyState>
    <div v-else class="pending-list">
      <div v-for="user in users" :key="user.id" class="pending-item">
        <div class="pending-info">
          <p class="pending-name"><PrivacyText :value="user.username" /></p>
          <p class="pending-details"><PrivacyText :value="user.email" type="email" /></p>
        </div>
        <div class="pending-actions">
          <BaseButton variant="success" size="md" @click="$emit('approve', user.id)">Approve</BaseButton>
          <BaseButton variant="danger" size="md" @click="$emit('reject', user.id)">Reject</BaseButton>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
// Pending Approvals tab, extracted from Admin.vue as the proof-of-approach
// for decomposing the admin panel into per-tab components. The pattern:
// the parent keeps ownership of data and mutations (users list, approve and
// reject handlers), the tab receives data via props and asks for actions via
// emits, and cross-cutting helpers (privacy reveal) come from components.
import PrivacyText from './PrivacyText.vue'
import BaseButton from './ui/BaseButton.vue'
import EmptyState from './ui/EmptyState.vue'

defineProps({
  users: { type: Array, required: true }
})

defineEmits(['approve', 'reject'])
</script>

<style scoped>
/* Copied from Admin.vue's scoped styles: parent scoped CSS does not reach a
   child component's inner elements. A shared admin stylesheet is the planned
   follow-up once more tabs are extracted. */
.panel {
  background: var(--bg-secondary);
  border-radius: 12px;
  padding: 1rem;
  border: 1px solid var(--border-color);
}

.panel-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.empty-icon {
  width: 48px;
  height: 48px;
  margin-bottom: 1rem;
  opacity: 0.5;
}

.pending-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  margin-top: 1rem;
}

.pending-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem;
  background: var(--bg-tertiary);
  border-radius: 8px;
}

.pending-name {
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 0.25rem 0;
}

.pending-details {
  font-size: 0.8125rem;
  color: var(--text-muted);
  margin: 0;
}

.pending-actions {
  display: flex;
  gap: 0.5rem;
}

.btn--success {
  background: var(--success);
  color: white;
}

.btn--success:hover {
  background: #16a34a;
}

.btn--danger {
  background: var(--danger);
  color: white;
}

.btn--danger:hover {
  background: #dc2626;
}

.btn--sm {
  padding: 0.375rem 0.75rem;
  font-size: 0.8125rem;
}

@media (max-width: 768px) {
  .pending-item {
    flex-direction: column;
    gap: 1rem;
    align-items: flex-start;
  }

  .pending-actions {
    width: 100%;
  }

  .pending-actions .btn {
    flex: 1;
  }
}
</style>
