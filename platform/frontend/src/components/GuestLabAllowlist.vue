<template>
  <div class="guest-allowlist">
    <div class="guest-allowlist__toolbar">
      <input
        v-model="query"
        type="search"
        class="form-input form-input--sm guest-allowlist__search"
        placeholder="Search labs by name, slug, or category"
        aria-label="Search labs for the guest allowlist"
      />
      <span class="guest-allowlist__count">{{ selected.length }} selected</span>
      <button
        v-if="selected.length"
        type="button"
        class="btn btn--secondary btn--sm"
        @click="clearAll"
      >
        Clear
      </button>
    </div>

    <div class="guest-allowlist__actions">
      <button
        type="button"
        class="btn btn--secondary btn--sm"
        :disabled="!filtered.length"
        @click="selectFiltered"
      >
        Select all shown
      </button>
      <span class="guest-allowlist__hint">
        Only checked labs can be launched by guests while guest access is enabled.
      </span>
    </div>

    <p v-if="!filtered.length" class="guest-allowlist__empty">
      No labs match this search.
    </p>
    <ul v-else class="guest-allowlist__list">
      <li v-for="lab in filtered" :key="lab.slug">
        <label class="guest-allowlist__item" :for="`guest-allowed-${lab.slug}`">
          <input
            :id="`guest-allowed-${lab.slug}`"
            type="checkbox"
            :checked="selectedSet.has(lab.slug)"
            :aria-label="`Allow guest access to ${lab.name}`"
            @change="toggle(lab.slug)"
          />
          <span class="guest-allowlist__name">{{ lab.name }}</span>
          <code class="guest-allowlist__slug">{{ lab.slug }}</code>
          <span v-if="lab.category" class="guest-allowlist__category">{{ lab.category }}</span>
          <span v-if="!lab.isActive" class="guest-allowlist__inactive">inactive</span>
        </label>
      </li>
    </ul>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  modelValue: { type: String, default: '' },
  labs: { type: Array, default: () => [] },
})

const emit = defineEmits(['update:modelValue'])

const query = ref('')

function parseSlugs(value) {
  const seen = new Set()
  const out = []
  for (const part of String(value || '')
    .replace(/\r/g, '\n')
    .replace(/,/g, '\n')
    .split('\n')) {
    const slug = part.trim().toLowerCase()
    if (slug && !seen.has(slug)) {
      seen.add(slug)
      out.push(slug)
    }
  }
  return out
}

const selected = computed(() => parseSlugs(props.modelValue))
const selectedSet = computed(() => new Set(selected.value))

const options = computed(() =>
  (props.labs || [])
    .filter((lab) => lab && lab.slug)
    .map((lab) => ({
      slug: String(lab.slug).toLowerCase(),
      name: lab.name || lab.title || lab.slug,
      category: lab.category || '',
      isActive: lab.is_active !== false,
    }))
    .sort(
      (a, b) =>
        a.category.localeCompare(b.category) ||
        a.name.localeCompare(b.name),
    ),
)

const filtered = computed(() => {
  const q = query.value.trim().toLowerCase()
  if (!q) return options.value
  return options.value.filter((lab) =>
    `${lab.name} ${lab.slug} ${lab.category}`.toLowerCase().includes(q),
  )
})

function write(slugs) {
  emit('update:modelValue', slugs.join(', '))
}

function toggle(slug) {
  const next = new Set(selectedSet.value)
  if (next.has(slug)) next.delete(slug)
  else next.add(slug)
  write([...next].sort())
}

function selectFiltered() {
  const next = new Set(selectedSet.value)
  for (const lab of filtered.value) next.add(lab.slug)
  write([...next].sort())
}

function clearAll() {
  write([])
}
</script>

<style scoped>
.guest-allowlist {
  width: 100%;
  max-width: 720px;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.guest-allowlist__toolbar {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.guest-allowlist__search {
  flex: 1 1 260px;
  min-width: 0;
}

.guest-allowlist__count {
  font-size: 0.85rem;
  color: var(--text-muted, #64748b);
  white-space: nowrap;
}

.guest-allowlist__actions {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.guest-allowlist__hint {
  font-size: 0.8rem;
  color: var(--text-muted, #64748b);
}

.guest-allowlist__list {
  list-style: none;
  margin: 0;
  padding: 0.25rem;
  max-height: 320px;
  overflow-y: auto;
  border: 1px solid var(--border-color, #d1d5db);
  border-radius: 0.5rem;
  background: var(--surface-color, #fff);
}

.guest-allowlist__item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.4rem 0.5rem;
  border-radius: 0.35rem;
  cursor: pointer;
  flex-wrap: wrap;
}

.guest-allowlist__item:hover {
  background: var(--surface-hover, #f1f5f9);
}

.guest-allowlist__name {
  font-weight: 500;
}

.guest-allowlist__slug {
  font-size: 0.78rem;
  color: var(--text-muted, #64748b);
}

.guest-allowlist__category,
.guest-allowlist__inactive {
  margin-left: auto;
  font-size: 0.75rem;
  padding: 0.1rem 0.4rem;
  border-radius: 999px;
  background: var(--surface-subtle, #e2e8f0);
  color: var(--text-muted, #475569);
}

.guest-allowlist__inactive {
  margin-left: 0;
  background: #fee2e2;
  color: #991b1b;
}

.guest-allowlist__empty {
  margin: 0;
  font-size: 0.85rem;
  color: var(--text-muted, #64748b);
}
</style>
