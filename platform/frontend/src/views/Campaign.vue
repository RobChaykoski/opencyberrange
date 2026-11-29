<template>
  <div class="campaign">
    <header class="campaign__head">
      <p class="campaign__eyebrow">One investigation, many labs</p>
      <h1>Campaign</h1>
      <p>
        The organization keeps what your work produced: assets, credentials,
        findings, coverage. The infrastructure is disposable. Each lab exists
        because the previous one left a question open.
      </p>
    </header>

    <p v-if="error" class="form-error" role="alert">{{ error }}</p>
    <p v-if="message" class="campaign__message" role="status">{{ message }}</p>
    <p v-if="loading" class="campaign__empty">Loading campaign...</p>

    <template v-else-if="!campaign">
      <p class="campaign__empty">
        No campaign is published for you yet. Check back after your course team
        enables one, or
        <router-link to="/exercises">browse the exercise catalogue</router-link>.
      </p>
    </template>

    <template v-else>
      <section class="campaign__banner" aria-labelledby="campaign-title">
        <div>
          <p class="campaign__eyebrow">Version {{ campaign.version }}</p>
          <h2 id="campaign-title">{{ campaign.title }}</h2>
          <p v-if="!instance">
            Start the campaign to carry evidence between labs. Starting it does
            not launch any infrastructure.
          </p>
          <p v-else-if="instance.status === 'completed'">
            Completed. Your accepted evidence and state remain attached to this
            run.
          </p>
          <p v-else>
            Run #{{ instance.id }} · {{ artifactCount }} artifact{{
              artifactCount === 1 ? '' : 's'
            }}
            accepted · stage {{ currentStageLabel }}
          </p>
        </div>
        <div class="campaign__banner-actions">
          <button
            v-if="!instance"
            type="button"
            class="btn btn--primary"
            :disabled="busy"
            @click="startCampaign"
          >
            {{ busy ? 'Starting...' : 'Start campaign' }}
          </button>
          <button
            v-else-if="instance.status !== 'completed'"
            type="button"
            class="btn btn--outline btn--sm"
            :disabled="busy || !allCompetenciesMet"
            @click="completeCampaign"
          >
            {{
              allCompetenciesMet
                ? 'Complete campaign'
                : 'Complete when competencies are demonstrated'
            }}
          </button>
        </div>
      </section>

      <section v-if="instance" class="campaign__capacity" aria-labelledby="capacity-title">
        <div class="campaign__capacity-head">
          <h2 id="capacity-title">Capacity</h2>
          <p>Attention is finite. Accepting a ticket spends it.</p>
        </div>
        <dl class="campaign__stats">
          <div>
            <dt>Remaining</dt>
            <dd>{{ capacity?.remaining ?? '—' }} / {{ capacity?.total ?? '—' }}</dd>
          </div>
          <div>
            <dt>In progress</dt>
            <dd>{{ capacity?.wip ?? 0 }} / {{ capacity?.wip_limit ?? '—' }}</dd>
          </div>
          <div>
            <dt>Refunds cooling down</dt>
            <dd>{{ Math.max(0, capacity?.pending_refunds ?? 0) }}</dd>
          </div>
          <div>
            <dt>Abandon cooldown</dt>
            <dd>{{ capacity?.abandon_cooldown_hours ?? '—' }}h</dd>
          </div>
        </dl>
      </section>

      <section class="campaign__stages" aria-labelledby="stages-title">
        <h2 id="stages-title">Stages</h2>
        <ol class="campaign__stage-list">
          <li v-for="stage in stages" :key="stage.id" class="campaign__stage">
            <div class="campaign__stage-head">
              <h3>{{ stage.title }}</h3>
              <span class="campaign__stage-count">
                {{ stage.open }} of {{ stage.labs.length }} reachable
              </span>
            </div>
            <ul class="campaign__lab-list">
              <li
                v-for="lab in stage.labs"
                :key="lab.slug"
                class="campaign__lab"
                :class="{ 'campaign__lab--locked': !lab.allowed }"
              >
                <div class="campaign__lab-main">
                  <span class="campaign__lab-title">{{ lab.title }}</span>
                  <span v-if="lab.allowed" class="campaign__badge campaign__badge--open">
                    Reachable
                  </span>
                  <span v-else class="campaign__badge campaign__badge--locked">Locked</span>
                </div>
                <ul v-if="!lab.allowed && lab.missing.length" class="campaign__missing">
                  <li v-for="reason in lab.missing" :key="reason">{{ reason }}</li>
                </ul>
              </li>
            </ul>
          </li>
        </ol>
      </section>

      <section v-if="instance" class="campaign__tickets" aria-labelledby="tickets-title">
        <div class="campaign__capacity-head">
          <h2 id="tickets-title">Tickets</h2>
          <p>Work you can take now, and the work already in your queue.</p>
        </div>

        <p v-if="!board.available.length && !board.tickets.length" class="campaign__empty">
          No tickets are open yet. Accept the evidence a lab produces and the
          next ticket becomes reachable.
        </p>

        <ul v-else class="campaign__ticket-grid">
          <li
            v-for="ticket in board.available"
            :key="ticket.id"
            class="campaign__ticket"
            :class="{ 'campaign__ticket--blocked': !ticket.accepting }"
          >
            <div class="campaign__ticket-head">
              <span class="campaign__ticket-type">{{ ticket.type }}</span>
              <span class="campaign__ticket-priority">{{ ticket.priority }}</span>
            </div>
            <h3>{{ ticket.title }}</h3>
            <p class="campaign__ticket-meta">
              Effort {{ ticket.effort }} · {{ ticket.stage || 'any stage' }}
            </p>
            <ul v-if="ticket.missing.length" class="campaign__missing">
              <li v-for="reason in ticket.missing" :key="reason">Needs {{ reason }}</li>
            </ul>
            <p v-if="ticket.outputs.length" class="campaign__ticket-output">
              Produces {{ ticket.outputs.join(', ') }}
            </p>
            <button
              type="button"
              class="btn btn--primary btn--sm"
              :disabled="busy || !ticket.accepting"
              @click="acceptTicket(ticket.id)"
            >
              {{ ticket.accepting ? 'Accept ticket' : 'Not yet available' }}
            </button>
          </li>

          <li
            v-for="ticket in board.tickets"
            :key="`taken-${ticket.id}`"
            class="campaign__ticket campaign__ticket--taken"
          >
            <div class="campaign__ticket-head">
              <span class="campaign__ticket-type">{{ ticket.type }}</span>
              <span class="campaign__badge" :class="`campaign__badge--${ticket.status}`">
                {{ ticket.status }}
              </span>
            </div>
            <h3>{{ ticket.title }}</h3>
            <p class="campaign__ticket-meta">Effort {{ ticket.effort }}</p>
            <div v-if="ticket.status === 'accepted'" class="campaign__ticket-actions">
              <button
                type="button"
                class="btn btn--primary btn--sm"
                :disabled="busy"
                @click="completeTicket(ticket.ticket_key)"
              >
                Complete
              </button>
              <button
                type="button"
                class="btn btn--secondary btn--sm"
                :disabled="busy"
                @click="ask('fail', ticket)"
              >
                Fail
              </button>
              <button
                type="button"
                class="btn btn--secondary btn--sm"
                :disabled="busy"
                @click="ask('abandon', ticket)"
              >
                Abandon
              </button>
            </div>
          </li>
        </ul>
      </section>
    </template>

    <ConfirmDialog
      :open="confirm.open"
      :title="confirm.title"
      :message="confirm.message"
      :confirm-label="confirm.confirmLabel"
      :busy="busy"
      :danger="confirm.danger"
      @confirm="confirmAction"
      @cancel="confirm.open = false"
    />
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import axios from '../api/axios'
import ConfirmDialog from '../components/ConfirmDialog.vue'

const campaign = ref(null)
const instance = ref(null)
const labs = ref([])
const capacity = ref(null)
const board = ref({ available: [], tickets: [] })
const loading = ref(false)
const busy = ref(false)
const error = ref('')
const message = ref('')
const confirm = ref({ open: false, title: '', message: '', confirmLabel: 'Confirm', danger: false })

const artifactCount = computed(() => instance.value?.artifacts?.length ?? 0)

const stages = computed(() => {
  const order = campaign.value?.stages || []
  return order.map((stage) => {
    const stageLabs = labs.value.filter((lab) => lab.stage === stage.id)
    return {
      ...stage,
      labs: stageLabs,
      open: stageLabs.filter((lab) => lab.allowed).length,
    }
  })
})

const currentStageLabel = computed(() => {
  const order = campaign.value?.stages || []
  const index = order.findIndex((stage) => stage.id === instance.value?.current_stage)
  return index >= 0 ? order[index].title : 'not started'
})

const allCompetenciesMet = computed(() => {
  const required = campaign.value?.completion?.required_competencies || []
  if (!required.length) return true
  const demonstrated = new Set(
    (instance.value?.artifacts || [])
      .filter((artifact) => artifact.status === 'accepted' && artifact.competency)
      .map((artifact) => artifact.competency),
  )
  return required.every((competency) => demonstrated.has(competency))
})

async function load() {
  loading.value = true
  error.value = ''
  try {
    const response = await axios.get('/campaigns')
    const first = (response.data.campaigns || [])[0]
    if (!first) {
      campaign.value = null
      return
    }
    await loadCampaign(first.id)
  } catch (err) {
    error.value = err.response?.data?.detail || 'Could not load the campaign.'
  } finally {
    loading.value = false
  }
}

async function loadCampaign(id) {
  const detail = await axios.get(`/campaigns/${id}`)
  campaign.value = detail.data.campaign
  instance.value = detail.data.instance
  labs.value = detail.data.labs || []

  if (instance.value) {
    const [capacityResponse, boardResponse] = await Promise.all([
      axios.get(`/campaigns/${id}/capacity`),
      axios.get(`/campaigns/${id}/tickets`),
    ])
    capacity.value = capacityResponse.data
    board.value = boardResponse.data
  } else {
    capacity.value = null
    board.value = { available: [], tickets: [] }
  }
}

async function refresh() {
  await loadCampaign(campaign.value.id)
}

async function startCampaign() {
  busy.value = true
  error.value = ''
  try {
    await axios.post(`/campaigns/${campaign.value.id}/start`)
    message.value = 'Campaign started. Evidence from connected labs will accumulate here.'
    await refresh()
  } catch (err) {
    error.value = err.response?.data?.detail || 'Could not start the campaign.'
  } finally {
    busy.value = false
  }
}

async function acceptTicket(key) {
  busy.value = true
  error.value = ''
  try {
    await axios.post(`/campaigns/${campaign.value.id}/tickets/${key}/accept`, {})
    message.value = 'Ticket accepted. Its effort is reserved now.'
    await refresh()
  } catch (err) {
    error.value = err.response?.data?.detail || 'Could not accept that ticket.'
  } finally {
    busy.value = false
  }
}

async function completeTicket(key) {
  busy.value = true
  error.value = ''
  try {
    await axios.post(`/campaigns/${campaign.value.id}/tickets/${key}/complete`)
    message.value = 'Ticket completed against your accepted evidence.'
    await refresh()
  } catch (err) {
    error.value = err.response?.data?.detail || 'That ticket still needs evidence.'
  } finally {
    busy.value = false
  }
}

function ask(action, ticket) {
  const fail = action === 'fail'
  confirm.value = {
    open: true,
    title: fail ? 'Mark this ticket failed?' : 'Abandon this ticket?',
    message: fail
      ? 'Failure consumes the effort the ticket used. Nothing is returned.'
      : 'The effort returns only after the cooldown. The decision is recorded.',
    confirmLabel: fail ? 'Mark failed' : 'Abandon',
    danger: fail,
    action,
    key: ticket.ticket_key,
  }
}

async function confirmAction() {
  const { action, key } = confirm.value
  confirm.value.open = false
  busy.value = true
  error.value = ''
  try {
    await axios.post(`/campaigns/${campaign.value.id}/tickets/${key}/${action}`)
    message.value =
      action === 'fail'
        ? 'Ticket failed. The capacity it used is gone.'
        : 'Ticket abandoned. The effort returns after the cooldown.'
    await refresh()
  } catch (err) {
    error.value = err.response?.data?.detail || 'Could not update that ticket.'
  } finally {
    busy.value = false
  }
}

async function completeCampaign() {
  busy.value = true
  error.value = ''
  try {
    await axios.post(`/campaigns/${campaign.value.id}/complete`)
    message.value = 'Campaign completed.'
    await refresh()
  } catch (err) {
    error.value = err.response?.data?.detail || 'The campaign is not complete yet.'
  } finally {
    busy.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.campaign {
  max-width: 1100px;
  margin: 0 auto;
  padding: 1.5rem;
  display: grid;
  gap: 1.5rem;
}

.campaign__eyebrow {
  margin: 0 0 0.25rem;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--accent-text);
}

.campaign__head h1 {
  margin: 0 0 0.5rem;
}

.campaign__head p {
  margin: 0;
  max-width: 75ch;
  color: var(--text-secondary);
}

.campaign__banner {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
  border: 1px solid var(--accent);
  border-radius: 0.9rem;
  background:
    linear-gradient(135deg, var(--accent-bg), transparent 65%),
    var(--bg-secondary);
  padding: 1.1rem;
}

.campaign__banner h2 {
  margin: 0.15rem 0 0.35rem;
}

.campaign__banner p {
  margin: 0;
  max-width: 70ch;
  color: var(--text-secondary);
}

.campaign__banner-actions {
  flex-shrink: 0;
}

.campaign__capacity {
  border: 1px solid var(--border-color);
  border-radius: 0.9rem;
  background: var(--bg-secondary);
  padding: 1rem;
  display: grid;
  gap: 0.75rem;
}

.campaign__capacity-head h2,
.campaign__stages h2,
.campaign__tickets h2 {
  margin: 0;
}

.campaign__capacity-head p {
  margin: 0.2rem 0 0;
  color: var(--text-secondary);
  font-size: 0.9rem;
}

.campaign__stats {
  margin: 0;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 0.75rem;
}

.campaign__stats div {
  padding: 0.6rem 0.7rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-primary);
}

.campaign__stats dt {
  font-size: 0.72rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--text-muted);
}

.campaign__stats dd {
  margin: 0.2rem 0 0;
  font-size: 1.15rem;
  font-weight: 700;
}

.campaign__stage-list {
  list-style: none;
  margin: 0.75rem 0 0;
  padding: 0;
  display: grid;
  gap: 0.9rem;
}

.campaign__stage {
  border: 1px solid var(--border-color);
  border-radius: 0.9rem;
  background: var(--bg-secondary);
  padding: 1rem;
}

.campaign__stage-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 1rem;
}

.campaign__stage-head h3 {
  margin: 0;
  font-size: 1rem;
}

.campaign__stage-count {
  color: var(--text-muted);
  font-size: 0.78rem;
  white-space: nowrap;
}

.campaign__lab-list {
  list-style: none;
  margin: 0.6rem 0 0;
  padding: 0;
  display: grid;
  gap: 0.4rem;
}

.campaign__lab {
  border: 1px solid var(--border-color);
  border-left: 3px solid var(--success);
  border-radius: 8px;
  background: var(--bg-primary);
  padding: 0.5rem 0.65rem;
}

.campaign__lab--locked {
  border-left-color: var(--border-color);
}

.campaign__lab-main {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.75rem;
}

.campaign__lab-title {
  font-weight: 600;
}

.campaign__badge {
  padding: 0.15rem 0.5rem;
  border-radius: 999px;
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  white-space: nowrap;
}

.campaign__badge--open,
.campaign__badge--completed {
  background: var(--success-bg);
  color: var(--success);
}

.campaign__badge--locked {
  background: var(--bg-secondary);
  color: var(--text-muted);
}

.campaign__badge--accepted {
  background: var(--accent-bg);
  color: var(--accent-text);
}

.campaign__badge--failed {
  background: var(--danger-bg, var(--bg-secondary));
  color: var(--danger, var(--text-muted));
}

.campaign__badge--abandoned {
  background: var(--bg-secondary);
  color: var(--text-secondary);
}

.campaign__missing {
  margin: 0.35rem 0 0;
  padding-left: 1rem;
  color: var(--text-secondary);
  font-size: 0.82rem;
}

.campaign__ticket-grid {
  list-style: none;
  margin: 0.75rem 0 0;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 0.9rem;
}

.campaign__ticket {
  border: 1px solid var(--border-color);
  border-radius: 0.9rem;
  background: var(--bg-secondary);
  padding: 0.9rem;
  display: grid;
  gap: 0.45rem;
  align-content: start;
}

.campaign__ticket--blocked {
  opacity: 0.75;
}

.campaign__ticket--taken {
  border-color: var(--accent);
}

.campaign__ticket h3 {
  margin: 0;
  font-size: 1rem;
}

.campaign__ticket-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.campaign__ticket-type,
.campaign__ticket-priority {
  font-size: 0.7rem;
  font-weight: 700;
  letter-spacing: 0.07em;
  text-transform: uppercase;
  color: var(--text-muted);
}

.campaign__ticket-meta,
.campaign__ticket-output {
  margin: 0;
  font-size: 0.84rem;
  color: var(--text-secondary);
}

.campaign__ticket-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
}

.campaign__message {
  color: var(--success);
  background: var(--success-bg);
  border: 1px solid var(--success);
  border-radius: 0.5rem;
  padding: 0.6rem 0.8rem;
}

.campaign__empty {
  color: var(--text-secondary);
  padding: 0.75rem 0;
}

@media (max-width: 640px) {
  .campaign__banner {
    flex-direction: column;
  }

  .campaign__stage-head {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.2rem;
  }
}
</style>
