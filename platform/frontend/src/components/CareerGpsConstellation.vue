<template>
  <section class="constellation" aria-labelledby="gps-constellation-title">
    <header class="constellation__head">
      <p class="constellation__eyebrow">{{ labels.eyebrow }}</p>
      <h4 id="gps-constellation-title">{{ labels.title }}</h4>
      <p class="constellation__intro">{{ labels.intro }}</p>
    </header>

    <p v-if="loading" class="constellation__state" role="status">{{ labels.loading }}</p>
    <p v-else-if="blocked" class="constellation__state" role="status">{{ labels.blocked }}</p>
    <p v-else-if="error" class="constellation__state constellation__state--error" role="alert">
      {{ error }}
    </p>

    <template v-else-if="graph">
      <div class="constellation__toolbar">
        <button
          type="button"
          class="btn btn--secondary btn--sm"
          :aria-pressed="autoRotate"
          :disabled="reducedMotion"
          @click="toggleAutoRotate"
        >
          {{ autoRotate ? labels.autoRotateOn : labels.autoRotateOff }}
        </button>
        <button type="button" class="btn btn--secondary btn--sm" @click="resetView">
          {{ labels.reset }}
        </button>
        <span class="constellation__hint">{{ labels.keyboardHint }}</span>
      </div>

      <div class="constellation__stage">
        <!-- eslint-disable-next-line vuejs-accessibility/no-static-element-interactions -- keyboard-operable 3D viewport; arrows rotate, +/- zoom, Home resets, with a list alternative below -->
        <div
          class="constellation__viewport"
          role="application"
          tabindex="0"
          :aria-label="labels.canvasLabel"
          :data-rotation="`${rotation.x.toFixed(2)},${rotation.y.toFixed(2)}`"
          :data-zoom="zoom.toFixed(2)"
          @pointerdown="onPointerDown"
          @pointermove="onPointerMove"
          @pointerup="onPointerUp"
          @pointerleave="onPointerUp"
          @keydown="onKeydown"
        >
        <svg class="constellation__svg" viewBox="0 0 720 460" aria-hidden="true">
          <line
            v-for="edge in projectedEdges"
            :key="`${edge.role_id}:${edge.competency_id}`"
            :x1="edge.x1"
            :y1="edge.y1"
            :x2="edge.x2"
            :y2="edge.y2"
            class="constellation__edge"
          />
          <circle
            v-for="node in projectedNodes"
            :key="node.id"
            :cx="node.sx"
            :cy="node.sy"
            :r="node.radius"
            :fill="node.color"
            :fill-opacity="node.opacity"
            class="constellation__node"
            :data-node-id="node.id"
            :data-territory="node.territory"
          />
          <g v-for="role in projectedRoles" :key="role.id" class="constellation__role">
            <rect
              :x="role.sx - 4"
              :y="role.sy - 4"
              width="8"
              height="8"
              :transform="`rotate(45 ${role.sx} ${role.sy})`"
              class="constellation__role-mark"
            />
            <text :x="role.sx + 8" :y="role.sy + 3" class="constellation__role-label">
              {{ role.title }}
            </text>
          </g>
        </svg>
        </div>

        <ul class="constellation__legend">
          <li v-for="item in legendItems" :key="item.key">
            <span class="constellation__swatch" :style="{ background: item.color }"></span>
            {{ item.label }}
          </li>
        </ul>
      </div>

      <dl class="constellation__stats">
        <dt>{{ labels.statsCompetencies }}</dt>
        <dd>{{ graph.summary.with_evidence }} / {{ graph.summary.competencies }}</dd>
        <dt>{{ labels.statsRoles }}</dt>
        <dd>{{ graph.summary.roles }}</dd>
        <dt>{{ labels.statsHeld }}</dt>
        <dd>{{ heldNodes.length }}</dd>
      </dl>

      <details class="constellation__list">
        <summary>{{ labels.listSummary }}</summary>
        <h5>{{ labels.rolesHeading }}</h5>
        <ul>
          <li v-for="role in graph.roles" :key="role.id">
            <strong>{{ role.title }}</strong>
            <span>
              {{ role.distance_percent === null || role.distance_percent === undefined
                ? labels.unmeasured
                : `${role.distance_percent}% ${labels.distanceSuffix}` }}
            </span>
          </li>
        </ul>
        <h5>{{ labels.heldHeading }}</h5>
        <p v-if="!heldNodes.length">{{ labels.noHeld }}</p>
        <ul v-else>
          <li v-for="node in heldNodes" :key="node.id">
            <strong>{{ node.name }}</strong>
            <span>
              {{ node.score }} &middot; {{ tierLabel(node.evidence_tier) }} &middot;
              {{ freshnessLabel(node.freshness) }}
            </span>
          </li>
        </ul>
      </details>

      <p class="constellation__disclaimer">{{ graph.disclaimer }}</p>
    </template>
  </section>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import axios from '../api/axios'

const TERRITORY_COLORS = {
  known: '#16a34a',
  adjacent: '#f59e0b',
  unknown: '#64748b',
}

const labels = {
  eyebrow: 'Career GPS constellation',
  title: '3D constellation (opt-in)',
  intro:
    'Competencies are nodes clustered by domain; roles sit near the competencies they require. Coordinates are descriptive, not a measurement.',
  loading: 'Loading the constellation...',
  blocked: 'Career GPS consent is off. Enable it in Privacy to view the constellation.',
  autoRotateOff: 'Auto-rotate off',
  autoRotateOn: 'Auto-rotate on',
  reset: 'Reset view',
  keyboardHint: 'Drag or use arrow keys to rotate, + and - to zoom.',
  canvasLabel:
    'Interactive 3D constellation of competencies and career roles. Use arrow keys to rotate and plus or minus to zoom.',
  statsCompetencies: 'Competencies with evidence',
  statsRoles: 'Roles',
  statsHeld: 'Held competencies',
  listSummary: 'Accessible list view of roles and held competencies',
  rolesHeading: 'Roles',
  heldHeading: 'Held competencies',
  noHeld: 'No competency is held yet.',
  unmeasured: 'not yet measured',
  distanceSuffix: 'to destination',
  autoRotateNote: 'Reduced motion is on, so auto-rotation stays off.',
  tierLabels: {
    unseen: 'no evidence yet',
    interest: 'interest only',
    knowledge: 'knowledge',
    practical: 'practical',
    applied: 'applied',
    operational: 'operational',
  },
  freshnessLabels: {
    unmeasured: 'not yet practised',
    current: 'current (within 30 days)',
    aging: 'aging (31-90 days)',
    stale: 'stale (over 90 days)',
  },
  legend: [
    { key: 'known', label: 'Held and repeated', color: TERRITORY_COLORS.known },
    { key: 'adjacent', label: 'Some evidence', color: TERRITORY_COLORS.adjacent },
    { key: 'unknown', label: 'No evidence yet', color: TERRITORY_COLORS.unknown },
  ],
}

const FOV = 420
const CAMERA_DISTANCE = 360
const SPREAD = 1.6

const loading = ref(true)
const blocked = ref(false)
const error = ref('')
const graph = ref(null)
const rotation = ref({ x: -0.35, y: 0.55 })
const zoom = ref(1)
const autoRotate = ref(false)
const reducedMotion = ref(false)
const drag = ref(null)
let rotateTimer = null

const legendItems = computed(() => labels.legend)

function tierLabel(tier) {
  return labels.tierLabels[tier] || labels.tierLabels.unseen
}

function freshnessLabel(band) {
  return labels.freshnessLabels[band] || labels.freshnessLabels.unmeasured
}

function rotatePoint(point) {
  const cosY = Math.cos(rotation.value.y)
  const sinY = Math.sin(rotation.value.y)
  const cosX = Math.cos(rotation.value.x)
  const sinX = Math.sin(rotation.value.x)
  const x1 = point.x * cosY + point.z * sinY
  const z1 = -point.x * sinY + point.z * cosY
  const y2 = point.y * cosX - z1 * sinX
  const z2 = point.y * sinX + z1 * cosX
  const perspective = FOV / Math.max(120, FOV + z2 + CAMERA_DISTANCE * 0.35)
  const scale = SPREAD * zoom.value * perspective
  return {
    sx: Number((360 + x1 * scale).toFixed(1)),
    sy: Number((230 + y2 * scale).toFixed(1)),
    depth: z2,
  }
}

const projectedNodes = computed(() => {
  const nodes = graph.value?.nodes || []
  return nodes
    .map((node) => {
      const projected = rotatePoint(node)
      const held = Boolean(node.held)
      return {
        ...node,
        ...projected,
        radius: held ? 4.6 : node.territory === 'adjacent' ? 3.2 : 2.2,
        opacity: held ? 1 : node.territory === 'adjacent' ? 0.8 : 0.5,
        color: TERRITORY_COLORS[node.territory] || TERRITORY_COLORS.unknown,
      }
    })
    .sort((a, b) => a.depth - b.depth)
})

const projectedRoles = computed(() => {
  const roles = graph.value?.roles || []
  return roles
    .map((role) => ({ ...role, ...rotatePoint(role) }))
    .sort((a, b) => a.depth - b.depth)
})

const projectedEdges = computed(() => {
  const nodeMap = new Map(projectedNodes.value.map((node) => [node.id, node]))
  const roleMap = new Map(projectedRoles.value.map((role) => [role.id, role]))
  return (graph.value?.edges || [])
    .map((edge) => {
      const node = nodeMap.get(edge.competency_id)
      const role = roleMap.get(edge.role_id)
      if (!node || !role) return null
      return {
        ...edge,
        x1: role.sx,
        y1: role.sy,
        x2: node.sx,
        y2: node.sy,
      }
    })
    .filter(Boolean)
})

const heldNodes = computed(() =>
  (graph.value?.nodes || []).filter((node) => node.held)
)

function resetView() {
  rotation.value = { x: -0.35, y: 0.55 }
  zoom.value = 1
}

function toggleAutoRotate() {
  if (reducedMotion.value) {
    autoRotate.value = false
    return
  }
  autoRotate.value = !autoRotate.value
  if (autoRotate.value) {
    rotateTimer = window.setInterval(() => {
      rotation.value = { x: rotation.value.x, y: rotation.value.y + 0.03 }
    }, 40)
  } else if (rotateTimer) {
    window.clearInterval(rotateTimer)
    rotateTimer = null
  }
}

function onPointerDown(event) {
  drag.value = {
    startX: event.clientX ?? 0,
    startY: event.clientY ?? 0,
    rotX: rotation.value.x,
    rotY: rotation.value.y,
  }
}

function onPointerMove(event) {
  if (!drag.value) return
  const dx = (event.clientX ?? 0) - drag.value.startX
  const dy = (event.clientY ?? 0) - drag.value.startY
  rotation.value = {
    x: drag.value.rotX + dy / 180,
    y: drag.value.rotY + dx / 180,
  }
}

function onPointerUp() {
  drag.value = null
}

function onKeydown(event) {
  const key = event.key
  if (key === 'ArrowLeft') {
    rotation.value = { x: rotation.value.x, y: rotation.value.y - 0.15 }
  } else if (key === 'ArrowRight') {
    rotation.value = { x: rotation.value.x, y: rotation.value.y + 0.15 }
  } else if (key === 'ArrowUp') {
    rotation.value = { x: Math.max(-1.5, rotation.value.x - 0.12), y: rotation.value.y }
  } else if (key === 'ArrowDown') {
    rotation.value = { x: Math.min(1.5, rotation.value.x + 0.12), y: rotation.value.y }
  } else if (key === '+' || key === '=') {
    zoom.value = Math.min(2.5, zoom.value * 1.1)
  } else if (key === '-' || key === '_') {
    zoom.value = Math.max(0.5, zoom.value / 1.1)
  } else if (key === 'Home') {
    resetView()
  } else {
    return
  }
  event.preventDefault()
}

async function load() {
  loading.value = true
  blocked.value = false
  error.value = ''
  try {
    const { data } = await axios.get('/navigation/constellation')
    graph.value = data
  } catch (err) {
    if (err.response?.status === 403) {
      blocked.value = true
    } else {
      error.value = err.response?.data?.detail || 'Could not load the constellation.'
    }
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  if (typeof window !== 'undefined' && typeof window.matchMedia === 'function') {
    reducedMotion.value = Boolean(
      window.matchMedia('(prefers-reduced-motion: reduce)').matches
    )
  }
  load()
})

onBeforeUnmount(() => {
  if (rotateTimer) {
    window.clearInterval(rotateTimer)
    rotateTimer = null
  }
})
</script>

<style scoped>
.constellation {
  border: 1px solid var(--border-color, #d1d5db);
  border-radius: 0.65rem;
  padding: 0.8rem;
  display: flex;
  flex-direction: column;
  gap: 0.55rem;
}

.constellation__eyebrow {
  margin: 0;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--text-muted, #64748b);
}

.constellation__head h4 {
  margin: 0.15rem 0;
  font-size: 1rem;
}

.constellation__intro,
.constellation__state,
.constellation__hint,
.constellation__disclaimer {
  margin: 0;
  font-size: 0.82rem;
  color: var(--text-muted, #475569);
}

.constellation__state--error {
  color: #b91c1c;
}

.constellation__toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
}

.constellation__stage {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 0.6rem;
  align-items: start;
}

.constellation__viewport {
  min-width: 0;
  touch-action: none;
  cursor: grab;
}

.constellation__viewport:focus-visible {
  outline: 2px solid var(--accent, #2563eb);
  outline-offset: 2px;
}

.constellation__svg {
  display: block;
  width: 100%;
  height: auto;
  min-height: 220px;
  border: 1px solid var(--border-color, #e2e8f0);
  border-radius: 0.5rem;
  background: #0b1420;
}

.constellation__edge {
  stroke: #94a3b8;
  stroke-opacity: 0.18;
  stroke-width: 1;
}

.constellation__role-mark {
  fill: #e2e8f0;
  stroke: #0b1420;
  stroke-width: 1;
}

.constellation__role-label {
  fill: #f8fafc;
  font-size: 9px;
  font-weight: 600;
}

.constellation__legend {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  font-size: 0.78rem;
  color: var(--text-muted, #475569);
}

.constellation__legend li {
  display: flex;
  align-items: center;
  gap: 0.35rem;
  white-space: nowrap;
}

.constellation__swatch {
  width: 0.6rem;
  height: 0.6rem;
  border-radius: 999px;
  display: inline-block;
}

.constellation__stats {
  display: grid;
  grid-template-columns: auto auto;
  justify-content: start;
  gap: 0.2rem 0.8rem;
  margin: 0;
  font-size: 0.82rem;
}

.constellation__stats dt {
  color: var(--text-muted, #64748b);
}

.constellation__stats dd {
  margin: 0;
  font-weight: 600;
}

.constellation__list {
  font-size: 0.82rem;
}

.constellation__list ul {
  margin: 0.25rem 0 0.5rem;
  padding-left: 1.1rem;
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
}

.constellation__list li {
  display: flex;
  flex-direction: column;
}

.constellation__list span {
  color: var(--text-muted, #64748b);
}
</style>
