<template>
  <section class="gps-charts" aria-labelledby="gps-charts-title">
    <header class="gps-charts__head">
      <p class="gps-charts__eyebrow">Career GPS charts</p>
      <h3 id="gps-charts-title">Your position, route, and transfer</h3>
      <p class="gps-charts__intro">
        These charts read the navigation contract. Unmeasured destinations stay
        labelled as unmeasured, never as a zero-length bar.
      </p>
    </header>

    <p v-if="loading" class="gps-charts__state">Loading your navigation map…</p>
    <p v-else-if="blocked" class="gps-charts__state" role="status">
      Career GPS consent is off. Enable it in Privacy to use your evidence in
      these charts.
    </p>
    <p v-else-if="error" class="gps-charts__state gps-charts__state--error" role="alert">
      {{ error }}
    </p>

    <template v-else-if="position">
      <div class="gps-charts__grid">
        <article class="gps-card" aria-labelledby="gps-position-chart-title">
          <h4 id="gps-position-chart-title">Position map</h4>
          <p class="gps-card__lede">
            {{ position.evidence_total }} evidence point(s) ·
            {{ position.held_count }} held ·
            <template v-if="position.anchor_role">
              anchor: {{ position.anchor_role.title }}
            </template>
            <template v-else>no anchor role yet</template>
          </p>
          <EChart
            :option="positionOption"
            height="220px"
            aria-label="Territory counts: known, adjacent, and unknown competencies"
          />
          <ul v-if="position.held.length" class="gps-card__list">
            <li v-for="item in position.held" :key="item.id">
              <strong>{{ item.name }}</strong>
              <span>{{ item.score }} · {{ item.evidence }} evidence</span>
            </li>
          </ul>
          <p v-else class="gps-card__empty">
            No competency is held yet. Complete an exercise to place the first point.
          </p>
        </article>

        <article class="gps-card" aria-labelledby="gps-route-chart-title">
          <h4 id="gps-route-chart-title">Route chart</h4>
          <div class="gps-card__controls">
            <label for="gps-route-destination">
              Destination
              <select id="gps-route-destination" v-model="selectedRole" class="form-input form-input--sm">
                <option v-for="role in destinations" :key="role.role_id" :value="role.role_id">
                  {{ role.title }}
                </option>
              </select>
            </label>
            <label for="gps-route-pace">
              Weekly pace
              <select id="gps-route-pace" v-model="pace" class="form-input form-input--sm">
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
                <option value="intense">Intense</option>
              </select>
            </label>
          </div>
          <p v-if="routeLoading" class="gps-charts__state">Loading route…</p>
          <p v-else-if="routeError" class="gps-charts__state gps-charts__state--error" role="alert">
            {{ routeError }}
          </p>
          <template v-else-if="route">
            <p class="gps-card__lede">
              <template v-if="route.duration.weeks">
                {{ route.duration.weeks }} week(s)
                ({{ route.duration.weeks_min }}–{{ route.duration.weeks_max }}),
                {{ route.duration.weekly_hours }} h/week · curriculum estimate
              </template>
              <template v-else>No gaps — this destination has no open steps.</template>
            </p>
            <EChart
              v-if="route.steps.length"
              :option="routeOption"
              height="220px"
              aria-label="Estimated minutes for each gap in the route"
            />
            <ol v-if="route.steps.length" class="gps-card__steps">
              <li v-for="step in route.steps" :key="step.competency_id">
                <strong>{{ step.competency }}</strong>
                <span>
                  {{ step.minutes }} min ·
                  <template v-if="step.labs.length">
                    {{ step.labs[0].slug }} ({{ step.labs[0].minutes }} min)
                  </template>
                  <template v-else>no lab mapped yet</template>
                </span>
              </li>
            </ol>
            <p v-else class="gps-card__empty">Every critical competency is already held.</p>
          </template>
        </article>

        <article class="gps-card" aria-labelledby="gps-transfer-chart-title">
          <h4 id="gps-transfer-chart-title">Transfer chart</h4>
          <template v-if="pivot">
            <p class="gps-card__lede">
              <template v-if="pivot.score !== null && pivot.score !== undefined">
                {{ pivot.score }}% carries over · {{ pivot.retained_percent }}% retained ·
                {{ pivot.lost_percent }}% lost
              </template>
              <template v-else>Transfer is not yet measured for this destination.</template>
            </p>
            <EChart
              v-if="pivot.factors && Object.keys(pivot.factors).length"
              :option="transferOption"
              height="220px"
              aria-label="Four pivot transfer factors scored from zero to one hundred"
            />
            <dl class="gps-card__factors">
              <template v-for="(value, key) in pivot.factors" :key="key">
                <dt>{{ factorLabel(key) }}</dt>
                <dd>{{ value.score === null || value.score === undefined ? 'not measured' : `${value.score}` }}</dd>
              </template>
            </dl>
            <p v-if="pivot.banked && pivot.banked.length" class="gps-card__note">
              Banked and still counted: {{ pivot.banked.join(', ') }}
            </p>
            <p v-if="pivot.note" class="gps-card__note">{{ pivot.note }}</p>
          </template>
          <p v-else class="gps-card__empty">Choose a destination to see what carries over.</p>
        </article>
      </div>
      <div class="gps-charts__constellation">
        <button
          type="button"
          class="btn btn--secondary btn--sm"
          :aria-expanded="showConstellation"
          @click="toggleConstellation"
        >
          {{ showConstellation ? constellationLabels.hide : constellationLabels.show }}
        </button>
        <p class="gps-card__note">{{ constellationLabels.note }}</p>
        <component :is="ConstellationView" v-if="showConstellation" />
      </div>
      <p v-if="disclaimer" class="gps-charts__disclaimer">{{ disclaimer }}</p>
    </template>
  </section>
</template>

<script setup>
import { computed, defineAsyncComponent, onMounted, ref, watch } from 'vue'
import axios from '../api/axios'
import EChart from './EChart.vue'
import { ECHART_COLORS, categoryAxis, tooltipStyle, valueAxis } from './charts/echartsTheme'

// Loaded only when the learner opts in, so the 2D route chunk stays light.
const ConstellationView = defineAsyncComponent(() => import('./CareerGpsConstellation.vue'))

const constellationLabels = {
  show: 'Open 3D constellation (opt-in)',
  hide: 'Hide 3D constellation',
  note: 'Opt-in and lazily loaded. The list view and keyboard controls are always available inside.',
}

const FACTOR_LABELS = {
  competency_similarity: 'Competency similarity',
  evidence_similarity: 'Evidence similarity',
  experience_similarity: 'Experience similarity',
  path_synergy: 'Path synergy',
}

const loading = ref(true)
const blocked = ref(false)
const error = ref('')
const position = ref(null)
const destinations = ref([])
const disclaimer = ref('')
const selectedRole = ref('')
const pace = ref('medium')
const route = ref(null)
const pivot = ref(null)
const routeLoading = ref(false)
const routeError = ref('')
const showConstellation = ref(false)
let ready = false

function toggleConstellation() {
  showConstellation.value = !showConstellation.value
}

function factorLabel(key) {
  return FACTOR_LABELS[key] || key.replaceAll('_', ' ')
}

const positionOption = computed(() => {
  const territory = position.value?.territory || { known: 0, adjacent: 0, unknown: 0 }
  return {
    tooltip: { ...tooltipStyle, trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { top: 24, right: 16, bottom: 24, left: 40, containLabel: true },
    xAxis: { ...categoryAxis, boundaryGap: true, data: ['Known', 'Adjacent', 'Unknown'] },
    yAxis: { ...valueAxis, minInterval: 1 },
    series: [
      {
        type: 'bar',
        name: 'Competencies',
        data: [
          { value: territory.known, itemStyle: { color: ECHART_COLORS.success } },
          { value: territory.adjacent, itemStyle: { color: ECHART_COLORS.warning } },
          { value: territory.unknown, itemStyle: { color: ECHART_COLORS.muted } },
        ],
        label: { show: true, color: ECHART_COLORS.text, position: 'top' },
        barMaxWidth: 44,
      },
    ],
  }
})

const routeOption = computed(() => {
  const steps = route.value?.steps || []
  return {
    tooltip: { ...tooltipStyle, trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { top: 24, right: 16, bottom: 40, left: 40, containLabel: true },
    xAxis: {
      ...categoryAxis,
      boundaryGap: true,
      data: steps.map((step) => {
        const name = step.competency || step.competency_id
        return name.length > 18 ? `${name.slice(0, 17)}…` : name
      }),
      axisLabel: { color: ECHART_COLORS.muted, rotate: steps.length > 4 ? 30 : 0 },
    },
    yAxis: { ...valueAxis, minInterval: 1, name: 'min' },
    series: [
      {
        type: 'bar',
        name: 'Minutes',
        data: steps.map((step) => step.minutes || 0),
        itemStyle: { color: ECHART_COLORS.accent },
        barMaxWidth: 44,
      },
    ],
  }
})

const transferOption = computed(() => {
  const factors = pivot.value?.factors || {}
  const keys = Object.keys(factors)
  return {
    tooltip: { ...tooltipStyle, trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { top: 24, right: 16, bottom: 40, left: 40, containLabel: true },
    xAxis: {
      ...categoryAxis,
      boundaryGap: true,
      data: keys.map(factorLabel),
      axisLabel: { color: ECHART_COLORS.muted, rotate: 20 },
    },
    yAxis: { ...valueAxis, max: 100, min: 0 },
    series: [
      {
        type: 'bar',
        name: 'Factor score',
        data: keys.map((key) => {
          const score = factors[key]?.score
          return score === null || score === undefined ? null : score
        }),
        itemStyle: { color: ECHART_COLORS.accent },
        barMaxWidth: 44,
      },
    ],
  }
})

async function loadRoute() {
  if (!selectedRole.value) return
  routeLoading.value = true
  routeError.value = ''
  try {
    const { data } = await axios.get(`/navigation/route/${selectedRole.value}`, {
      params: { time: pace.value },
    })
    route.value = data.route || null
    pivot.value = data.pivot || null
  } catch (err) {
    routeError.value = err.response?.data?.detail || 'Could not load this route.'
  } finally {
    routeLoading.value = false
  }
}

async function loadPosition() {
  loading.value = true
  blocked.value = false
  error.value = ''
  try {
    const { data } = await axios.get('/navigation/position')
    position.value = data.position || null
    destinations.value = data.destinations || []
    disclaimer.value = data.disclaimer || ''
    const first = destinations.value.find((role) => role.role_id)
    if (first) selectedRole.value = first.role_id
    ready = true
    if (selectedRole.value) await loadRoute()
  } catch (err) {
    if (err.response?.status === 403) {
      blocked.value = true
    } else {
      error.value = err.response?.data?.detail || 'Could not load the navigation charts.'
    }
  } finally {
    loading.value = false
  }
}

watch([selectedRole, pace], () => {
  if (ready) loadRoute()
})

onMounted(loadPosition)
</script>

<style scoped>
.gps-charts {
  display: flex;
  flex-direction: column;
  gap: 0.9rem;
  margin: 1.25rem 0;
}

.gps-charts__eyebrow {
  margin: 0;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--text-muted, #64748b);
}

.gps-charts__head h3 {
  margin: 0.2rem 0;
  font-size: 1.15rem;
}

.gps-charts__intro,
.gps-card__lede,
.gps-card__note,
.gps-card__empty,
.gps-charts__state,
.gps-charts__disclaimer {
  margin: 0;
  font-size: 0.86rem;
  color: var(--text-muted, #475569);
}

.gps-charts__state--error {
  color: #b91c1c;
}

.gps-charts__grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 0.75rem;
}

.gps-card {
  border: 1px solid var(--border-color, #d1d5db);
  border-radius: 0.65rem;
  padding: 0.8rem;
  display: flex;
  flex-direction: column;
  gap: 0.45rem;
  min-width: 0;
}

.gps-card h4 {
  margin: 0;
  font-size: 0.95rem;
}

.gps-card__controls {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.gps-card__controls label {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
  font-size: 0.78rem;
  color: var(--text-muted, #475569);
}

.gps-card__list,
.gps-card__steps {
  margin: 0;
  padding-left: 1.1rem;
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
  font-size: 0.82rem;
}

.gps-card__list li,
.gps-card__steps li {
  display: flex;
  flex-direction: column;
  gap: 0.1rem;
}

.gps-card__list span,
.gps-card__steps span {
  color: var(--text-muted, #64748b);
}

.gps-card__factors {
  margin: 0;
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 0.15rem 0.5rem;
  font-size: 0.8rem;
}

.gps-card__factors dt {
  color: var(--text-muted, #475569);
}

.gps-card__factors dd {
  margin: 0;
  font-weight: 600;
  text-align: right;
}

.gps-card__note {
  font-size: 0.8rem;
}
</style>
