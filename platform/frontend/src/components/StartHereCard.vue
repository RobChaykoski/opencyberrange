<template>
  <section v-if="visible" class="start-here" aria-labelledby="start-here-title">
    <header class="start-here__head">
      <div>
        <p class="start-here__eyebrow">Start here</p>
        <h2 id="start-here-title" class="start-here__title">Your first 15 minutes on the range</h2>
        <p class="start-here__lede">
          Pick one way in. There is no required order, and you can explore the
          catalogue freely.
        </p>
      </div>
      <button type="button" class="start-here__dismiss" @click="$emit('dismiss')">
        Hide this
      </button>
    </header>

    <div class="start-here__grid">
      <router-link to="/discover" class="start-here__card">
        <span class="start-here__card-icon" aria-hidden="true">1</span>
        <strong>Choose what interests you</strong>
        <span>Get three starter exercises matched to what you enjoy.</span>
      </router-link>

      <button
        v-if="tourAvailable"
        type="button"
        class="start-here__card"
        @click="$emit('tour')"
      >
        <span class="start-here__card-icon" aria-hidden="true">2</span>
        <strong>Take the 60-second tour</strong>
        <span>See where labs, workbooks, and RangeBox live.</span>
      </button>

      <router-link to="/exercises" class="start-here__card">
        <span class="start-here__card-icon" aria-hidden="true">3</span>
        <strong>Browse the catalogue</strong>
        <span>Pick any track. RangeBox works in your browser — no VPN setup needed.</span>
      </router-link>
    </div>

    <p class="start-here__note">
      This panel hides after your first completed exercise, or when you choose
      Hide this.
    </p>
  </section>
</template>

<script setup>
defineProps({
  visible: { type: Boolean, default: true },
  tourAvailable: { type: Boolean, default: false },
})
defineEmits(['dismiss', 'tour'])
</script>

<style scoped>
.start-here {
  margin: 1.25rem 0;
  padding: 1rem 1.15rem;
  border: 1px solid var(--border-color);
  border-radius: 12px;
  background: var(--bg-secondary);
}

.start-here__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.75rem 1rem;
  flex-wrap: wrap;
}

.start-here__eyebrow {
  margin: 0 0 0.2rem;
  color: var(--accent-text);
  font-size: 0.66rem;
  font-weight: 800;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.start-here__title {
  margin: 0;
  color: var(--text-primary);
  font-size: 1.05rem;
  font-weight: 700;
}

.start-here__lede {
  margin: 0.25rem 0 0;
  color: var(--text-secondary);
  font-size: 0.8rem;
  line-height: 1.5;
}

.start-here__dismiss {
  display: inline-flex;
  align-items: center;
  min-height: 32px;
  padding: 0.25rem 0.5rem;
  border: 0;
  border-radius: 6px;
  background: transparent;
  color: var(--text-secondary);
  font: inherit;
  font-size: 0.75rem;
  font-weight: 600;
  cursor: pointer;
}

.start-here__dismiss:hover {
  color: var(--text-primary);
  background: var(--hover-bg);
}

.start-here__dismiss:focus-visible,
.start-here__card:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.start-here__grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.65rem;
  margin-top: 0.85rem;
}

.start-here__card {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 0.25rem;
  min-height: 44px;
  padding: 0.7rem 0.8rem;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  background: var(--bg-primary);
  color: var(--text-primary);
  font: inherit;
  text-align: left;
  text-decoration: none;
  cursor: pointer;
  transition: border-color 0.15s ease, background 0.15s ease;
}

.start-here__card:hover {
  border-color: var(--accent);
  background: var(--bg-secondary);
}

.start-here__card strong {
  font-size: 0.82rem;
  font-weight: 700;
}

.start-here__card > span:last-child {
  color: var(--text-secondary);
  font-size: 0.72rem;
  line-height: 1.45;
}

.start-here__card-icon {
  display: grid;
  place-items: center;
  width: 1.35rem;
  height: 1.35rem;
  border-radius: 50%;
  background: var(--accent-bg);
  color: var(--accent-text);
  font-size: 0.65rem;
  font-weight: 800;
}

.start-here__note {
  margin: 0.7rem 0 0;
  color: var(--text-muted);
  font-size: 0.7rem;
}

@media (max-width: 760px) {
  .start-here__grid {
    grid-template-columns: 1fr;
  }
}
</style>
