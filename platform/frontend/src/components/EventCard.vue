<template>
  <article
    class="community-event"
    :class="{ 'community-event--next': featured, 'community-event--past': past }"
  >
    <div class="community-event__date">
      <strong>{{ event.start.getDate() }}</strong>
      <span>{{ event.start.toLocaleDateString(undefined, { month: 'short' }) }}</span>
    </div>
    <div class="community-event__body">
      <div class="community-event__head">
        <h4>{{ event.title }}</h4>
        <span v-if="featured" class="community-event__badges">
          <span class="community-event__flag">Next up</span>
          <span class="community-event__badge" :class="`community-event__badge--${event.kind}`">
            {{ event.kind === 'internal' ? 'Our event' : event.source || 'Community' }}
          </span>
        </span>
        <span v-else class="community-event__badge" :class="`community-event__badge--${event.kind}`">
          {{ event.kind === 'internal' ? 'Our event' : event.source || 'Community' }}
        </span>
      </div>
      <p class="community-event__meta">{{ formatDate(event) }} &middot; {{ event.location }}</p>
      <p class="community-event__description">{{ event.description }}</p>
      <router-link v-if="event.kind === 'internal'" :to="event.to" class="community-event__link">
        {{ past ? 'Event page' : 'Open event' }} &rarr;
      </router-link>
      <a
        v-else-if="safeHttpUrl(event.url)"
        :href="safeHttpUrl(event.url)"
        target="_blank"
        rel="noopener noreferrer nofollow external"
        referrerpolicy="no-referrer"
        :title="host ? `Opens ${host} in a new tab` : 'Opens in a new tab'"
        :aria-label="linkLabel"
        class="community-event__link"
      >
        Event details
        <span v-if="host" class="community-event__host">({{ host }})</span>
        &rarr;
      </a>
      <span v-else class="community-event__link community-event__link--unavailable">
        External link unavailable
      </span>
    </div>
  </article>
</template>

<script setup>
import { computed } from 'vue'
import { externalHost, safeHttpUrl } from '../utils/url'

const props = defineProps({
  event: { type: Object, required: true },
  featured: { type: Boolean, default: false },
  past: { type: Boolean, default: false },
})

const host = computed(() => externalHost(props.event.url))

const linkLabel = computed(() => {
  const prefix = props.past ? 'Past event details' : 'Event details'
  return host.value
    ? `${prefix} on ${host.value} (opens in a new tab)`
    : `${prefix} (opens in a new tab)`
})

const formatDate = (event) =>
  event.start.toLocaleDateString(undefined, {
    weekday: 'short',
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  })
</script>

<style scoped>
.community-event {
  display: flex;
  gap: 0.7rem;
  padding: 0.7rem 0;
  border-bottom: 1px solid var(--border-color);
}

.community-event:last-of-type {
  border-bottom: none;
}

.community-event--next {
  margin: 0 -0.5rem;
  padding: 0.7rem 0.5rem;
  border: 1px solid var(--accent);
  border-radius: 10px;
  background: var(--accent-bg);
}

.community-event--next .community-event__date {
  border-color: var(--accent);
}

.community-event--past {
  opacity: 0.7;
}

.community-event--past h4 {
  color: var(--text-secondary);
}

.community-event__date {
  flex: 0 0 auto;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-start;
  width: 2.8rem;
  padding: 0.3rem 0.2rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-primary);
  color: var(--text-primary);
}

.community-event__date strong {
  font-size: 1rem;
  line-height: 1;
}

.community-event__date span {
  color: var(--text-muted);
  font-size: 0.6rem;
  font-weight: 700;
  text-transform: uppercase;
}

.community-event__body {
  min-width: 0;
}

.community-event__head {
  display: flex;
  align-items: flex-start;
  gap: 0.5rem;
  justify-content: space-between;
}

.community-event__head h4 {
  margin: 0;
  color: var(--text-primary);
  font-size: 0.86rem;
  line-height: 1.3;
}

.community-event__badges {
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  flex: 0 0 auto;
}

.community-event__badge {
  flex: 0 0 auto;
  padding: 0.1rem 0.35rem;
  border: 1px solid var(--border-color);
  border-radius: 999px;
  color: var(--text-muted);
  font-size: 0.56rem;
  font-weight: 700;
  text-transform: uppercase;
  white-space: nowrap;
}

.community-event__badge--internal {
  border-color: var(--accent);
  color: var(--accent);
}

.community-event__badge--community {
  border-color: var(--success);
  color: var(--success);
}

.community-event__flag {
  padding: 0.1rem 0.4rem;
  border-radius: 999px;
  background: var(--accent);
  color: var(--accent-text);
  font-size: 0.56rem;
  font-weight: 800;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  white-space: nowrap;
}

.community-event__meta,
.community-event__description {
  margin: 0.2rem 0 0;
  color: var(--text-muted);
  font-size: 0.72rem;
  line-height: 1.4;
}

.community-event__description {
  color: var(--text-secondary);
}

.community-event__link {
  display: inline-block;
  margin-top: 0.3rem;
  color: var(--accent);
  font-size: 0.72rem;
  font-weight: 700;
  text-decoration: none;
}

.community-event__link:hover {
  text-decoration: underline;
  text-underline-offset: 3px;
}

.community-event__link--unavailable {
  color: var(--text-muted);
  font-weight: 500;
}

.community-event__host {
  color: var(--text-muted);
  font-weight: 500;
  overflow-wrap: anywhere;
}

@media (max-width: 520px) {
  .community-event--next {
    margin: 0;
  }
}
</style>
