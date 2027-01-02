<template>
  <div class="guest-auth-page">
    <a class="skip-link" :href="`#${skipTarget}`">{{ skipLabel }}</a>
    <nav class="guest-powered" :aria-label="poweredLabel">
      <a
        class="guest-powered__brand"
        href="https://github.com/RobChaykoski/opencyberrange"
        target="_blank"
        rel="noopener noreferrer"
        :aria-label="brandAriaLabel"
        :title="poweredLabel"
      >
        <span>{{ poweredByLabel }}</span>
        <img src="/ocr-logo-dark.webp" alt="" width="384" height="441" />
        <span>{{ poweredBrandName }}</span>
      </a>
      <span class="guest-powered__divider" aria-hidden="true"></span>
      <a
        class="guest-powered__social"
        href="https://www.linkedin.com/company/swocts"
        target="_blank"
        rel="noopener noreferrer"
        :aria-label="linkedinLabel"
        :title="linkedinLabel"
      >
        <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
          <path d="M20.45 20.45h-3.55v-5.57c0-1.33-.03-3.04-1.85-3.04-1.86 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.47-.9 1.63-1.85 3.36-1.85 3.6 0 4.27 2.37 4.27 5.45v6.29ZM5.34 7.43a2.06 2.06 0 1 1 0-4.12 2.06 2.06 0 0 1 0 4.12ZM7.12 20.45H3.55V9h3.57v11.45Z"/>
        </svg>
      </a>
    </nav>

    <div class="guest-auth-split">
      <main :id="skipTarget" class="guest-auth-panel" tabindex="-1">
        <div class="guest-auth-inner">
          <div class="brand">
            <img
              src="/swocts-cyber-range-mark.webp"
              alt=""
              class="brand-icon"
              width="512"
              height="512"
            />
            <div class="brand-text">
              <h1 class="brand-title">{{ brandTitle }}</h1>
              <p v-if="brandSubtitle" class="brand-subtitle">{{ brandSubtitle }}</p>
            </div>
          </div>
          <slot />
        </div>
      </main>

      <aside class="guest-auth-hero" :aria-label="heroLabel">
        <div class="guest-auth-hero__content">
          <div class="guest-auth-hero__head">
            <span class="guest-auth-hero__kicker">{{ heroKicker }}</span>
            <h2 class="guest-auth-hero__title">{{ heroTitle }}</h2>
            <p class="guest-auth-hero__subtitle">{{ heroSubtitle }}</p>
          </div>
          <slot name="hero" />
          <p v-if="heroNote" class="guest-auth-hero__note">{{ heroNote }}</p>
        </div>
      </aside>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  brandTitle: { type: String, default: 'SWOCTS Cyber Range' },
  brandSubtitle: { type: String, default: '' },
  skipLabel: { type: String, default: 'Skip to form' },
  skipTarget: { type: String, default: 'auth-form' },
  poweredLabel: { type: String, default: 'Powered by OpenCyberRange' },
  poweredByLabel: { type: String, default: 'Powered by' },
  poweredBrandName: { type: String, default: 'OpenCyberRange' },
  linkedinLabel: { type: String, default: 'SWOCTS on LinkedIn' },
  heroLabel: { type: String, default: 'Account help' },
  heroKicker: { type: String, default: '' },
  heroTitle: { type: String, default: '' },
  heroSubtitle: { type: String, default: '' },
  heroNote: { type: String, default: '' },
})

const brandAriaLabel = computed(() => `${props.poweredLabel}: open the OpenCyberRange project`)
</script>

<style scoped>
.guest-auth-page {
  position: relative;
  min-height: 100vh;
}

.guest-powered {
  position: absolute;
  top: 1rem;
  right: 1rem;
  z-index: 3;
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  padding: 0.28rem 0.4rem 0.28rem 0.6rem;
  border: 1px solid rgba(148, 163, 184, 0.22);
  border-radius: 999px;
  background: rgba(15, 23, 42, 0.62);
  box-shadow: 0 6px 20px rgba(2, 6, 23, 0.28);
  -webkit-backdrop-filter: blur(10px);
  backdrop-filter: blur(10px);
}

.guest-powered__brand {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  border-radius: 999px;
  color: #cbd5e1;
  font-size: 0.62rem;
  font-weight: 600;
  text-decoration: none;
  transition: color 0.15s ease;
}

.guest-powered__brand:hover {
  color: #f8fafc;
}

.guest-powered__brand img {
  height: 14px;
  width: auto;
  padding: 1px 3px;
  border-radius: 3px;
  background: #ffffff;
}

.guest-powered__divider {
  width: 1px;
  height: 14px;
  background: rgba(148, 163, 184, 0.28);
}

.guest-powered__social {
  display: grid;
  place-items: center;
  width: 22px;
  height: 22px;
  border-radius: 50%;
  color: #cbd5e1;
  transition: background 0.15s ease, color 0.15s ease;
}

.guest-powered__social:hover {
  background: rgba(56, 189, 248, 0.16);
  color: #e0f2fe;
}

.guest-powered__social svg {
  width: 13px;
  height: 13px;
}

.guest-powered a:focus-visible {
  outline: 2px solid #38bdf8;
  outline-offset: 2px;
}

.guest-auth-split {
  display: grid;
  grid-template-columns: minmax(0, 0.9fr) minmax(0, 1.1fr);
  min-height: 100vh;
}

.guest-auth-panel {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 3rem 2rem;
  background: var(--bg-primary);
}

.guest-auth-panel:focus-visible {
  outline: 3px solid var(--accent);
  outline-offset: -3px;
}

.guest-auth-inner {
  width: 100%;
  max-width: 440px;
}

.brand {
  display: flex;
  align-items: center;
  gap: 0.9rem;
  margin-bottom: 1.75rem;
}

.brand-icon {
  width: 72px;
  height: 72px;
  flex-shrink: 0;
  object-fit: contain;
}

.brand-text {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
}

.brand-title {
  margin: 0;
  color: var(--text-primary);
  font-size: 1.5rem;
  font-weight: 700;
  letter-spacing: -0.025em;
  line-height: 1.2;
}

.brand-subtitle {
  margin: 0;
  color: var(--text-secondary);
  font-size: 1.1rem;
  font-weight: 600;
}

.guest-auth-hero {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  padding: 2.5rem;
  color: #e2e8f0;
  background:
    radial-gradient(circle at 15% 10%, color-mix(in srgb, var(--accent) 28%, transparent), transparent 42%),
    radial-gradient(circle at 90% 80%, color-mix(in srgb, var(--purple) 24%, transparent), transparent 46%),
    #0b1220;
}

.guest-auth-hero::before {
  content: '';
  position: absolute;
  inset: 0;
  background-image: radial-gradient(rgba(255, 255, 255, 0.08) 1px, transparent 1px);
  background-size: 26px 26px;
  pointer-events: none;
}

.guest-auth-hero__content {
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  gap: 1.2rem;
  width: 100%;
  max-width: 460px;
}

.guest-auth-hero__head {
  max-width: 44ch;
}

.guest-auth-hero__kicker {
  display: inline-block;
  margin-bottom: 0.5rem;
  color: #93c5fd;
  font-size: 0.66rem;
  font-weight: 800;
  letter-spacing: 0.14em;
  text-transform: uppercase;
}

.guest-auth-hero__title {
  margin: 0 0 0.6rem;
  color: #f8fafc;
  font-size: clamp(1.45rem, 2.2vw, 2rem);
  line-height: 1.15;
  letter-spacing: -0.025em;
}

.guest-auth-hero__subtitle {
  margin: 0;
  color: #cbd5e1;
  font-size: 0.86rem;
  line-height: 1.55;
}

.guest-auth-hero__note {
  margin: 0;
  color: #94a3b8;
  font-size: 0.68rem;
  line-height: 1.5;
}

@media (max-width: 960px) {
  .guest-auth-split {
    grid-template-columns: 1fr;
  }

  .guest-auth-panel {
    padding: 3rem 1.5rem 2.5rem;
  }

  .guest-auth-hero {
    padding: 2rem 1.5rem;
  }

  .guest-auth-hero__content {
    max-width: 640px;
  }
}

@media (max-width: 640px) {
  .guest-auth-hero {
    display: none;
  }

  .guest-auth-split {
    min-height: 100vh;
    min-height: 100dvh;
  }

  .guest-powered {
    top: 0.6rem;
    right: 0.6rem;
    padding: 0.24rem 0.32rem 0.24rem 0.5rem;
  }

  .guest-powered__brand {
    font-size: 0.58rem;
  }

  .guest-powered__brand img {
    height: 12px;
  }

  .guest-auth-panel {
    padding: 3rem 1rem 2rem;
  }

  .guest-auth-hero {
    padding: 2rem 1rem;
  }

  .brand-icon {
    width: 60px;
    height: 60px;
  }

  .brand-title {
    font-size: 1.3rem;
  }
}

@media (prefers-reduced-motion: reduce) {
  .guest-powered__brand,
  .guest-powered__social {
    transition: none;
  }
}
</style>
