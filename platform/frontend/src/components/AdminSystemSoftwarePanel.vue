<template>
          <div class="panel-header">
            <h3 class="section-title">Software integrity</h3>
            <button
              @click="fetchSoftwareIntegrity"
              :disabled="softwareIntegrityLoading"
              class="btn btn--secondary btn--sm"
            >
              {{ softwareIntegrityLoading ? 'Verifying...' : 'Verify now' }}
            </button>
          </div>
          <p class="section-desc">
            Compares the lab content mounted on this server with the hashes
            recorded in the supply-chain lock at build time. A mismatch means
            the deployed exercises are not the reviewed release.
          </p>
          <p v-if="softwareIntegrityLoading && !softwareIntegrity" class="empty-state">
            Verifying the deployed lab content...
          </p>
          <p v-else-if="softwareIntegrityError" class="error-message">{{ softwareIntegrityError }}</p>
          <div v-else-if="softwareIntegrity">
            <div
              class="integrity-banner"
              :class="softwareIntegrity.ok ? 'integrity-banner--ok' : 'integrity-banner--bad'"
            >
              <strong>{{ softwareIntegrity.ok ? 'Verified' : 'Mismatch found' }}</strong>
              <span>
                {{ softwareIntegrity.checked }} of {{ softwareIntegrity.expected }} labs
                checked against release {{ softwareIntegrity.release }}.
              </span>
            </div>

            <dl class="integrity-meta">
              <div>
                <dt>Build revision</dt>
                <dd><code>{{ softwareIntegrity.build?.revision || 'unknown' }}</code></dd>
              </div>
              <div>
                <dt>Running image</dt>
                <dd><code>{{ softwareIntegrity.build?.image_id || 'unknown' }}</code></dd>
              </div>
              <div>
                <dt>Image digest</dt>
                <dd><code>{{ integrityDigest }}</code></dd>
              </div>
              <div>
                <dt>Checked</dt>
                <dd>{{ softwareIntegrity.checked_at }}</dd>
              </div>
            </dl>

            <table v-if="integrityIssues.length" class="integrity-table">
              <thead>
                <tr><th scope="col">Lab</th><th scope="col">Problem</th></tr>
              </thead>
              <tbody>
                <tr v-for="row in integrityIssues" :key="`${row.slug}-${row.reason}`">
                  <td><code>{{ row.slug }}</code></td>
                  <td>{{ row.reason }}</td>
                </tr>
              </tbody>
            </table>
            <p v-else class="section-desc">
              Every mounted lab matches the release manifest. Dependency
              packages are covered by the build-time supply-chain check.
            </p>
          </div>
          <p v-else class="empty-state">
            Run a verification to compare this deployment with the release manifest.
          </p>
</template>

<script setup>
// Software integrity: compares the mounted lab content with the hashes recorded
// in the supply-chain lock at build time. Self-contained: it fetches when the
// sub-tab mounts, so the parent only decides when to show it.
import { computed, onMounted, ref } from 'vue'

import axios from '../api/axios'

const softwareIntegrity = ref(null)
const softwareIntegrityLoading = ref(false)
const softwareIntegrityError = ref('')

const integrityDigest = computed(() => {
  const digests = softwareIntegrity.value?.build?.digests
  return Array.isArray(digests) && digests.length ? digests[0] : 'not reported'
})

const integrityIssues = computed(() => {
  const data = softwareIntegrity.value
  if (!data) return []
  return [
    ...(data.mismatched || []).map((row) => ({
      slug: row.slug,
      reason: 'content hash does not match the release manifest',
    })),
    ...(data.missing || []).map((slug) => ({
      slug,
      reason: 'lab is in the release manifest but missing from this server',
    })),
    ...(data.extra || []).map((slug) => ({
      slug,
      reason: 'lab is on this server but not in the release manifest',
    })),
    ...(data.unreadable || []).map((row) => ({
      slug: row.slug,
      reason: `file could not be read by the backend user: ${row.reason}`,
    })),
  ]
})

async function fetchSoftwareIntegrity() {
  softwareIntegrityLoading.value = true
  softwareIntegrityError.value = ''
  try {
    const { data } = await axios.get('/admin/system/software-integrity')
    softwareIntegrity.value = data
  } catch (e) {
    softwareIntegrityError.value =
      e.response?.data?.detail || 'Could not verify the deployed software.'
  } finally {
    softwareIntegrityLoading.value = false
  }
}

onMounted(fetchSoftwareIntegrity)
</script>

<style scoped>
/* Vue drops a whitespace-only text node that spans a newline, so the banner
   rendered "Verified223 of 223 labs". Keep the gap in CSS, not in the markup. */
.integrity-banner strong {
  margin-right: 0.4ch;
}
.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}
.section-title {
  font-size: 1rem;
  font-weight: 600;
  color: var(--text-secondary);
  margin: 0 0 1rem 0;
}
/* Buttons */
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  padding: 0.625rem 1rem;
  font-size: 0.875rem;
  font-weight: 500;
  border-radius: 6px;
  border: none;
  cursor: pointer;
  transition: all 0.2s ease;
}
.btn--secondary {
  background: var(--bg-tertiary);
  color: var(--text-primary);
}
.btn--secondary:hover {
  background: var(--nav-label);
}
.btn--sm {
  padding: 0.375rem 0.75rem;
  font-size: 0.8125rem;
}
.btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
/* Empty State */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 3rem;
  color: var(--text-muted);
}
.empty-state {
  text-align: center;
  padding: 3rem;
  color: var(--text-muted);
}
.empty-state {
  color: var(--text-muted);
  text-align: center;
  padding: 2rem;
  font-size: 0.9rem;
}
.integrity-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.8125rem;
}
.integrity-table th,
.integrity-table td {
  text-align: left;
  padding: 0.5rem 0.75rem;
  border-bottom: 1px solid var(--border-color);
  color: var(--text-secondary);
}
.integrity-table th {
  font-size: 0.7rem;
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--text-muted);
  background: var(--bg-primary);
}
.integrity-table tbody tr:last-child td {
  border-bottom: none;
}
.section-desc {
  font-size: 0.8125rem;
  color: var(--text-muted);
  margin-bottom: 1.25rem;
  line-height: 1.5;
}
</style>
