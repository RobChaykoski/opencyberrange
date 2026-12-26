<template>
  <section class="cohort-overview" aria-labelledby="cohort-overview-title">
    <div class="cohort-overview__head">
      <div>
        <p class="cohort-overview__eyebrow">Cohort overview</p>
        <h3 id="cohort-overview-title">Where the cohort progresses and where it needs help</h3>
        <p class="cohort-overview__intro">
          Aggregate signals only. Suppressed and no-evidence areas are labelled
          rather than shown as zero, and no individual learner is ranked.
        </p>
      </div>
    </div>

    <div class="cohort-overview__grid">
      <article class="cohort-card">
        <h4>Cohort progression</h4>
        <p class="cohort-card__lede">Enrolled learners reaching each stage of the course.</p>
        <ol class="cohort-funnel">
          <li v-for="stage in stages" :key="stage.key" class="cohort-funnel__stage">
            <div class="cohort-funnel__label">
              <span>{{ stage.label }}</span>
              <strong>{{ stage.count }}{{ stage.percent !== null ? ` (${stage.percent}%)` : '' }}</strong>
            </div>
            <div class="cohort-funnel__track" aria-hidden="true">
              <span
                class="cohort-funnel__fill"
                :style="{ width: `${stage.percent ?? 0}%` }"
              ></span>
            </div>
          </li>
        </ol>
        <p v-if="largestDrop" class="cohort-card__signal">
          <strong>Largest drop-off:</strong>
          {{ largestDrop.drop }} learner{{ largestDrop.drop === 1 ? '' : 's' }}
          after “{{ largestDrop.previousLabel }}” before “{{ largestDrop.label }}”.
        </p>
        <p v-else class="cohort-card__muted">No enrolled learners are available yet.</p>
      </article>

      <article class="cohort-card">
        <h4>Weakest competency areas</h4>
        <p class="cohort-card__lede">
          Lowest cohort medians first. “No evidence” is a coverage gap, not a learner deficit.
        </p>
        <ol v-if="weakestAxes.length" class="cohort-weakest">
          <li v-for="axis in weakestAxes" :key="axis.key" class="cohort-weakest__item">
            <div class="cohort-weakest__row">
              <span class="cohort-weakest__label">{{ axis.label }}</span>
              <strong>{{ axis.score !== null ? axis.score : '—' }}</strong>
            </div>
            <small>
              {{ axis.qualifier }} · {{ axis.evidence }} learner{{ axis.evidence === 1 ? '' : 's' }} with evidence
            </small>
          </li>
        </ol>
        <p v-else class="cohort-card__muted">No competency evidence has been recorded yet.</p>
        <p class="cohort-card__note">
          Qualifiers: no evidence, low evidence, low score (&lt;60), developing (&lt;80), or on track.
          Suppressed axes remain hidden.
        </p>
      </article>

      <article class="cohort-card cohort-card--wide">
        <h4>Drop-off and failure signals</h4>
        <p class="cohort-card__lede">
          Technical failures and learning friction are shown separately so a broken lab is not mistaken for a hard one.
        </p>
        <div class="cohort-signals">
          <div class="cohort-signals__group">
            <h5>Technical failures</h5>
            <ul v-if="technicalSignals.length" class="cohort-signals__list">
              <li v-for="row in technicalSignals" :key="`tech-${row.lab_id}`">
                <span class="cohort-signals__name">{{ row.lab_name }}</span>
                <small>{{ row.technical_failures }} error session{{ row.technical_failures === 1 ? '' : 's' }} · {{ row.technical_failure_rate }}%</small>
              </li>
            </ul>
            <p v-else class="cohort-card__muted">No session errors recorded.</p>
          </div>
          <div class="cohort-signals__group">
            <h5>Learning friction</h5>
            <ul v-if="learningSignals.length" class="cohort-signals__list">
              <li v-for="row in learningSignals" :key="`learn-${row.lab_id}`">
                <span class="cohort-signals__name">{{ row.lab_name }}</span>
                <small>
                  {{ row.completion_rate }}% completed · {{ row.abandonment_rate }}% abandoned
                  <template v-if="row.reason"> · {{ row.reason }}</template>
                </small>
              </li>
            </ul>
            <p v-else class="cohort-card__muted">No exercises above the completion or abandonment thresholds.</p>
          </div>
        </div>
        <p class="cohort-card__note">
          Suppressed exercises are omitted. Thresholds: any session error; learning friction at
          50% or lower completion or 30% or higher abandonment.
        </p>
      </article>
    </div>
  </section>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  overview: { type: Object, default: () => ({}) },
  competency: { type: Object, default: () => ({}) },
  exercises: { type: Array, default: () => [] },
})

const summary = computed(() => props.overview?.summary || {})

const stages = computed(() => {
  const enrolled = Number(summary.value.enrolled_learners || 0)
  const started = Number(summary.value.started_learners || 0)
  const completed = Number(summary.value.completed_learners || 0)
  const raw = [
    { key: 'enrolled', label: 'Enrolled', count: enrolled },
    { key: 'started', label: 'Started a lab', count: started },
    { key: 'completed', label: 'Completed a lab', count: completed },
  ]
  return raw.map((stage, index) => {
    const previous = index > 0 ? raw[index - 1] : null
    const drop = previous ? Math.max(0, previous.count - stage.count) : null
    return {
      ...stage,
      percent: enrolled > 0 ? Math.round((stage.count / enrolled) * 1000) / 10 : null,
      drop,
      previousLabel: previous?.label || '',
    }
  })
})

const largestDrop = computed(() => {
  const candidates = stages.value.filter((stage) => stage.drop !== null && stage.drop > 0)
  if (!candidates.length) return null
  return candidates.reduce((largest, stage) => (stage.drop > largest.drop ? stage : largest))
})

const minimumCohort = computed(() => Number(props.competency?.minimum_cohort_size || 5))

const qualifierFor = (axis, score, evidence) => {
  if (axis.suppressed) return evidence > 0 ? 'Suppressed' : 'No evidence'
  if (!evidence || score === null) return 'No evidence'
  if (evidence < minimumCohort.value) return 'Low evidence'
  if (score < 60) return 'Low score'
  if (score < 80) return 'Developing'
  return 'On track'
}

const weakestAxes = computed(() => {
  const axes = Array.isArray(props.competency?.axes) ? props.competency.axes : []
  return axes
    .map((axis) => {
      const evidence = Number(axis.learners_with_evidence ?? axis.sample_size ?? 0)
      const score =
        axis.suppressed || axis.cohort_median === null || axis.cohort_median === undefined
          ? null
          : Number(axis.cohort_median)
      return {
        key: axis.key || axis.label,
        label: axis.label || axis.key || 'Unnamed area',
        score,
        evidence,
        qualifier: qualifierFor(axis, score, evidence),
      }
    })
    .sort((a, b) => {
      if (a.score === null && b.score === null) return a.label.localeCompare(b.label)
      if (a.score === null) return 1
      if (b.score === null) return -1
      return a.score - b.score
    })
    .slice(0, 6)
})

const availableExercises = computed(() =>
  props.exercises.filter((row) => row.cohort_state === 'available')
)

const technicalSignals = computed(() =>
  availableExercises.value
    .filter((row) => Number(row.technical_failures || 0) > 0)
    .sort((a, b) => Number(b.technical_failure_rate || 0) - Number(a.technical_failure_rate || 0))
    .slice(0, 4)
)

const learningSignals = computed(() =>
  availableExercises.value
    .filter((row) => {
      const abandonment = Number(row.abandonment_rate ?? 0)
      const completion = Number(row.completion_rate ?? 100)
      return abandonment >= 30 || completion < 50
    })
    .map((row) => {
      const reasons = []
      if (Number(row.completion_rate ?? 100) < 50) reasons.push('low completion')
      if (Number(row.abandonment_rate ?? 0) >= 30) reasons.push('high abandonment')
      return { ...row, reason: reasons.join(', ') }
    })
    .sort((a, b) => {
      const abandonment = Number(b.abandonment_rate ?? 0) - Number(a.abandonment_rate ?? 0)
      if (abandonment !== 0) return abandonment
      return Number(a.completion_rate ?? 100) - Number(b.completion_rate ?? 100)
    })
    .slice(0, 4)
)
</script>

<style scoped>
.cohort-overview {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.cohort-overview__eyebrow {
  margin: 0 0 0.15rem;
  color: var(--accent);
  font-size: 0.58rem;
  font-weight: 800;
  letter-spacing: 0.09em;
  text-transform: uppercase;
}

.cohort-overview h3 {
  margin: 0;
  color: var(--text-primary);
  font-size: 0.95rem;
}

.cohort-overview__intro {
  margin: 0.2rem 0 0;
  color: var(--text-muted);
  font-size: 0.7rem;
  line-height: 1.5;
}

.cohort-overview__grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 0.75rem;
}

.cohort-card {
  padding: 0.9rem 1rem;
  border: 1px solid var(--border-color);
  border-radius: 12px;
  background: var(--bg-secondary);
}

.cohort-card--wide {
  grid-column: 1 / -1;
}

.cohort-card h4 {
  margin: 0;
  color: var(--text-primary);
  font-size: 0.82rem;
}

.cohort-card__lede {
  margin: 0.2rem 0 0.65rem;
  color: var(--text-muted);
  font-size: 0.67rem;
  line-height: 1.45;
}

.cohort-card__note {
  margin: 0.6rem 0 0;
  color: var(--text-muted);
  font-size: 0.6rem;
  line-height: 1.5;
}

.cohort-card__signal {
  margin: 0.6rem 0 0;
  padding: 0.5rem 0.65rem;
  border-left: 3px solid var(--accent);
  border-radius: 6px;
  background: color-mix(in srgb, var(--accent) 8%, transparent);
  color: var(--text-secondary);
  font-size: 0.66rem;
  line-height: 1.45;
}

.cohort-card__muted {
  margin: 0;
  color: var(--text-muted);
  font-size: 0.66rem;
}

.cohort-funnel {
  display: flex;
  flex-direction: column;
  gap: 0.55rem;
  margin: 0;
  padding: 0;
  list-style: none;
}

.cohort-funnel__label {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 0.6rem;
  color: var(--text-secondary);
  font-size: 0.67rem;
}

.cohort-funnel__label strong {
  color: var(--text-primary);
  font-size: 0.68rem;
  font-variant-numeric: tabular-nums;
}

.cohort-funnel__track {
  height: 0.4rem;
  margin-top: 0.2rem;
  overflow: hidden;
  border-radius: 999px;
  background: var(--bg-tertiary);
}

.cohort-funnel__fill {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: var(--accent);
}

.cohort-weakest {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  margin: 0;
  padding: 0;
  list-style: none;
}

.cohort-weakest__item {
  padding-bottom: 0.45rem;
  border-bottom: 1px solid var(--border-color);
}

.cohort-weakest__item:last-child {
  padding-bottom: 0;
  border-bottom: 0;
}

.cohort-weakest__row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 0.6rem;
  color: var(--text-primary);
  font-size: 0.7rem;
}

.cohort-weakest__row strong {
  font-variant-numeric: tabular-nums;
}

.cohort-weakest__item small {
  display: block;
  margin-top: 0.12rem;
  color: var(--text-muted);
  font-size: 0.6rem;
}

.cohort-signals {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 0.75rem;
}

.cohort-signals__group h5 {
  margin: 0 0 0.35rem;
  color: var(--text-muted);
  font-size: 0.58rem;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.cohort-signals__list {
  display: flex;
  flex-direction: column;
  gap: 0.45rem;
  margin: 0;
  padding: 0;
  list-style: none;
}

.cohort-signals__list li {
  padding-bottom: 0.45rem;
  border-bottom: 1px solid var(--border-color);
}

.cohort-signals__list li:last-child {
  padding-bottom: 0;
  border-bottom: 0;
}

.cohort-signals__name {
  display: block;
  color: var(--text-primary);
  font-size: 0.68rem;
  font-weight: 600;
}

.cohort-signals__list small {
  display: block;
  margin-top: 0.12rem;
  color: var(--text-muted);
  font-size: 0.6rem;
}

@media (max-width: 720px) {
  .cohort-overview__grid {
    grid-template-columns: 1fr;
  }
}
</style>
