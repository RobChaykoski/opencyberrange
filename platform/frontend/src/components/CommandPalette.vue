<template>
  <div
    v-if="open"
    class="cmdk"
    role="dialog"
    aria-modal="true"
    aria-label="Search pages"
    @click.self="close"
  >
    <div class="cmdk__panel">
      <label class="cmdk__label" for="cmdk-input">Search pages</label>
      <input
        id="cmdk-input"
        ref="input"
        v-model="query"
        class="cmdk__input"
        type="search"
        autocomplete="off"
        placeholder="Search pages and settings..."
        @keydown.down.prevent="move(1)"
        @keydown.up.prevent="move(-1)"
        @keydown.enter.prevent="choose"
        @keydown.esc.prevent="close"
      />
      <ul class="cmdk__list" role="listbox" aria-labelledby="cmdk-input">
        <li
          v-for="(item, index) in filtered"
          :key="item.path"
          role="option"
          tabindex="-1"
          :aria-selected="index === active"
          class="cmdk__item"
          :class="{ 'cmdk__item--active': index === active }"
          @mouseenter="active = index"
          @focus="active = index"
          @click="go(item)"
        >
          <span class="cmdk__item-label">{{ item.label }}</span>
          <span class="cmdk__item-group">{{ item.group }}</span>
        </li>
        <li v-if="!filtered.length" class="cmdk__empty">No pages match that search.</li>
      </ul>
      <p class="cmdk__hint">Enter to open · Esc to close · Ctrl+K anywhere</p>
    </div>
  </div>
</template>

<script setup>
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'

const ALL = ['student', 'instructor', 'admin', 'institution_admin', 'privacy_officer', 'auditor']

const PAGES = [
  { label: 'Dashboard', path: '/dashboard', group: 'Workspace', roles: ALL },
  { label: 'Exercises', path: '/exercises', group: 'Learn', roles: ALL },
  { label: 'Discover', path: '/discover', group: 'Learn', roles: ALL },
  { label: 'RangeBox', path: '/rangebox', group: 'Workspace', roles: ALL },
  { label: 'Journey & mission', path: '/journey', group: 'Your progress', roles: ALL },
  { label: 'Profile', path: '/profile', group: 'Your progress', roles: ALL },
  { label: 'Security and MFA', path: '/profile?tab=security', group: 'Profile', roles: ALL },
  { label: 'Evidence notebook', path: '/my-evidence', group: 'Your progress', roles: ALL },
  { label: 'Reports and analytics', path: '/reports', group: 'Teaching', roles: ['instructor', 'admin'] },
  { label: 'Evidence review', path: '/evidence-review', group: 'Teaching', roles: ['instructor', 'admin'] },
  { label: 'Surveys', path: '/surveys', group: 'Teaching', roles: ['instructor', 'admin'] },
  { label: 'Admin: users', path: '/admin?tab=users', group: 'Administration', roles: ['admin'] },
  { label: 'Admin: courses', path: '/admin?tab=courses', group: 'Administration', roles: ['admin'] },
  { label: 'Admin: exercises', path: '/admin?tab=exercises', group: 'Administration', roles: ['admin'] },
  { label: 'Admin: system health', path: '/admin?tab=system', group: 'Administration', roles: ['admin'] },
  { label: 'Admin: platform settings', path: '/admin?tab=settings', group: 'Administration', roles: ['admin'] },
  { label: 'Admin: monitoring', path: '/admin?tab=monitoring', group: 'Administration', roles: ['admin'] },
]

const router = useRouter()
const open = ref(false)
const query = ref('')
const active = ref(0)
const input = ref(null)
const role = ref('student')

try {
  role.value = JSON.parse(localStorage.getItem('user') || '{}').role || 'student'
} catch {}

const filtered = computed(() => {
  const term = query.value.trim().toLowerCase()
  return PAGES.filter((item) => {
    if (!item.roles.includes(role.value)) return false
    if (!term) return true
    return `${item.label} ${item.group}`.toLowerCase().includes(term)
  })
})

const show = () => {
  open.value = true
  query.value = ''
  active.value = 0
  nextTick(() => input.value?.focus())
}
const close = () => {
  open.value = false
}
const move = (delta) => {
  const count = filtered.value.length
  if (!count) return
  active.value = (active.value + delta + count) % count
}
const choose = () => {
  const item = filtered.value[active.value]
  if (item) go(item)
}
const go = (item) => {
  close()
  router.push(item.path)
}

watch(query, () => {
  active.value = 0
})

const onKeydown = (event) => {
  if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
    event.preventDefault()
    if (open.value) close()
    else show()
  } else if (event.key === 'Escape' && open.value) {
    close()
  }
}

onMounted(() => {
  window.addEventListener('keydown', onKeydown)
  window.addEventListener('ocr:command-palette', show)
})
onUnmounted(() => {
  window.removeEventListener('keydown', onKeydown)
  window.removeEventListener('ocr:command-palette', show)
})
</script>

<style scoped>
.cmdk {
  position: fixed;
  inset: 0;
  z-index: 3000;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding: 12vh 1rem 1rem;
  background: rgba(2, 6, 23, 0.55);
}
.cmdk__panel {
  width: min(640px, 100%);
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 14px;
  box-shadow: 0 24px 64px rgba(0, 0, 0, 0.35);
  padding: 0.85rem;
}
.cmdk__label {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
}
.cmdk__input {
  width: 100%;
  padding: 0.75rem 0.9rem;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  background: var(--bg-primary);
  color: var(--text-primary);
  font-size: 1rem;
}
.cmdk__list {
  list-style: none;
  margin: 0.6rem 0 0;
  padding: 0;
  max-height: min(50vh, 420px);
  overflow-y: auto;
}
.cmdk__item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 0.6rem 0.75rem;
  border-radius: 8px;
  cursor: pointer;
  color: var(--text-primary);
  font-size: 0.9rem;
}
.cmdk__item--active {
  background: var(--accent-bg);
}
.cmdk__item-group {
  color: var(--text-muted);
  font-size: 0.75rem;
}
.cmdk__empty {
  padding: 0.75rem;
  color: var(--text-secondary);
  font-size: 0.9rem;
}
.cmdk__hint {
  margin: 0.6rem 0 0;
  color: var(--text-muted);
  font-size: 0.75rem;
  text-align: center;
}
</style>
