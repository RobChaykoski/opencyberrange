<template>
  <div class="track-page" :class="{ 'track-page--panel-open': activeLab }">
    <!-- Breadcrumb / Back nav -->
    <div class="track-breadcrumb">
      <router-link :to="backLink.to" class="breadcrumb-link">
        <ArrowLeftIcon />
        <span>{{ backLink.label }}</span>
      </router-link>
    </div>

    <div v-if="trackError" class="track-state" role="alert">
      <h1>We could not load this exercise track</h1>
      <p>{{ trackError }}</p>
      <div class="track-state__actions">
        <button type="button" class="btn btn--primary" @click="fetchTrack(route.params.trackSlug)">
          Try again
        </button>
        <router-link to="/exercises" class="btn btn--secondary">Back to exercises</router-link>
      </div>
    </div>

    <!-- Track Header -->
    <div v-if="track" class="track-header" :style="{ '--track-color': track.color }">
      <div class="track-header__left">
        <div class="track-header__icon">
          <component :is="getTrackIcon(track.icon)" />
        </div>
        <div>
          <h1 class="track-header__title">{{ track.name }}</h1>
          <p class="track-header__description">{{ track.description }}</p>
        </div>
      </div>
      <div class="track-header__stats">
        <div class="stat-item">
          <span class="stat-value">{{ track.completed_labs }}</span>
          <span class="stat-label">Completed</span>
        </div>
        <div class="stat-item">
          <span class="stat-value">{{ track.total_labs - track.completed_labs }}</span>
          <span class="stat-label">Remaining</span>
        </div>
        <div class="stat-item">
          <span class="stat-value">{{ track.progress_percent }}%</span>
          <span class="stat-label">Progress</span>
        </div>
      </div>
    </div>

    <!-- Certification pathways -->
    <details v-if="track" class="cert-pathways">
      <summary class="cert-pathways__summary">
        <span class="cert-pathways__icon" aria-hidden="true">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 3 3 8l9 5 9-5-9-5Z"/>
            <path d="M5 10v5c0 2 3.5 4 7 4s7-2 7-4v-5"/>
            <path d="M21 8v6"/>
          </svg>
        </span>
        <span class="cert-pathways__heading">
          <strong>Certification pathways</strong>
          <small>Where {{ track.name }} can take you</small>
        </span>
        <span class="cert-pathways__chevron" aria-hidden="true">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="m6 9 6 6 6-6"/>
          </svg>
        </span>
      </summary>
      <div class="cert-pathways__body">
        <p class="cert-pathways__summary-text">{{ certificationPath.summary }}</p>
        <div class="cert-pathways__grid">
          <section>
            <h3>Start here</h3>
            <ul>
              <li v-for="cert in certificationPath.entry" :key="cert">{{ cert }}</li>
            </ul>
          </section>
          <section>
            <h3>Build on it</h3>
            <ul>
              <li v-for="cert in certificationPath.core" :key="cert">{{ cert }}</li>
            </ul>
          </section>
          <section>
            <h3>Go further</h3>
            <ul>
              <li v-for="cert in certificationPath.advanced" :key="cert">{{ cert }}</li>
            </ul>
          </section>
        </div>
        <p class="cert-pathways__roles">
          <strong>Roles this can lead to:</strong> {{ certificationPath.roles.join(' · ') }}
        </p>
        <div class="cert-pathways__footer">
          <div class="cert-pathways__links">
            <a :href="CERTIFICATION_ROADMAP_URL" target="_blank" rel="noopener noreferrer">
              Security Certification Roadmap (Paul Jerimy)
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>
                <polyline points="15 3 21 3 21 9"/>
                <line x1="10" y1="14" x2="21" y2="3"/>
              </svg>
            </a>
            <a :href="CISO_MINDMAP_URL" target="_blank" rel="noopener noreferrer">
              CISO MindMap 2026 (Rafeeq Rehman)
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>
                <polyline points="15 3 21 3 21 9"/>
                <line x1="10" y1="14" x2="21" y2="3"/>
              </svg>
            </a>
            <a :href="SWOCTS_RESOURCES_URL" target="_blank" rel="noopener noreferrer">
              SWOCTS learning resources
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>
                <polyline points="15 3 21 3 21 9"/>
                <line x1="10" y1="14" x2="21" y2="3"/>
              </svg>
            </a>
          </div>
          <span>Vendor certifications change. Verify requirements with the vendor. This is guidance, not a guarantee of certification or employment.</span>
        </div>
      </div>
    </details>

    <!-- Levels Accordion -->
    <div v-if="track" class="levels-container">
      <div
        v-for="level in track.levels"
        :key="level.id"
        class="level-section"
        :class="{ 'level-section--expanded': expandedLevels.includes(level.id) }"
      >
        <div class="level-header">
          <button
            type="button"
            class="level-header__main"
            :aria-expanded="expandedLevels.includes(level.id)"
            :aria-controls="`level-labs-${level.id}`"
            @click="toggleLevel(level.id)"
          >
            <span class="level-number">{{ level.level_number }}</span>
            <span class="level-info">
              <span class="level-title">{{ level.name }}</span>
              <span class="level-description">{{ level.description }}</span>
            </span>
          </button>
          <div class="level-header__right">
            <button
              v-if="level.is_complete && level.has_quiz"
              class="level-certificate-btn"
              title="Take the optional level quiz"
              @click.stop="openQuiz(level)"
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="10"/>
                <path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/>
                <line x1="12" y1="17" x2="12.01" y2="17"/>
              </svg>
              Quiz
            </button>
            <button
              v-if="level.is_complete"
              class="level-certificate-btn"
              title="Print a certificate for this level"
              @click.stop="openCertificate(level)"
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="8" r="6"/>
                <path d="M8.2 13.3 7 22l5-3 5 3-1.2-8.7"/>
              </svg>
              Certificate
            </button>
            <span class="level-progress">{{ level.completed_labs }}/{{ level.total_labs }}</span>
            <div class="level-progress-ring" :class="{ 'level-progress-ring--complete': level.is_complete }">
              <svg viewBox="0 0 36 36">
                <path
                  class="ring-bg"
                  d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                />
                <path
                  class="ring-fill"
                  :stroke-dasharray="`${level.total_labs > 0 ? (level.completed_labs / level.total_labs * 100) : 0}, 100`"
                  d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                />
              </svg>
            </div>
            <button
              type="button"
              class="level-toggle"
              :aria-expanded="expandedLevels.includes(level.id)"
              :aria-label="`${expandedLevels.includes(level.id) ? 'Collapse' : 'Expand'} ${level.name}`"
              @click.stop="toggleLevel(level.id)"
            >
              <ChevronIcon class="level-chevron" />
            </button>
          </div>
        </div>

        <!-- Labs List -->
        <transition name="slide">
          <div v-if="expandedLevels.includes(level.id)" :id="`level-labs-${level.id}`" class="labs-list">
            <div
              v-for="lab in level.labs"
              :key="lab.id"
              class="lab-row"
              :class="{
                'lab-row--completed': lab.is_completed,
                'lab-row--current': lab.is_current,
                'lab-row--locked': !lab.is_unlocked,
                'lab-row--active': lab.is_active
              }"
            >
              <div class="lab-row__status">
                <span v-if="lab.is_completed" class="status-bar status-bar--completed"></span>
                <PlayCircleIcon v-else-if="lab.is_active" class="status-icon status-icon--active" />
                <TargetIcon v-else-if="lab.is_current" class="status-icon status-icon--current" />
                <LockIcon v-else-if="!lab.is_unlocked" class="status-icon status-icon--locked" />
                <CircleIcon v-else class="status-icon status-icon--available" />
              </div>

              <div class="lab-row__content">
                <h4 class="lab-row__title">
                  <button
                    v-if="lab.is_unlocked || lab.is_completed"
                    type="button"
                    class="lab-row__title-btn"
                    @click="selectLab(lab)"
                  >
                    {{ lab.name }}
                  </button>
                  <span v-else>{{ lab.name }}</span>
                  <span v-if="isDrill(lab)" class="drill-badge">Drill</span>
                  <span
                    v-if="lab.counts_toward_certificate === false"
                    class="bonus-badge"
                    title="Optional for the level certificate"
                  >Bonus</span>
                  <span
                    v-if="lab.requires_kvm && !kvmAvailable"
                    class="kvm-badge"
                    title="Uses a shared Windows VM; this server has no KVM hardware virtualization"
                  >Needs KVM host</span>
                </h4>
                <p v-if="lab.scenario_brief" class="lab-row__scenario-brief">{{ lab.scenario_brief }}</p>
                <div class="lab-row__meta">
                  <span v-if="lab.chapter_label" class="lab-chapter">{{ lab.chapter_label }}</span>
                  <span class="lab-difficulty" :class="`lab-difficulty--${lab.difficulty}`">
                    {{ lab.difficulty }}
                  </span>
                  <span class="lab-duration">
                    <ClockIcon />
                    {{ lab.duration_minutes }} min
                  </span>
                  <span v-if="lab.is_completed" class="lab-status lab-status--completed">Completed</span>
                  <span v-else-if="lab.is_active" class="lab-status lab-status--active">In progress</span>
                  <span v-else-if="lab.is_current" class="lab-status lab-status--current">Next up</span>
                  <span v-else-if="!lab.is_unlocked" class="lab-status lab-status--locked">Locked</span>
                  <span
                    v-if="lab.contract_status && ['stale', 'overdue', 'changes_requested'].includes(lab.contract_status.status)"
                    class="lab-status lab-status--contract"
                    :title="`Competency mapping is ${lab.contract_status.status.replace('_', ' ')}`"
                  >
                    Mapping review
                  </span>
                  <button
                    v-if="lab.slug"
                    type="button"
                    class="knowledge-check-link"
                    title="Optional benchmark; most useful after the exercise"
                    @click.stop="openKnowledgeCheck(lab)"
                  >
                    Knowledge check
                  </button>
                  <span v-for="tool in lab.tools?.slice(0, 3)" :key="tool" class="lab-tool">
                    {{ tool }}
                  </span>
                </div>
              </div>

              <div class="lab-row__actions">
                <button
                  v-if="lab.workbook && workbookOpenable(lab.workbook)"
                  @click.stop="openWorkbookForLab(lab)"
                  class="btn btn--workbook-sm btn--sm workbook-btn-row"
                  title="Open walkthrough in new tab"
                >
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="btn-icon">
                    <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/>
                    <path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>
                  </svg>
                  Workbook
                </button>
                <button
                  v-if="lab.is_active"
                  @click.stop="openActiveLab(lab)"
                  class="btn btn--secondary btn--sm"
                >
                  Continue
                </button>
                <button
                  v-if="lab.is_active"
                  @click.stop="stopLab"
                  class="btn btn--danger btn--sm"
                >
                  Stop
                </button>
                <button
                  v-else-if="lab.is_completed"
                  @click.stop="viewLab(lab)"
                  class="btn btn--secondary btn--sm"
                >
                  Review
                </button>
                <span
                  v-else-if="lab.requires_kvm && !kvmAvailable"
                  class="locked-text"
                  title="Uses a shared Windows VM; this server has no KVM hardware virtualization"
                >
                  Unavailable on this server
                </span>
                <button
                  v-else-if="lab.is_unlocked"
                  @click.stop="launchLab(lab)"
                  class="btn btn--secondary btn--sm"
                  :disabled="hasActiveLab && !lab.is_active"
                >
                  Launch
                </button>
                <span v-else class="locked-text">
                  Complete previous exercise
                </span>
              </div>
            </div>
          </div>
        </transition>
      </div>
    </div>

    <!-- Active Lab Panel -->
    <transition name="slide-up">
      <div v-if="activeLab" class="active-lab-panel" :class="{ 'active-lab-panel--workspace': workspaceMode }">
        <div v-if="stoppingLab" class="exercise-stopping" role="status" aria-live="assertive">
          <span class="exercise-stopping__spinner" aria-hidden="true"></span>
          <strong>Stopping the exercise…</strong>
          <p>Closing the desktop and releasing the lab. This can take up to a minute.</p>
        </div>
        <div class="active-lab-panel__header" :style="{ '--track-color': track?.color }">
          <div class="active-lab-panel__title-group">
            <h2>{{ activeLab.lab.name }}</h2>
            <span v-if="activeLab.lab.exam_mode" class="exam-badge">Exam</span>
            <span v-if="activeLab.session" class="active-badge">Active</span>
            <span v-else-if="activeLab.lab.is_completed" class="completed-badge">Completed</span>
            <details class="lab-tools-menu">
              <summary class="btn btn--secondary btn--sm">Tools</summary>
              <div class="lab-tools-menu__items">
                <button
                  type="button"
                  class="btn btn--secondary btn--sm"
                  @click="openKnowledgeCheck(activeLab.lab)"
                >
                  Knowledge check
                </button>
                <button
                  type="button"
                  class="btn btn--secondary btn--sm"
                  @click="toggleTool('cyberchef')"
                >
                  CyberChef
                </button>
                <button
                  type="button"
                  class="btn btn--secondary btn--sm"
                  @click="toggleTool('otscan')"
                >
                  OT Scan
                </button>
                <button
                  type="button"
                  class="btn btn--secondary btn--sm"
                  @click="toggleTool('attacknavigator')"
                >
                  ATT&amp;CK
                </button>
                <button
                  type="button"
                  class="btn btn--secondary btn--sm"
                  @click="toggleTool('zap')"
                >
                  ZAP
                </button>
                <button
                  type="button"
                  class="btn btn--secondary btn--sm"
                  @click="toggleTool('nuclei')"
                >
                  Nuclei
                </button>
              </div>
            </details>
            <button
              v-if="activeLab.session"
              @click="stopLab"
              class="btn btn--danger btn--sm"
              :disabled="stoppingLab"
            >
              {{ stoppingLab ? 'Stopping...' : 'Stop Exercise' }}
            </button>
            <template v-else>
              <div class="launch-buttons">
                <button @click="startExercise" class="btn btn--primary btn--sm" :disabled="launchingLab">
                  {{ launchingLab && !launchingImage ? 'Starting...' : 'Start Exercise' }}
                </button>
              </div>
            </template>
            <button
              @click="exitExercise"
              class="btn btn--secondary btn--sm"
              title="Return to your current exercise tab; the lab keeps running"
            >Exit</button>
          </div>
          <div
            v-if="contractNotice"
            class="contract-notice"
            :class="`contract-notice--${contractNotice.kind}`"
            role="status"
          >
            <strong>{{ contractNotice.title }}</strong>
            <span>{{ contractNotice.body }}</span>
          </div>
          <div v-if="activeLab.session" class="active-lab-panel__timer-section">
            <div class="active-lab-panel__timer" :class="{ 'timer--warning': isExpiringSoon, 'timer--paused': activeLab.session.is_paused }">
              <ClockIcon />
              {{ activeLab.session.is_paused ? 'Paused' : timeRemaining }}
            </div>
            <button
              v-if="activeLab.session.is_paused"
              @click="resumeSession"
              class="btn btn--primary btn--sm"
              :disabled="resumingClock"
              title="Resume the exercise clock and credit the paused time"
            >
              {{ resumingClock ? 'Resuming...' : 'Resume' }}
            </button>
            <button
              v-else
              @click="pauseSession"
              class="btn btn--secondary btn--sm"
              :disabled="pausingClock"
              title="Pause the exercise clock with a reason"
            >
              {{ pausingClock ? 'Pausing...' : 'Pause' }}
            </button>
            <button
              @click="extendSession"
              class="btn btn--secondary btn--sm extend-btn"
              :disabled="extendingSession"
              title="Add 1 hour to your session"
            >
              {{ extendingSession ? 'Extending...' : '+1 Hour' }}
            </button>
          </div>
          <button @click="exitExercise" class="close-btn" aria-label="Exit exercise panel; the lab keeps running">
            <XIcon />
          </button>
        </div>

        <!-- Context notice (e.g. another exercise is already running) -->
        <div v-if="panelNotice" class="panel-banner panel-banner--info" role="status">
          <div class="panel-banner__text">{{ panelNotice }}</div>
          <div class="panel-banner__actions">
            <button class="btn btn--secondary btn--sm" @click="panelNotice = ''">Dismiss</button>
          </div>
        </div>

        <!-- Session expiry notice: shown instead of silently closing the panel -->
        <div v-if="sessionExpired" class="panel-banner panel-banner--expired" role="alert">
          <div class="panel-banner__text">
            <strong>Your session expired.</strong>
            The lab environment was shut down when the timer reached zero. Completed flags are saved,
            but anything left inside the lab machines is gone. Relaunch to keep working.
          </div>
          <div class="panel-banner__actions">
            <button
              class="btn btn--primary btn--sm"
              :disabled="launchingLab"
              @click="relaunchExpiredSession"
            >
              {{ launchingLab ? 'Relaunching...' : 'Relaunch Exercise' }}
            </button>
            <button class="btn btn--secondary btn--sm" @click="sessionExpired = false">Dismiss</button>
          </div>
        </div>

        <!-- Still preparing: the instructor has not pushed the lab image yet.
             This is not a student error, so show a calm status banner with no
             "relaunch" action that cannot help. -->
        <div
          v-if="labPreparing"
          class="panel-banner panel-banner--preparing"
          role="status"
        >
          <div class="panel-banner__text">
            <strong>This lab is still being prepared by your instructor.</strong>
            Try again in a few minutes. There is nothing you need to fix; your
            instructor is finishing the environment setup.
          </div>
          <div class="panel-banner__actions">
            <button
              class="btn btn--secondary btn--sm"
              @click="labPreparing = false; spawnError = ''"
            >
              Dismiss
            </button>
          </div>
        </div>

        <!-- Errored session recovery: shown when a launch fails or the session errored -->
        <div
          v-if="!labPreparing && (spawnError || activeLab.session?.status === 'error')"
          class="panel-banner panel-banner--error"
          role="alert"
        >
          <div class="panel-banner__text">
            <strong>The lab environment hit an error.</strong>
            {{ spawnError || 'The last launch attempt failed.' }}
            Clear and Relaunch stops any active session, then starts a fresh environment.
            If it fails again, contact your instructor.
          </div>
          <div class="panel-banner__actions">
            <button
              class="btn btn--primary btn--sm"
              :disabled="launchingLab"
              @click="retryLaunch"
            >
              {{ launchingLab ? 'Starting...' : 'Clear and Relaunch' }}
            </button>
            <button class="btn btn--secondary btn--sm" @click="spawnError = ''">Dismiss</button>
          </div>
        </div>

        <p v-if="stopError" class="stop-error" role="alert">{{ stopError }}</p>

        <!-- Quick reaction: only after the exercise is completed. -->
        <div
          v-if="!isAdminUser && activeLab.lab.is_completed"
          class="exercise-reaction-bar"
          aria-label="Exercise feedback"
        >
          <div class="exercise-reaction-bar__text">
            <strong>Was this exercise useful?</strong>
            <span>Your instructor sees totals, not your name.</span>
          </div>
          <div class="exercise-reaction-bar__actions" role="group" aria-label="Exercise feedback">
            <button
              type="button"
              class="exercise-reaction__btn"
              :class="{ 'exercise-reaction__btn--active': reaction === 'like' }"
              :aria-pressed="reaction === 'like'"
              :disabled="reactionSaving"
              @click="setReaction('like')"
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M7 10v11"/>
                <path d="M15 5.5 13.5 10H19a2 2 0 0 1 2 2.3l-1.2 6A2.4 2.4 0 0 1 17.4 20H7V10l4.6-7a1.7 1.7 0 0 1 3.4 2.5Z"/>
              </svg>
              Like
            </button>
            <button
              type="button"
              class="exercise-reaction__btn"
              :class="{ 'exercise-reaction__btn--active': reaction === 'dislike' }"
              :aria-pressed="reaction === 'dislike'"
              :disabled="reactionSaving"
              @click="setReaction('dislike')"
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M17 14V3"/>
                <path d="M9 18.5 10.5 14H5a2 2 0 0 1-2-2.3l1.2-6A2.4 2.4 0 0 1 6.6 4H17v10l-4.6 7a1.7 1.7 0 0 1-3.4-2.5Z"/>
              </svg>
              Dislike
            </button>
            <span
              v-if="reactionMessage"
              class="exercise-reaction__message"
              :class="{ 'exercise-reaction__message--error': reactionError }"
              role="status"
            >
              {{ reactionMessage }}
            </span>
          </div>
        </div>

        <div class="active-lab-panel__body" :class="{ 'active-lab-panel__body--workspace': workspaceMode }">
          <nav v-if="isMobile && workspaceTab === 'exercise'" class="active-lab-jump" aria-label="Exercise sections">
            <button type="button" @click="scrollToLabSection('lab-briefing')">Briefing</button>
            <button type="button" @click="scrollToLabSection('lab-targets')">Targets</button>
            <button type="button" @click="scrollToLabSection('lab-flag')">Flag</button>
            <button
              v-if="!activeLab?.lab?.exam_materials_hidden"
              type="button"
              @click="scrollToLabSection('lab-hints')"
            >Hints</button>
          </nav>
          <nav
            v-if="workspaceMode && !wideWorkspace"
            class="workspace-tabs"
            role="tablist"
            tabindex="-1"
            aria-label="Exercise workspace"
            @keydown.left.prevent="focusWorkspaceTab(-1)"
            @keydown.right.prevent="focusWorkspaceTab(1)"
          >
            <button
              type="button"
              id="workspace-tab-desktop"
              role="tab"
              aria-controls="workspace-panel-desktop"
              :aria-selected="workspaceTab === 'desktop'"
              :class="['workspace-tabs__tab', { 'workspace-tabs__tab--active': workspaceTab === 'desktop' }]"
              @click="workspaceTab = 'desktop'"
            >
              Desktop
            </button>
            <button
              type="button"
              id="workspace-tab-briefing"
              role="tab"
              aria-controls="workspace-panel-briefing"
              :aria-selected="workspaceTab === 'briefing'"
              :class="['workspace-tabs__tab', { 'workspace-tabs__tab--active': workspaceTab === 'briefing' }]"
              @click="workspaceTab = 'briefing'"
            >
              Briefing
            </button>
            <button
              type="button"
              id="workspace-tab-exercise"
              role="tab"
              aria-controls="workspace-panel-exercise"
              :aria-selected="workspaceTab === 'exercise'"
              :class="['workspace-tabs__tab', { 'workspace-tabs__tab--active': workspaceTab === 'exercise' }]"
              @click="workspaceTab = 'exercise'"
            >
              Flag &amp; help
            </button>
            <button
              v-if="!activeLab?.lab?.exam_materials_hidden"
              type="button"
              id="workspace-tab-workbook"
              role="tab"
              aria-controls="workspace-panel-workbook"
              :aria-selected="workspaceTab === 'workbook'"
              :class="['workspace-tabs__tab', { 'workspace-tabs__tab--active': workspaceTab === 'workbook' }]"
              @click="workspaceTab = 'workbook'"
            >
              Workbook
            </button>
          </nav>
          <router-link
            v-if="workspaceMode && activeLab?.lab?.id"
            :to="`/labs/${activeLab.lab.id}/submission`"
            class="workspace-tabs__notebook-link"
            title="Open the evidence notebook for this exercise"
          >
            Evidence notebook
          </router-link>
          <div
            v-if="workspaceMode && isBeginnerLab && !wideWorkspace && activeLab?.lab?.workbook && !activeLab?.lab?.exam_materials_hidden"
            class="beginner-workbook-callout"
          >
            <div>
              <strong>New to this exercise?</strong>
              <p>
                Follow the workbook walkthrough, one step at a time. On a wide
                screen it stays open beside the desktop.
              </p>
            </div>
            <button type="button" class="btn btn--secondary btn--sm" @click="focusWorkbook">
              Open workbook
            </button>
          </div>
          <div
            ref="workspaceGrid"
            class="active-lab-grid"
            :style="workspaceGridStyle"
            :class="{
              'active-lab-grid--workspace': workspaceMode,
              'active-lab-grid--tabs': workspaceMode && !wideWorkspace,
              'active-lab-grid--workbook-expanded': workbookExpanded,
              'active-lab-grid--no-workbook': !activeLab.lab.workbook,
            }"
          >
            <!-- RangeBox workspace frame (desktop only) -->
            <section
              v-if="isRangeBoxActive && !isMobile"
              v-show="wideWorkspace || workspaceTab === 'desktop'"
              id="workspace-panel-desktop"
              role="tabpanel"
              aria-labelledby="workspace-tab-desktop"
              class="panel-section panel-section--rangebox"
              aria-label="RangeBox desktop"
            >
              <div class="workspace-rangebox">
                <RangeBox
                  :session-id="rangeboxSessionId"
                  :image-name="activeRangeboxImage"
                  :show-timer="false"
                />
              </div>
            </section>

            <!-- Desktop tab when RangeBox is unavailable, popped out, or on mobile -->
            <section
              v-if="wideWorkspace ? !isRangeBoxActive : (workspaceTab === 'desktop' && (!isRangeBoxActive || isMobile))"
              id="workspace-panel-desktop"
              role="tabpanel"
              aria-labelledby="workspace-tab-desktop"
              class="panel-section panel-section--desktop-fallback"
              aria-label="Desktop"
            >
              <div class="desktop-fallback">
                <template v-if="isRangeBoxActive && isMobile">
                  <h3 class="section-title">RangeBox on your phone</h3>
                  <p>
                    Open the full-screen phone workspace with touch-sized controls and a
                    docked flag form. Turn your phone sideways for a wider desktop view.
                  </p>
                  <router-link
                    :to="{ path: '/rangebox', query: { session: rangeboxSessionId, mobile: 'true' } }"
                    class="btn btn--primary btn--sm"
                  >
                    Open phone workspace
                  </router-link>
                </template>
                <template v-else-if="activeLab.session">
                  <h3 class="section-title">Connect to this lab over the VPN</h3>
                  <p>
                    This exercise runs on the isolated lab network. Connect with the VPN,
                    then use your own terminal and tools.
                  </p>
                  <p v-if="activeLab.session.network_subnet" class="desktop-fallback__meta">
                    Lab subnet: <code>{{ activeLab.session.network_subnet }}</code>
                  </p>
                  <router-link to="/vpn-setup" class="btn btn--secondary btn--sm">
                    Open VPN Setup
                  </router-link>
                </template>
                <template v-else>
                  <h3 class="section-title">Choose how to work</h3>
                  <p>
                    RangeBox is a full Linux desktop in this browser tab; no VPN setup
                    needed. VPN uses your own terminal and tools on this machine.
                  </p>
                  <div class="launch-choice">
                    <button
                      type="button"
                      class="btn btn--primary btn--sm"
                      :disabled="launchingLab"
                      @click="startExercise"
                    >
                      {{ launchingLab ? 'Starting...' : panelRangeboxLabel }}
                    </button>
                    <button
                      type="button"
                      class="btn btn--secondary btn--sm"
                      :disabled="launchingLab"
                      @click="launchWithImage(null)"
                    >
                      Start with VPN
                    </button>
                  </div>
                  <details class="launch-help">
                    <summary>First time here?</summary>
                    <ul>
                      <li>
                        Work in the <strong>RangeBox desktop</strong>, not your own
                        laptop. It is already on the lab network.
                      </li>
                      <li>
                        Open the <strong>Desktop</strong> tab and type commands into the
                        terminal inside it.
                      </li>
                      <li>
                        Target <strong>hostnames</strong> are listed in the
                        <strong>Briefing</strong> tab. A flag looks like
                        <code>OCR{...}</code> and is submitted in the
                        <strong>Flag</strong> section.
                      </li>
                    </ul>
                  </details>
                </template>
              </div>
            </section>

            <!-- Briefing tab: the same read-only component as the pop-out. -->
            <section
              v-if="!wideWorkspace"
              v-show="workspaceTab === 'briefing'"
              id="workspace-panel-briefing"
              role="tabpanel"
              aria-labelledby="workspace-tab-briefing"
              class="panel-section panel-section--briefing"
              aria-label="Exercise briefing"
            >
              <ExerciseBrief
                :lab="activeLab.lab"
                :track="activeLab.track"
                :level="activeLab.level"
                :hostnames="activeLab.hostnames || []"
                :hints="receivedHints"
                :workbook-url="activeWorkbookUrl || ''"
                @open-workbook="openWorkbook"
                @pop-out="openBriefingPopout"
              />
            </section>

            <div
              v-show="wideWorkspace || !workspaceMode || workspaceTab === 'exercise'"
              id="workspace-panel-exercise"
              role="tabpanel"
              aria-labelledby="workspace-tab-exercise"
              class="lab-details"
              :class="{ 'lab-details--workspace': workspaceMode }"
            >
            <!-- Sticky workspace context: subnet, targets, hints -->
            <div
              v-if="workspaceMode && activeLab.session"
              class="workspace-context"
              aria-label="Workspace context"
            >
              <span class="workspace-context__label">Subnet</span>
              <CopyCode :value="activeLab.session.network_subnet || ''" label="subnet" />
              <CopyCode
                v-for="t in activeLab.target_ips || []"
                :key="t.id"
                :value="t.ip"
                :label="t.label || t.id || 'target IP'"
              />
              <span class="workspace-context__hints">
                {{ receivedHints.length }} / {{ activeLab.lab.hints?.length || 0 }} hints
              </span>
              <span class="workspace-context__actions" role="group" aria-label="Exercise shortcuts">
                <button
                  v-if="!activeLab.lab.is_completed"
                  type="button"
                  class="btn btn--primary btn--sm"
                  @click="openFlagPanel"
                >
                  Submit flag
                </button>
                <button
                  type="button"
                  class="btn btn--secondary btn--sm"
                  @click="openWorkspaceHelp"
                >
                  Stuck? Get help
                </button>
              </span>
            </div>
            <!-- Scenario (spans full width of grid) -->
            <div v-if="activeLab.lab.scenario" id="lab-briefing" class="panel-section panel-section--full panel-section--scenario">
              <h3 class="section-title">
                <TargetIcon />
                Scenario
              </h3>
              <!-- security-delta: allow Vue v-html (DOMPurify.sanitize) -->
              <div class="scenario-content" :class="{ 'scenario-content--clamped': !scenarioExpanded }" v-html="renderScenario(activeLab.lab.scenario)"></div>
              <button
                v-if="wideWorkspace"
                type="button"
                class="panel-disclosure__toggle"
                @click="openBriefingPopout"
              >
                Pop out briefing
              </button>
              <button
                type="button"
                class="panel-disclosure__toggle"
                :aria-expanded="scenarioExpanded ? 'true' : 'false'"
                @click="scenarioExpanded = !scenarioExpanded"
              >
                {{ scenarioExpanded ? 'Show less' : 'Read full briefing' }}
              </button>
            </div>
            <!-- Learning outcomes -->
            <details class="panel-disclosure">
              <summary class="panel-disclosure__summary">
                <span>By completion students will be able to</span>
                <span class="panel-disclosure__count">{{ activeLab.lab.objectives?.length || 0 }}</span>
              </summary>
              <ul class="objectives-list">
                <li v-for="(obj, idx) in activeLab.lab.objectives" :key="idx">
                  {{ obj }}
                </li>
              </ul>
            </details>

            <!-- MITRE ATT&CK mapping -->
            <details v-if="activeLab.lab.mitre_attack?.length" class="panel-disclosure">
              <summary class="panel-disclosure__summary">
                <span>MITRE ATT&amp;CK</span>
                <span class="panel-disclosure__count">{{ activeLab.lab.mitre_attack.length }}</span>
              </summary>
              <div class="mitre-list">
                <div
                  v-for="(mapping, idx) in activeLab.lab.mitre_attack"
                  :key="`${mapping.technique || 'technique'}-${idx}`"
                  class="mitre-item"
                >
                  <div class="mitre-item__head">
                    <span class="mitre-tactic">{{ mapping.tactic }}</span>
                    <span class="mitre-technique">
                      {{ mapping.technique }}<template v-if="mapping.technique_name"> &middot; {{ mapping.technique_name }}</template>
                    </span>
                  </div>
                  <p v-if="mapping.detection" class="mitre-detection">
                    <strong>Detection opportunity:</strong> {{ mapping.detection }}
                  </p>
                </div>
              </div>
            </details>

            <!-- ICS Techniques (ATT&CK for ICS) -->
            <details v-if="activeLab.lab.ics_techniques && activeLab.lab.ics_techniques.length" class="panel-disclosure">
              <summary class="panel-disclosure__summary">
                <span>ATT&amp;CK for ICS</span>
                <span class="panel-disclosure__count">{{ activeLab.lab.ics_techniques.length }}</span>
              </summary>
              <div class="ics-tech-list">
                <span
                  v-for="(tech, idx) in activeLab.lab.ics_techniques"
                  :key="tech.technique_id ? `${tech.technique_id}-${idx}` : idx"
                  class="ics-tech-chip"
                  :class="`ics-tech-chip--${tech.tactic || 'other'}`"
                  :title="tech.note || ''"
                >
                  <span v-if="tech.tactic" class="ics-tech-chip__tactic">{{ tech.tactic }}</span>
                  <span class="ics-tech-chip__label">
                    <span class="ics-tech-chip__id">{{ tech.technique_id }}</span>
                    <span v-if="tech.technique_name" class="ics-tech-chip__name">- {{ tech.technique_name }}</span>
                  </span>
                </span>
              </div>
            </details>

            <!-- Lab Network (only shown when exercise is running) -->
            <div v-if="activeLab.session" id="lab-targets" class="panel-section">
              <h3 class="section-title">
                <ServerIcon />
                Exercise Network
              </h3>
              <div class="network-info network-info--prominent">
                <span class="network-label">Subnet:</span>
                <CopyCode :value="activeLab.session.network_subnet || ''" label="subnet" />
              </div>
              <LabAccessDiagram
                :session="activeLab.session"
                :targets="activeLab.target_ips || []"
                :devices="activeLab.lab.devices || []"
              />
              <div v-if="activeLab.target_ips && activeLab.target_ips.length > 0" class="target-ips">
                <div class="target-ips-heading">Your targets:</div>
                <ul class="target-ip-list">
                  <li v-for="t in activeLab.target_ips" :key="t.id" class="target-ip-row">
                    <span class="target-ip-label">{{ t.label || t.id }}</span>
                    <CopyCode :value="t.ip" :label="t.label || t.id || 'target IP'" />
                  </li>
                </ul>
              </div>
              <p v-else class="network-hint">Scan the network to discover target machines.</p>
            </div>

            <!-- Hostnames -->
            <details v-if="activeLab.hostnames && activeLab.hostnames.length > 0" class="panel-disclosure">
              <summary class="panel-disclosure__summary">
                <span>Target hostnames</span>
                <span class="panel-disclosure__count">{{ activeLab.hostnames.length }}</span>
              </summary>
              <div class="hostnames-list">
                <div v-for="(hostname, idx) in activeLab.hostnames" :key="idx" class="hostname-item">
                  <div class="hostname-name">{{ hostname.hostname }}</div>
                  <div v-if="hostname.description" class="hostname-desc">{{ hostname.description }}</div>
                </div>
              </div>
              <p class="hostname-dns-note">Lab DNS resolves these names automatically inside RangeBox.</p>
              <div class="hosts-file-section">
                <p class="hosts-file-hint">
                  <template v-if="activeLab.hostnames.some(h => h.ip)">
                    Connecting over VPN? If your own machine does not resolve <code>.lab</code> names, add these lines to <code>/etc/hosts</code>:
                  </template>
                  <template v-else>
                    Connecting over VPN? After scanning, add discovered IPs to <code>/etc/hosts</code>:
                  </template>
                </p>
                <pre class="hosts-file-content">{{ hostsFileContent }}</pre>
                <CopyCode :value="hostsFileContent" label="hosts file lines" />
              </div>
            </details>

            <!-- Workbook -->
            <details v-if="activeLab.lab.workbook && !workspaceMode" class="panel-disclosure">
              <summary class="panel-disclosure__summary">
                <span>Workbook walkthrough</span>
              </summary>
              <p class="workbook-hint">Step-by-step walkthrough for this exercise.</p>
              <p v-if="!workbookOpenable(activeLab?.lab?.workbook)" class="workbook-hint workbook-hint--unavailable">
                This exercise's walkthrough lives in a course workbook. Open the
                exercise from the course to read it.
              </p>
              <button
                @click="openWorkbook"
                :disabled="!workbookOpenable(activeLab?.lab?.workbook)"
                class="btn btn--workbook"
              >
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="btn-icon">
                  <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/>
                  <path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>
                </svg>
                Open Workbook
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="btn-icon btn-icon--external">
                  <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>
                  <polyline points="15 3 21 3 21 9"/>
                  <line x1="10" y1="14" x2="21" y2="3"/>
                </svg>
              </button>
            </details>

            <!-- Flag Submission (hidden for in-app triage exercises, which are scored, not flag-based) -->
            <div class="panel-section panel-section--full flag-panel" id="lab-flag">
              <div class="flag-panel__head">
                <h3 class="section-title">
                  <FlagIcon />
                  Submit the flag
                </h3>
                <div class="flag-panel__meta">
                  <span id="lab-flag-help">Flag <code>OCR{...}</code> · paste from the desktop, then press Enter.</span>
                  <button
                    type="button"
                    class="flag-panel__hint-link"
                    @click="scrollToLabSection('lab-hints')"
                  >
                    Need a hint?
                  </button>
                </div>
              </div>
              <div class="flag-form">
                <input
                  v-model="flagInput"
                  type="text"
                  id="lab-flag-input"
                  aria-label="Flag"
                  aria-describedby="lab-flag-help"
                  placeholder="OCR{your_flag_here}"
                  class="flag-input"
                  autocomplete="off"
                  autocapitalize="off"
                  autocorrect="off"
                  spellcheck="false"
                  :class="{ 'flag-input--error': flagError, 'flag-input--success': flagSuccess }"
                  @paste="onFlagPaste"
                  @keyup.enter="submitFlag"
                />
                <button
                  type="button"
                  class="btn btn--secondary flag-paste"
                  :disabled="submittingFlag"
                  @click="pasteFlagFromClipboard"
                >
                  Paste
                </button>
                <button
                  @click="submitFlag"
                  class="btn btn--primary flag-submit"
                  :disabled="submittingFlag || !flagInput.trim()"
                >
                  {{ submittingFlag ? 'Checking...' : 'Submit' }}
                </button>
              </div>
              <p v-if="flagPasteNote" class="flag-paste-note" role="status">{{ flagPasteNote }}</p>
              <p class="flag-guidance">
                Format <code>OCR{example_text}</code>, case sensitive. Submit the whole value.
              </p>
              <p v-if="activeLab.session" class="flag-autostop-warning">
                A correct flag stops the lab a few seconds later. Save your notes first.
              </p>
              <p v-if="flagMessage" :class="['flag-message', flagSuccess ? 'flag-message--success' : 'flag-message--error']" role="status">
                {{ flagMessage }}
              </p>
              <p v-if="flagSuccess && flagStoppedSession" class="flag-message flag-message--success">
                Your lab environment is shutting down and this panel will close in a moment.
              </p>
              <details class="review-request panel-disclosure">
                <summary class="panel-disclosure__summary">
                  <span>Think the result is wrong?</span>
                </summary>
                <p class="review-request__note">
                  Results are produced by deterministic flag matching. An instructor
                  can review the attempt.
                </p>
                <div class="review-request__actions">
                  <button
                    type="button"
                    class="btn btn--secondary btn--sm"
                    :disabled="reviewBusy || reviewRequest?.status === 'pending'"
                    @click="requestHumanReview"
                  >
                    {{ reviewRequest?.status === 'pending' ? 'Review pending' : 'Request human review' }}
                  </button>
                  <span v-if="reviewRequest && reviewRequest.status !== 'pending'" class="review-request__status">
                    {{ reviewRequest.status }}
                    <template v-if="reviewRequest.decision_note"> · {{ reviewRequest.decision_note }}</template>
                  </span>
                </div>
                <p v-if="reviewMessage" class="review-request__message">{{ reviewMessage }}</p>
              </details>
              <ReportIssue
                :lab-slug="activeLab.lab.slug"
                :step="workspaceTab === 'desktop' ? 'workspace' : workspaceTab"
              />
              <StuckHelp
                id="lab-help"
                :lab-slug="activeLab.lab.slug"
                :step="workspaceTab === 'desktop' ? 'workspace' : workspaceTab"
                :journey-stage="activeLab.lab.slug === 'linux-1-1-ssh-service-detection' ? 'first-lab' : 'exercise'"
              />
            </div>

            <!-- Hints -->
            <div class="panel-section panel-section--full" id="lab-hints">
              <h3 class="section-title">
                <LightbulbIcon />
                Hints
                <span class="hint-count">({{ activeLab.lab.hints_used }}/{{ activeLab.lab.hints_total || activeLab.lab.hints_available }} used)</span>
              </h3>
              <div v-for="(hint, index) in receivedHints" :key="index" class="hint-box">
                <div class="hint-number">Hint {{ hint.number }}</div>
                <!-- security-delta: allow Vue v-html (DOMPurify.sanitize) -->
                <div v-html="renderMarkdown(hint.text)"></div>
              </div>
              <div v-if="hintMessage" class="hint-message">{{ hintMessage }}</div>
              <button
                v-if="(activeLab.lab.hints_total || activeLab.lab.hints_available) > activeLab.lab.hints_used || hintMessage"
                @click="requestHint"
                class="btn btn--secondary btn--sm"
                :disabled="requestingHint || hintUnlockSeconds > 0"
              >
                {{ requestingHint ? 'Loading...' : (hintUnlockSeconds > 0 ? 'Waiting...' : 'Request Hint') }}
              </button>
              <p v-else-if="receivedHints.length === 0 && !hintMessage" class="no-hints">
      No hints are available yet. Re-read the workbook steps, or use the help option above if a step is unclear.
    </p>
            </div>
            </div>

            <!-- Workbook workspace frame -->
            <section
              v-if="activeLab.lab.workbook"
              v-show="wideWorkspace || workspaceTab === 'workbook'"
              id="workspace-panel-workbook"
              role="tabpanel"
              aria-labelledby="workspace-tab-workbook"
              class="panel-section panel-section--workbook"
              aria-label="Exercise workbook"
            >
              <div class="workspace-frame__head">
                <h3 class="section-title">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="section-icon">
                    <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/>
                    <path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>
                  </svg>
                  Workbook
                </h3>
                <div class="workspace-frame__actions">
                  <button
                    v-if="wideWorkspace"
                    type="button"
                    class="btn btn--secondary btn--sm"
                    @click="workbookExpanded = !workbookExpanded"
                    :aria-pressed="workbookExpanded"
                  >
                    {{ workbookExpanded ? 'Shrink workbook' : 'Expand workbook' }}
                  </button>
                  <button
                    v-if="wideWorkspace"
                    type="button"
                    class="btn btn--secondary btn--sm"
                    title="Reset the desktop and workbook divider positions"
                    @click="resetWorkspaceSplit"
                  >
                    Reset layout
                  </button>
                  <span v-if="wideWorkspace" class="workspace-frame__hint">
                    Drag the dividers to resize
                  </span>
                  <button
                    v-if="activeWorkbookUrl"
                    type="button"
                    class="btn btn--secondary btn--sm"
                    @click="openWorkbook"
                  >
                    Open in new tab
                  </button>
                </div>
              </div>
              <div v-if="workbookLoaded && activeWorkbookUrl" class="workspace-workbook">
                <iframe
                  :key="activeWorkbookUrl"
                  :src="activeWorkbookUrl"
                  title="Exercise workbook"
                  loading="lazy"
                  :sandbox="workbookSandbox"
                  referrerpolicy="no-referrer"
                ></iframe>
              </div>
              <div v-else-if="!activeWorkbookUrl" class="workspace-empty">
                This exercise's walkthrough lives in a course workbook. Open the
                exercise from the course to read it.
              </div>
              <div v-else class="workspace-empty">
                The workbook opens when you select this tab.
              </div>
            </section>

            <!-- Resizable workspace dividers (wide screens only). -->
            <div
              v-if="wideWorkspace && activeLab"
              class="workspace-splitter workspace-splitter--vertical"
              role="separator"
              aria-orientation="vertical"
              aria-label="Resize the RangeBox desktop and exercise details"
              :aria-valuenow="Math.round(workspaceLeftPercent)"
              aria-valuemin="35"
              aria-valuemax="80"
              tabindex="0"
              :style="{ left: `calc(${workspaceLeftPercent}% - 0.5rem)` }"
              @pointerdown.prevent="startWorkspaceSplit('vertical', $event)"
              @keydown.left.prevent="adjustWorkspaceSplit('vertical', -4)"
              @keydown.right.prevent="adjustWorkspaceSplit('vertical', 4)"
            ></div>
            <div
              v-if="wideWorkspace && activeLab.lab.workbook"
              class="workspace-splitter workspace-splitter--horizontal"
              role="separator"
              aria-orientation="horizontal"
              aria-label="Resize the workspace and workbook"
              :aria-valuenow="Math.round(effectiveSplitH)"
              aria-valuemin="35"
              aria-valuemax="78"
              tabindex="0"
              :style="{
                top: `calc(${effectiveSplitH}% - 0.5rem)`,
                width: `calc(${workspaceLeftPercent}% - 0.5rem)`,
              }"
              @pointerdown.prevent="startWorkspaceSplit('horizontal', $event)"
              @keydown.up.prevent="adjustWorkspaceSplit('horizontal', -4)"
              @keydown.down.prevent="adjustWorkspaceSplit('horizontal', 4)"
            ></div>
          </div>
        </div>
      </div>
    </transition>

    <!-- Level Quiz Modal (optional, after level completion) -->
    <div v-if="showQuizModal" class="quiz-modal-backdrop" @click.self="closeQuizModal">
      <div class="quiz-modal">
        <div class="quiz-modal__header">
          <h2>{{ quizData?.title || 'Level Quiz' }}</h2>
          <button class="close-btn" @click="closeQuizModal" aria-label="Close quiz">&times;</button>
        </div>
        <p v-if="quizData" class="quiz-modal__meta">
          Passing score: {{ quizData.passing_score }}% &middot; {{ quizData.question_count }} questions
          <span v-if="quizData.best_score !== null"> &middot; Best: {{ quizData.best_score }}%</span>
        </p>

        <div v-if="quizResult" class="quiz-result" :class="quizResult.passed ? 'quiz-result--pass' : 'quiz-result--fail'">
          <strong>{{ quizResult.passed ? 'Passed!' : 'Not passed' }}</strong>
          Score: {{ quizResult.score }}% ({{ quizResult.correct }}/{{ quizResult.total }})
          <p v-if="quizResult.passed" class="quiz-result__note">Your score will appear on your certificate.</p>
        </div>

        <div v-else-if="quizLoading" class="quiz-modal__loading" role="status">
          Loading quiz...
        </div>

        <div v-else-if="quizData" class="quiz-modal__body">
          <QuizQuestionDots
            :total="quizTotal"
            :position="quizPosition"
            :answered-positions="quizAnsweredPositions"
            :disabled="quizSubmitting"
            @jump="goToQuizQuestion"
          />

          <fieldset v-if="currentQuizQuestion" :key="currentQuizQuestion.id" class="quiz-question">
            <legend class="quiz-question__text">
              <span class="quiz-question__number">Question {{ quizPosition }}</span>
              {{ currentQuizQuestion.question }}
            </legend>
            <label
              v-for="(opt, oi) in currentQuizQuestion.options"
              :key="oi"
              class="quiz-option"
              :class="{ 'quiz-option--selected': quizAnswers[quizPosition - 1] === oi }"
            >
              <input
                type="radio"
                :name="'q' + currentQuizQuestion.id"
                :value="oi"
                v-model="quizAnswers[quizPosition - 1]"
              />
              <span>{{ opt }}</span>
            </label>
          </fieldset>

          <QuizNavigation
            :position="quizPosition"
            :total="quizTotal"
            :answered-count="quizAnsweredCount"
            :disabled="quizSubmitting"
            @change="goToQuizQuestion"
          />

          <p v-if="quizPosition >= quizTotal && quizTotal" class="quiz-last-hint">
            You are on the last question. Review your answers, then submit the quiz for your certificate below.
          </p>

          <QuizSubmitPanel
            title="Finished answering?"
            description="Submitting scores this quiz. A passing score is recorded for the level certificate and cannot be changed after submission."
            :warning="quizUnansweredWarning"
            submit-label="Submit quiz for certificate"
            confirm-text="Submit now and record this score?"
            confirm-label="Yes, submit for certificate"
            cancel-label="Keep working"
            :confirming="quizConfirming"
            :submitting="quizSubmitting"
            @update:confirming="quizConfirming = $event"
            @submit="submitQuiz"
          />
        </div>

        <div class="quiz-modal__footer">
          <button v-if="quizResult" class="btn btn--secondary" @click="closeQuizModal">Close</button>
          <button v-else class="btn btn--secondary" @click="closeQuizModal">Cancel attempt</button>
        </div>
      </div>
    </div>

    <!-- Flag capture celebration -->
    <FlagCelebration
      :show="celebrationShow"
      :headline="celebrationHeadline"
      :lab-name="celebrationData.labName"
      :time-seconds="celebrationData.timeSeconds"
      :attempts="celebrationData.attempts"
      :hints-used="celebrationData.hintsUsed"
      :next-label="celebrationData.nextLabel"
      :new-achievements="celebrationAchievements"
      :effect="celebrationEffect"
      @close="handleCelebrationClose"
      @next="handleCelebrationNext"
    />

    <PulseSurveyModal
      :show="pulseShow"
      :lab-id="pendingPulseLab?.id"
      :lab-name="pendingPulseLab?.name || ''"
      :course-id="activeCourseId"
      @done="handlePulseDone"
    />

    <!-- Loading Overlay -->
    <div v-if="loading || spawning" class="loading-overlay" role="status" aria-live="polite">
      <div class="loading-box">
        <div class="spinner"></div>
        <template v-if="spawning">
          <p class="loading-box__status">Starting lab environment... {{ spawnElapsedText }}</p>
          <p class="loading-box__note">
            First launch builds the lab image and can take several minutes.
            Keep this page open; it will refresh on its own when the lab is ready.
          </p>
        </template>
      </div>
    </div>
  </div>

  <ConfirmDialog
    :open="showStopConfirm"
    title="Stop this exercise?"
    :message="`The ${activeLab?.lab?.name || 'exercise'} environment will be torn down. Unsaved work in the desktop is lost.`"
    confirm-label="Stop exercise"
    cancel-label="Keep working"
    busy-label="Stopping..."
    :busy="stoppingLab"
    danger
    @confirm="confirmStopLab"
    @cancel="showStopConfirm = false"
  />
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { hasRole } from '../utils/roles'
import { useMobileView } from '../composables/useMobileView'
import { useConfirm } from '../composables/useConfirm'
import { useToolPanel } from '../composables/useToolPanel'
import { setWikiAuthCookie } from '../utils/wikiAuth'
import { renderLabMarkdown } from '../utils/markdown'
import { resolveWorkbookUrl, workbookSandbox as workbookSandboxFor } from '../utils/workbook'
import axios from '../api/axios'
import { parseApiError } from '../utils/apiErrors'
import { defaultRangeboxImageForLab, rangeboxImageForLab } from '../utils/rangeboxImage'
import ExerciseBrief from '../components/ExerciseBrief.vue'
import ReportIssue from '../components/ReportIssue.vue'
import StuckHelp from '../components/StuckHelp.vue'

// Icons
import { getTrackIcon } from '../components/icons/trackIcons.js'
import ChevronIcon from '../components/icons/ChevronIcon.vue'
import ClockIcon from '../components/icons/ClockIcon.vue'
import LockIcon from '../components/icons/LockIcon.vue'
import TargetIcon from '../components/icons/TargetIcon.vue'
import PlayCircleIcon from '../components/icons/PlayCircleIcon.vue'
import CircleIcon from '../components/icons/CircleIcon.vue'
import XIcon from '../components/icons/XIcon.vue'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import QuizNavigation from '../components/QuizNavigation.vue'
import QuizQuestionDots from '../components/QuizQuestionDots.vue'
import QuizSubmitPanel from '../components/QuizSubmitPanel.vue'
import ServerIcon from '../components/icons/ServerIcon.vue'
import FlagIcon from '../components/icons/FlagIcon.vue'
import LightbulbIcon from '../components/icons/LightbulbIcon.vue'
import ArrowLeftIcon from '../components/icons/ArrowLeftIcon.vue'
import FlagCelebration from '../components/FlagCelebration.vue'
import PulseSurveyModal from '../components/PulseSurveyModal.vue'
import RangeBox from '../components/RangeBox.vue'
import LabAccessDiagram from '../components/LabAccessDiagram.vue'
import CopyCode from '../components/CopyCode.vue'
import { useCelebration } from '../composables/useCelebration'
import { CERTIFICATION_ROADMAP_URL, CISO_MINDMAP_URL, SWOCTS_RESOURCES_URL, getCertificationPath } from '../data/certificationPaths'
// RangeBox opens in a dedicated /rangebox tab (not embedded)

const route = useRoute()
const router = useRouter()
const { prompt: promptAction } = useConfirm()
const { isMobile } = useMobileView()
const { toggleTool } = useToolPanel()
const { effect: celebrationEffect, load: loadCelebrationEffect } = useCelebration()

const scrollToLabSection = (id) => {
  const element = document.getElementById(id)
  element?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

// The narrow workspace hides the flag, hints, and help form behind a tab.
// Shortcuts in the sticky context bar open that tab and take the learner
// straight to the action they need.
const openWorkspaceSection = async (target) => {
  if (!wideWorkspace.value) workspaceTab.value = 'exercise'
  await nextTick()
  const element = document.getElementById(target)
  if (target === 'lab-help' && element?.tagName === 'DETAILS') {
    element.open = true
  }
  element?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  if (target === 'lab-flag') {
    document.getElementById('lab-flag-input')?.focus({ preventScroll: true })
  } else if (target === 'lab-help') {
    element?.querySelector('summary')?.focus({ preventScroll: true })
  }
}
const openFlagPanel = () => openWorkspaceSection('lab-flag')
const openWorkspaceHelp = () => openWorkspaceSection('lab-help')

// State
const track = ref(null)
const trackError = ref('')
const expandedLevels = ref([])
const activeLab = ref(null)
const hostsFileContent = computed(() =>
  (activeLab.value?.hostnames || [])
    .map((host) => `${host.ip || '<target_ip>'}    ${host.hostname}`)
    .join('\n')
)
const scenarioExpanded = ref(false)
watch(activeLab, () => {
  scenarioExpanded.value = false
})
const showStopConfirm = ref(false)
const stoppingLab = ref(false)
const stopError = ref('')

// Level quiz state
const showQuizModal = ref(false)
const quizLoading = ref(false)
const quizSubmitting = ref(false)
const quizData = ref(null)
const quizAnswers = ref([])
const quizResult = ref(null)
const quizPosition = ref(1)
const quizConfirming = ref(false)

const loading = ref(false)
const launchingImage = ref(null)  // which image button was clicked: null, 'kali', 'ubuntu', or 'remnux'
const activeRangeboxImage = ref('kali')  // persists which image is running after launch

// Flag submission
const flagInput = ref('')
const flagMessage = ref('')
const flagError = ref(false)
const flagSuccess = ref(false)
const flagPasteNote = ref('')
const submittingFlag = ref(false)
const reviewRequest = ref(null)
const reviewBusy = ref(false)
const reviewMessage = ref('')

// Quick exercise reaction (like/dislike) shown to learners while they work.
const reaction = ref(null)
const reactionSaving = ref(false)
const reactionMessage = ref('')
const reactionError = ref(false)
// True when a correct flag is tearing down a live environment, so the panel
// can say so instead of silently vanishing
const flagStoppedSession = ref(false)

// Flag-capture celebration overlay. The capture data is snapshotted at solve
// time because the lab panel may be torn down before the overlay closes.
const celebrationShow = ref(false)
const celebrationData = ref({
  labName: '',
  timeSeconds: 0,
  attempts: 0,
  hintsUsed: 0,
  durationMinutes: 0,
  nextLabId: null,
  nextLabel: 'Back to exercises',
})
const celebrationAchievements = ref([])
const pendingPulseLab = ref(null)
const pulseShow = ref(false)
const pulseAfterNext = ref(false)
let pendingCourseRedirect = null

// Hints
const receivedHints = ref([])
const requestingHint = ref(false)
const hintMessage = ref('')
const hintUnlockSeconds = ref(0)
let hintTimerInterval = null

// Drill detection — drill slugs contain an uppercase D followed by a digit (e.g. pentest-D5-02-*)
function isDrill(lab) {
  return lab.slug && /-D\d+-/.test(lab.slug)
}

// Session
const extendingSession = ref(false)
const pausingClock = ref(false)
const resumingClock = ref(false)
const launchingLab = ref(false)
const activeCourseId = ref(null)

// Session expiry + spawn feedback state
const sessionExpired = ref(false)
const spawnError = ref('')
// A missing prebuilt image is an instructor-side setup task, not a launch
// error. Tracking it separately lets the panel show a calm "still preparing"
// banner instead of the red error/recovery card.
const labPreparing = ref(false)
const setSpawnFailure = (message) => {
  spawnError.value = message || 'Failed to start the lab environment.'
  labPreparing.value = spawnError.value.includes('still being prepared by your instructor')
}
const panelNotice = ref('')
const spawning = ref(false)
const spawnElapsed = ref(0)
let spawnTimerInterval = null

const spawnElapsedText = computed(() => {
  const m = Math.floor(spawnElapsed.value / 60)
  const s = spawnElapsed.value % 60
  return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
})

// Elapsed timer shown in the launch overlay. The spawn endpoint is ASYNC: it
// returns { session_id, status: "starting" } at once and brings the environment
// up in the background, so the launch flow must poll spawn-status until the
// session is actually running before opening the panel (see pollSpawnStatus).
const startSpawnTimer = () => {
  stopSpawnTimer()
  spawnElapsed.value = 0
  spawning.value = true
  spawnTimerInterval = setInterval(() => { spawnElapsed.value++ }, 1000)
}

const stopSpawnTimer = () => {
  if (spawnTimerInterval) {
    clearInterval(spawnTimerInterval)
    spawnTimerInterval = null
  }
  spawning.value = false
}

// The spawn endpoint returns immediately with status "starting" and finishes the
// bring-up in a background task; poll spawn-status until the session leaves
// "starting". Without this the panel opens against a not-yet-running session and
// never updates, so a launch looks like it did nothing until a manual refresh.
const pollSpawnStatus = async (sessionId, { timeoutMs = 8 * 60 * 1000, intervalMs = 2000 } = {}) => {
  const deadline = Date.now() + timeoutMs
  while (true) {
    let data
    try {
      ({ data } = await axios.get(`/labs/spawn-status/${sessionId}`))
    } catch (e) {
      if (Date.now() > deadline) throw new Error('Timed out waiting for the lab to start.', { cause: e })
      await new Promise(r => setTimeout(r, intervalMs))
      continue
    }
    if (data.status === 'running') return data
    if (data.status === 'error') {
      throw new Error(data.error || data.detail || 'The lab environment failed to start.')
    }
    if (Date.now() > deadline) {
      throw new Error('The lab is taking longer than expected to start; give it a moment and refresh.')
    }
    await new Promise(r => setTimeout(r, intervalMs))
  }
}

const relaunchExpiredSession = () => {
  sessionExpired.value = false
  launchWithImage(defaultRangeboxImageForLab(activeLab.value?.lab, trackSlug.value))
}

const retryLaunch = async () => {
  spawnError.value = ''
  labPreparing.value = false
  // Actually clear the blocking session before relaunching. This used to just
  // re-call launch, so when the spawn was refused *because* a session was
  // already active ("You already have an active lab session"), every click
  // repeated the identical request and got the identical 400 -- the button
  // looped forever while promising it had cleared the session.
  // 404 here is fine and expected: it means there was nothing to stop, which is
  // the case for a genuinely broken spawn that left no session row.
  try {
    await axios.post('/labs/stop')
  } catch (e) {
    if (e?.response?.status !== 404) {
      spawnError.value = 'Could not stop the active lab session. Try Stop on the running exercise first.'
      return
    }
  }
  await launchWithImage(defaultRangeboxImageForLab(activeLab.value?.lab, trackSlug.value))
}

// Course context. Everything that leaves an exercise returns to the course
// overview, which is the only course landing view.
const courseExercisesLink = computed(() =>
  activeCourseId.value ? `/courses/${activeCourseId.value}` : null
)

// Breadcrumb target: when this track was opened from a course (course_id in the
// route), "back" returns to that course's exercise list -- NOT the global
// Exercises dashboard. Mirrors the course-aware navigation in the close/submit
// handlers below.
const backLink = computed(() =>
  activeCourseId.value
    ? { to: courseExercisesLink.value, label: 'Back to course' }
    : { to: '/exercises', label: 'Exercises' }
)
const activeWikiSlug = ref(null)

// KVM availability (true unless the track has KVM labs and the backend
// reports the host has no /dev/kvm)
const kvmAvailable = computed(() => track.value?.kvm_available !== false)

const isAdminUser = computed(() => hasRole('instructor'))  // true for instructors AND admins
const certificationPath = computed(() => getCertificationPath(track.value))

// Timer
const localTimeRemaining = ref(0)
let timerInterval = null

// Computed
const hasActiveLab = computed(() => {
  if (!track.value) return false
  return track.value.levels.some(level =>
    level.labs.some(lab => lab.is_active)
  )
})

const findActiveTrackLab = () => {
  if (!track.value) return null
  return track.value.levels
    .flatMap(level => level.labs)
    .find(lab => lab.is_active) || null
}

const timeRemaining = computed(() => {
  const secs = localTimeRemaining.value
  if (secs <= 0) return '00:00:00'
  const hours = Math.floor(secs / 3600)
  const mins = Math.floor((secs % 3600) / 60)
  const s = secs % 60
  return `${String(hours).padStart(2, '0')}:${String(mins).padStart(2, '0')}:${String(s).padStart(2, '0')}`
})

const hintUnlockTime = computed(() => {
  const secs = hintUnlockSeconds.value
  if (secs <= 0) return null
  const mins = Math.floor(secs / 60)
  const s = secs % 60
  return `${String(mins).padStart(2, '0')}:${String(s).padStart(2, '0')}`
})

const isExpiringSoon = computed(() => {
  return localTimeRemaining.value > 0 && localTimeRemaining.value < 600
})

const rangeboxSessionId = computed(() => {
  return activeLab.value?.session?.id || null
})

const isRangeBoxActive = computed(() => {
  return activeLab.value?.session?.rangebox_enabled && rangeboxSessionId.value
})

// Desktop exercise workspace: one full-size tab each for the RangeBox desktop,
// the briefing/flag, and the workbook. The shell is the same for every lab;
// the Desktop tab shows the VPN or start state when RangeBox is unavailable.
const workspaceMode = computed(() => Boolean(activeLab.value))
const isBeginnerLab = computed(
  () => activeLab.value?.lab?.difficulty === 'beginner'
)
const contractNotice = computed(() => {
  const status = activeLab.value?.lab?.contract_status
  if (!status?.provisional) return null
  const kind = ['stale', 'overdue', 'changes_requested'].includes(status.status)
    ? 'warning'
    : 'info'
  const copy = {
    pending: {
      title: 'Competency mapping pending review',
      body: 'The skills credited for this exercise are provisional until a subject-matter reviewer signs the contract.',
    },
    changes_requested: {
      title: 'Competency mapping under revision',
      body: 'A reviewer requested changes. The skills credited for this exercise may change; your work and evidence are still recorded.',
    },
    overdue: {
      title: 'Competency review is overdue',
      body: 'The contract is past its review date. The skills credited may be out of date; your work and evidence are still recorded.',
    },
    stale: {
      title: 'Competency mapping is out of date',
      body: 'The exercise or taxonomy changed after its review. The skills credited may be out of date; your work and evidence are still recorded.',
    },
  }[status.status]
  return copy ? { kind, ...copy } : null
})
// The single-pane workspace needs room for the desktop, the briefing/flag, and
// the workbook at the same time. Narrower desktop widths keep the tab shell so
// no pane collapses to an unusable sliver.
const wideWorkspaceQuery = typeof window !== 'undefined'
  ? window.matchMedia('(min-width: 1200px)')
  : null
const wideWorkspace = ref(wideWorkspaceQuery ? wideWorkspaceQuery.matches : false)
const updateWideWorkspace = (event) => {
  wideWorkspace.value = event.matches
}
const WORKSPACE_TABS = ['desktop', 'briefing', 'exercise', 'workbook']
const requestedTab = String(route.query.tab || '')
const workspaceTab = ref(
  WORKSPACE_TABS.includes(requestedTab) ? requestedTab : 'desktop'
)
const workbookLoaded = ref(wideWorkspace.value || workspaceTab.value === 'workbook')
const workbookExpanded = ref(false)

// Drag-to-resize workspace. The split is stored as a percentage and persisted
// per browser, so a learner who gives the desktop more room keeps that layout
// on the next exercise. The middle handle resizes desktop/details; the lower
// handle resizes the workspace/workbook rows.
const WORKSPACE_SPLIT_V_KEY = 'ocr.workspace.split.v'
const WORKSPACE_SPLIT_H_KEY = 'ocr.workspace.split.h.v2'
const clampSplit = (value, min, max) => Math.min(max, Math.max(min, value))
const loadSplit = (key, fallback, min, max) => {
  if (typeof window === 'undefined') return fallback
  const value = Number(window.localStorage.getItem(key))
  return Number.isFinite(value) ? clampSplit(value, min, max) : fallback
}
const workspaceGrid = ref(null)
const splitV = ref(loadSplit(WORKSPACE_SPLIT_V_KEY, 60, 35, 80))
const splitH = ref(loadSplit(WORKSPACE_SPLIT_H_KEY, 58, 35, 78))
const effectiveSplitH = computed(() => splitH.value)
// The Expand toggle fixes the columns at 1fr / 1.25fr; the divider has to sit
// on that boundary rather than the stored split while it is active.
const workspaceLeftPercent = computed(() =>
  workbookExpanded.value ? (100 / 2.25) : splitV.value
)
const workspaceGridStyle = computed(() => {
  if (!wideWorkspace.value) return {}
  const top = effectiveSplitH.value
  if (!activeLab.value?.lab?.workbook) {
    return {
      gridTemplateColumns: 'minmax(0, 1fr)',
      gridTemplateRows: `minmax(0, ${top}fr) minmax(180px, ${100 - top}fr)`,
    }
  }
  const columns = workbookExpanded.value
    ? 'minmax(0, 1fr) minmax(460px, 1.25fr)'
    : `minmax(0, ${splitV.value}fr) minmax(340px, ${100 - splitV.value}fr)`
  return {
    gridTemplateColumns: columns,
    gridTemplateRows: `minmax(0, ${top}fr) minmax(180px, ${100 - top}fr)`,
  }
})
const splitDrag = ref(null)

const persistWorkspaceSplit = () => {
  try {
    window.localStorage.setItem(WORKSPACE_SPLIT_V_KEY, String(splitV.value))
    window.localStorage.setItem(WORKSPACE_SPLIT_H_KEY, String(splitH.value))
  } catch {
    // Private browsing/storage denial must not break resizing.
  }
}

const clearSplitBodyClass = () => {
  document.body.classList.remove(
    'workspace-resizing--vertical',
    'workspace-resizing--horizontal'
  )
}

const onWorkspaceSplitMove = (event) => {
  const drag = splitDrag.value
  if (!drag) return
  if (drag.pointerId != null && event.pointerId !== drag.pointerId) return
  if (drag.axis === 'vertical') {
    splitV.value = clampSplit(
      ((event.clientX - drag.rect.left) / drag.rect.width) * 100,
      35,
      80
    )
  } else {
    splitH.value = clampSplit(
      ((event.clientY - drag.rect.top) / drag.rect.height) * 100,
      35,
      78
    )
  }
}

const endWorkspaceSplit = (event) => {
  const drag = splitDrag.value
  if (!drag) return
  if (
    event
    && event.pointerId != null
    && drag.pointerId != null
    && event.pointerId !== drag.pointerId
  ) {
    return
  }
  // Release capture before clearing state, otherwise a click on the window
  // frame can leave the pointer captured by the splitter.
  if (drag.target && drag.pointerId != null) {
    try {
      if (drag.target.hasPointerCapture?.(drag.pointerId)) {
        drag.target.releasePointerCapture(drag.pointerId)
      }
    } catch {
      // The element may already be gone after a route or layout change.
    }
  }
  splitDrag.value = null
  clearSplitBodyClass()
  window.removeEventListener('pointermove', onWorkspaceSplitMove)
  window.removeEventListener('pointerup', endWorkspaceSplit)
  window.removeEventListener('pointercancel', endWorkspaceSplit)
  window.removeEventListener('blur', endWorkspaceSplit)
  persistWorkspaceSplit()
}

const startWorkspaceSplit = (axis, event) => {
  if (!wideWorkspace.value || !workspaceGrid.value) return
  // Expanding the workbook overrides the stored split; collapse it first so the
  // divider follows the pointer from where it is drawn.
  if (workbookExpanded.value) {
    splitV.value = clampSplit(100 / 2.25, 35, 80)
    workbookExpanded.value = false
  }
  // Pointer capture keeps move/up events on the splitter even when the cursor
  // crosses the RangeBox iframe. Without it the iframe receives the pointerup,
  // the document never sees the release, and the drag appears stuck.
  const target = event.currentTarget
  if (target?.setPointerCapture && event.pointerId != null) {
    try {
      target.setPointerCapture(event.pointerId)
    } catch {
      // Pointer capture is a best-effort enhancement; window listeners below
      // still handle the normal path.
    }
  }
  splitDrag.value = {
    axis,
    rect: workspaceGrid.value.getBoundingClientRect(),
    pointerId: event.pointerId ?? null,
    target,
  }
  document.body.classList.add(
    axis === 'vertical'
      ? 'workspace-resizing--vertical'
      : 'workspace-resizing--horizontal'
  )
  window.addEventListener('pointermove', onWorkspaceSplitMove)
  window.addEventListener('pointerup', endWorkspaceSplit)
  window.addEventListener('pointercancel', endWorkspaceSplit)
  window.addEventListener('blur', endWorkspaceSplit)
}

const adjustWorkspaceSplit = (axis, delta) => {
  if (axis === 'vertical') {
    if (workbookExpanded.value) {
      splitV.value = clampSplit(100 / 2.25, 35, 80)
      workbookExpanded.value = false
    }
    splitV.value = clampSplit(splitV.value + delta, 35, 80)
  } else {
    workbookExpanded.value = false
    splitH.value = clampSplit(splitH.value + delta, 35, 78)
  }
  persistWorkspaceSplit()
}

const resetWorkspaceSplit = () => {
  splitV.value = 60
  splitH.value = 58
  workbookExpanded.value = false
  persistWorkspaceSplit()
}

onUnmounted(() => {
  clearSplitBodyClass()
  window.removeEventListener('pointermove', onWorkspaceSplitMove)
  window.removeEventListener('pointerup', endWorkspaceSplit)
  window.removeEventListener('pointercancel', endWorkspaceSplit)
  window.removeEventListener('blur', endWorkspaceSplit)
})

onMounted(() => {
  if (!wideWorkspaceQuery) return
  wideWorkspaceQuery.addEventListener('change', updateWideWorkspace)
  if (wideWorkspace.value) workbookLoaded.value = true
})
onUnmounted(() => {
  wideWorkspaceQuery?.removeEventListener('change', updateWideWorkspace)
})
watch(wideWorkspace, (wide) => {
  if (wide) workbookLoaded.value = true
})
// Beginner exercises are workbook-led. Open the walkthrough taller so the
// first steps are readable beside the desktop without hunting for a tab.
watch(
  [activeLab, wideWorkspace],
  ([lab, wide]) => {
    if (wide) {
      workbookExpanded.value = lab?.lab?.difficulty === 'beginner'
    }
  },
  { immediate: true }
)

const focusWorkbook = () => {
  if (!wideWorkspace.value) {
    workspaceTab.value = 'workbook'
    return
  }
  workbookExpanded.value = true
  nextTick(() => {
    document
      .getElementById('workspace-panel-workbook')
      ?.scrollIntoView({ behavior: 'smooth', block: 'nearest' })
  })
}
const focusWorkspaceTab = (offset) => {
  const index = WORKSPACE_TABS.indexOf(workspaceTab.value)
  const next = WORKSPACE_TABS[(index + offset + WORKSPACE_TABS.length) % WORKSPACE_TABS.length]
  workspaceTab.value = next
  nextTick(() => {
    // Let the router replace finish before restoring focus to the tab.
    setTimeout(() => document.getElementById(`workspace-tab-${next}`)?.focus(), 50)
  })
}
watch(workspaceTab, (tab) => {
  if (tab === 'workbook') workbookLoaded.value = true
  if (!activeLab.value) return
  if (String(route.query.tab || '') === tab) return
  router.replace({ path: route.path, query: { ...route.query, tab } })
})
watch(
  () => route.query.tab,
  (tab) => {
    const next = WORKSPACE_TABS.includes(String(tab)) ? String(tab) : 'desktop'
    if (next !== workspaceTab.value) workspaceTab.value = next
  }
)
// Icon mapping

// Methods
const fetchTrack = async (slug) => {
  loading.value = true
  trackError.value = ''
  try {
    const token = localStorage.getItem('token')
    if (!token) {
      router.push('/login')
      return
    }
    const { data } = await axios.get(`/exercises/tracks/${slug}`, {
      headers: { 'Authorization': `Bearer ${token}` }
    })
    track.value = data.track

    // Only set default expanded level on initial load (no levels expanded yet).
    // On refresh, preserve whatever the user had open.
    if (expandedLevels.value.length === 0) {
      const firstIncomplete = data.track.levels.find(l => !l.is_complete)
      if (firstIncomplete) {
        expandedLevels.value = [firstIncomplete.id]
      } else if (data.track.levels.length > 0) {
        expandedLevels.value = [data.track.levels[0].id]
      }
    }

    // Check for active lab
    const activeLabInTrack = data.track.levels
      .flatMap(l => l.labs)
      .find(l => l.is_active)
    if (activeLabInTrack) {
      await openActiveLab(activeLabInTrack)
    }

  } catch (error) {
    console.error('Failed to fetch track:', error)
    if (error.response?.status === 404) {
      router.push('/exercises')
      return
    }
    track.value = null
    trackError.value = error.response?.status === 403
      ? 'Your account does not have access to this track. Ask your instructor to enrol you in the course that owns it.'
      : 'The exercise track did not load. Check your connection and try again.'
  } finally {
    loading.value = false
  }
}

// Visibility-gated 10s poll: pauses while the tab is hidden, refreshes
// immediately on return, and cleans itself up on unmount

const toggleLevel = (levelId) => {
  const idx = expandedLevels.value.indexOf(levelId)
  if (idx > -1) {
    expandedLevels.value.splice(idx, 1)
  } else {
    expandedLevels.value.push(levelId)
  }
}

// Resolve a lab.yaml workbook field to a wiki URL.
//   Track labs carry a fully-qualified path: "wiki/range/<slug>/CH.../page/".
//   Course-shared chapters stay bare ("CH_COURSE.../") and resolve to the
//   active course wiki. There is no fallback: an unresolvable field is a
//   misconfiguration and is surfaced, not silently routed to a stale wiki.
const workbookUrl = (wb, quiet = false) => {
  const url = resolveWorkbookUrl(wb, activeWikiSlug.value)
  if (!url && wb && !quiet) {
    console.error('workbookUrl: cannot resolve workbook field (no namespace, no course context):', wb)
  }
  return url || null
}

// Can this workbook actually be opened from where the user is standing?
// A course-shared chapter carries a bare path and only resolves inside a
// course, so the same lab viewed from its track has no workbook to open. The
// button used to render anyway and silently do nothing on click, which is
// indistinguishable from a broken deployment: it cost a support round trip.
// Quiet, because the template calls this on every render.
const workbookOpenable = (wb) => !!workbookUrl(wb, true)

// Workbook URL for the framed bottom pane. When VITE_WIKI_BASE_URL points at a
// separate origin, the frame is a true origin split and may keep
// allow-same-origin for its own storage and assets. A same-origin deployment
// stays opaque so its scripts cannot read the SPA's localStorage.
const activeWorkbookUrl = computed(() =>
  workbookUrl(activeLab.value?.lab?.workbook, true)
)

// The workbook frame must keep the wiki cookie on every subresource. The
// reasoning lives with workbookSandbox in utils/workbook.js.
const workbookSandbox = computed(() => workbookSandboxFor(activeWorkbookUrl.value))

// Opening the workbook must stay synchronous: an await before window.open is
// treated as a popup by browsers and blocked. The wiki cookie is refreshed on
// login and when a lab opens, so refresh it after the tab is created.
const openWorkbook = () => {
  const url = activeLab.value?.lab?.workbook && workbookUrl(activeLab.value.lab.workbook)
  if (url) {
    setWikiAuthCookie()
    window.open(url, '_blank', 'noopener,noreferrer')
  }
}

const openWorkbookForLab = (lab) => {
  const url = lab.workbook && workbookUrl(lab.workbook)
  if (url) {
    setWikiAuthCookie()
    window.open(url, '_blank', 'noopener,noreferrer')
  }
}

// The briefing pop-out is a read-only route that fetches the same lab record.
// Build it through the router so the URL shape stays in one place, and use
// noopener,noreferrer so the new window cannot reach back into the workspace.
const openBriefingPopout = () => {
  if (!activeLab.value?.lab?.id || !route.params.trackSlug) return
  const query = {
    labId: String(activeLab.value.lab.id),
    tab: 'briefing',
  }
  if (activeCourseId.value) query.courseId = String(activeCourseId.value)
  if (activeWikiSlug.value) query.wikiSlug = activeWikiSlug.value
  if (typeof route.query.launch === 'string' && route.query.launch) {
    query.launch = route.query.launch
  }
  const target = router.resolve({
    name: 'ExerciseBriefing',
    params: { trackSlug: route.params.trackSlug },
    query,
  })
  window.open(target.href, '_blank', 'noopener,noreferrer')
}

const openCertificate = (level) => {
  if (!track.value?.slug || !level?.id) return
  router.push(`/certificate/${track.value.slug}/${level.id}`)
}

const openQuiz = async (level) => {
  if (!track.value?.slug || !level?.id) return
  showQuizModal.value = true
  quizLoading.value = true
  quizResult.value = null
  quizAnswers.value = []
  quizData.value = null
  quizPosition.value = 1
  quizConfirming.value = false
  try {
    const token = localStorage.getItem('token')
    const { data } = await axios.get(`/exercises/tracks/${track.value.slug}/levels/${level.id}/quiz`, {
      headers: token ? { 'Authorization': `Bearer ${token}` } : {}
    })
    quizData.value = data
    quizAnswers.value = new Array(data.questions?.length || data.question_count).fill(null)
  } catch (e) {
    quizData.value = null
    alert(parseApiError(e, 'No quiz is available for this level yet.'))
    showQuizModal.value = false
  } finally {
    quizLoading.value = false
  }
}

const closeQuizModal = () => {
  showQuizModal.value = false
  quizData.value = null
  quizAnswers.value = []
  quizResult.value = null
  quizPosition.value = 1
  quizConfirming.value = false
}

const quizTotal = computed(
  () => quizData.value?.questions?.length || quizData.value?.question_count || 0
)

const currentQuizQuestion = computed(
  () => quizData.value?.questions?.[quizPosition.value - 1] || null
)

const quizAnsweredCount = computed(
  () => quizAnswers.value.filter((value) => value !== null && value !== undefined).length
)

const quizAnsweredPositions = computed(() =>
  quizAnswers.value
    .map((value, index) => (value !== null && value !== undefined ? index + 1 : null))
    .filter((value) => value !== null)
)

const quizUnansweredCount = computed(
  () => Math.max(quizTotal.value - quizAnsweredCount.value, 0)
)

const quizUnansweredWarning = computed(() =>
  quizUnansweredCount.value
    ? `${quizUnansweredCount.value} question${quizUnansweredCount.value === 1 ? '' : 's'} still unanswered. Unanswered questions are marked incorrect.`
    : ''
)

const goToQuizQuestion = (nextPosition) => {
  if (nextPosition < 1 || nextPosition > quizTotal.value) return
  quizPosition.value = nextPosition
  quizConfirming.value = false
}

const submitQuiz = async () => {
  if (!track.value?.slug || !quizData.value) return
  quizSubmitting.value = true
  quizConfirming.value = false
  try {
    const token = localStorage.getItem('token')
    const { data } = await axios.post(
      `/exercises/tracks/${track.value.slug}/levels/${quizData.value.level_id}/quiz/submit`,
      { answers: quizAnswers.value },
      { headers: token ? { 'Authorization': `Bearer ${token}` } : {} }
    )
    quizResult.value = data
  } catch (e) {
    alert(parseApiError(e, 'Could not submit the quiz.'))
  } finally {
    quizSubmitting.value = false
  }
}

const openActiveLab = async (lab) => {
  try {
    const token = localStorage.getItem('token')
    const params = ltiLaunch.value ? { launch: ltiLaunch.value } : {}
    const { data } = await axios.get(`/exercises/labs/${lab.id}`, {
      headers: token ? { 'Authorization': `Bearer ${token}` } : {},
      params
    })
    activeLab.value = data
    loadReaction(data.lab?.id || lab.id)
    loadReviewRequest()

    // The framed workbook loads from the wiki origin; wait for the wiki auth
    // cookie before revealing the iframe, otherwise the first request is
    // redirected to the login shell.
    if (data.lab?.workbook) await setWikiAuthCookie()
    workbookLoaded.value = wideWorkspace.value || workspaceTab.value === 'workbook'

    if (data.session) {
      if (data.session.time_remaining_seconds !== undefined) {
        localTimeRemaining.value = data.session.time_remaining_seconds
      } else if (data.session.duration_minutes) {
        localTimeRemaining.value = data.session.duration_minutes * 60
      } else {
        localTimeRemaining.value = 2 * 60 * 60
      }
    } else {
      localTimeRemaining.value = 0
    }

    flagInput.value = ''
    flagMessage.value = ''
    flagError.value = false
    flagSuccess.value = false
    flagStoppedSession.value = false

    if (data.lab?.requested_hints && Array.isArray(data.lab.requested_hints)) {
      receivedHints.value = data.lab.requested_hints
    } else {
      receivedHints.value = []
    }

    hintMessage.value = ''
    stopHintTimer()
    hintUnlockSeconds.value = 0

    // A live session with time left means the last launch worked and the
    // panel is showing a fresh state, so drop any stale expiry/error notices.
    // A session already at zero (backend cleanup pending) keeps the notice.
    if (data.session && (data.session.time_remaining_seconds === undefined || data.session.time_remaining_seconds > 0)) {
      sessionExpired.value = false
      spawnError.value = ''
      labPreparing.value = false
    }

  } catch (error) {
    console.error('Failed to fetch lab details:', error)
  }
}

const loadReaction = async (labId) => {
  reaction.value = null
  reactionMessage.value = ''
  reactionError.value = false
  if (!labId || isAdminUser.value) return
  try {
    const { data } = await axios.get(`/analytics/reaction/${labId}`)
    reaction.value = data.reaction || null
  } catch {
    // Feedback is optional; a failed lookup must not block the exercise.
  }
}

const setReaction = async (value) => {
  if (!activeLab.value?.lab?.id || reactionSaving.value) return
  const next = reaction.value === value ? null : value
  reactionSaving.value = true
  reactionMessage.value = ''
  reactionError.value = false
  try {
    const { data } = await axios.post(
      `/analytics/reaction/${activeLab.value.lab.id}`,
      {
        reaction: next,
        course_id: activeCourseId.value ? Number(activeCourseId.value) : null,
      },
    )
    reaction.value = data.reaction || null
    reactionMessage.value = next
      ? 'Thanks. Your feedback was saved.'
      : 'Feedback cleared.'
  } catch (error) {
    reactionError.value = true
    reactionMessage.value = parseApiError(error, 'Could not save your feedback.')
  } finally {
    reactionSaving.value = false
  }
}

const closeActiveLab = () => {
  activeLab.value = null
  workbookLoaded.value = false
  reviewRequest.value = null
  reviewMessage.value = ''
  sessionExpired.value = false
  spawnError.value = ''
  labPreparing.value = false
  panelNotice.value = ''
  reaction.value = null
  reactionMessage.value = ''
  reactionError.value = false
}

const focusRunningLab = async (running) => {
  if (activeLab.value?.lab?.id !== running.id) {
    await openActiveLab(running)
  }
  panelNotice.value = `You already have an active exercise: ${running.name}. Stop it with the button above, or exit this panel and continue it later.`
}

// Any exercise row/button must keep the student on the running exercise. The
// backend only allows one active session, so opening another lab panel would
// just move the stop/exit controls off the exercise that is actually running.
const selectLab = async (lab) => {
  const running = findActiveTrackLab()
  if (running && running.id !== lab.id) {
    await focusRunningLab(running)
    return
  }
  panelNotice.value = ''
  await openActiveLab(lab)
}

const exitExercise = () => {
  closeActiveLab()
  if (courseExercisesLink.value) {
    router.push(courseExercisesLink.value)
    return
  }
  const query = { ...route.query }
  delete query.labId
  delete query.tab
  router.replace({ path: route.path, query })
}

const openKnowledgeCheck = (lab) => {
  if (!lab?.slug) return
  router.push({
    name: 'ExerciseQuiz',
    params: { trackSlug: route.params.trackSlug, labSlug: lab.slug },
  })
}

const viewLab = async (lab) => {
  await openActiveLab(lab)
}

const trackSlug = computed(() => String(route.params.trackSlug || ''))

const startExercise = () =>
  launchWithImage(defaultRangeboxImageForLab(activeLab.value?.lab, trackSlug.value))

const panelRangeboxLabel = computed(() => {
  const image = rangeboxImageForLab(activeLab.value?.lab, trackSlug.value) || 'kali'
  if (image === 'remnux') return 'Start with REMnux desktop'
  if (image === 'ubuntu') return 'Start with Ubuntu desktop'
  return 'Start with Kali desktop'
})

const ltiLaunch = computed(() => {
  const grant = route.query.launch
  return typeof grant === 'string' ? grant : ''
})

const spawnUrl = (slug) =>
  `/labs/spawn/${slug}${ltiLaunch.value ? `?launch=${encodeURIComponent(ltiLaunch.value)}` : ''}`

const launchLab = async (lab) => {
  const running = findActiveTrackLab()
  if (running && running.id !== lab.id) {
    await focusRunningLab(running)
    return
  }
  loading.value = true
  spawnError.value = ''
  labPreparing.value = false
  sessionExpired.value = false
  startSpawnTimer()
  try {
    // Launch always opens the lab's declared desktop image (REMnux for Malware,
    // Kali for OT/Metasploit, or the tool's image), defaulting to Kali. The
    // panel still offers an explicit VPN launch for learners who prefer it.
    const rangeboxImage = defaultRangeboxImageForLab(lab, trackSlug.value)
    const spawnBody = rangeboxImage
      ? { rangebox: true, rangebox_image: rangeboxImage }
      : { rangebox: false }
    if (rangeboxImage) activeRangeboxImage.value = rangeboxImage
    const { data: sp } = await axios.post(spawnUrl(lab.slug), spawnBody)
    // Async spawn: wait for the session to actually reach running before opening
    // the panel, otherwise it shows a not-ready lab and never updates.
    if (sp?.session_id && sp.status !== 'running') {
      await pollSpawnStatus(sp.session_id)
    }
    await fetchTrack(route.params.trackSlug)

    const activeLabInTrack = track.value.levels
      .flatMap(l => l.labs)
      .find(l => l.slug === lab.slug)
    if (activeLabInTrack) {
      await openActiveLab(activeLabInTrack)
    }
  } catch (error) {
    console.error('Failed to launch lab:', error)
    stopSpawnTimer()
    setSpawnFailure(parseApiError(error, 'The lab environment failed to start.'))
    // Surface the error in the panel banner; open the panel if it was not
    // already showing so the recovery actions are visible
    if (!activeLab.value) {
      await openActiveLab(lab)
    }
    if (!activeLab.value) {
      alert(spawnError.value)
    }
  } finally {
    stopSpawnTimer()
    loading.value = false
  }
}

const launchWithImage = async (image) => {
  if (!activeLab.value?.lab?.slug) return
  const running = findActiveTrackLab()
  if (running && running.id !== activeLab.value?.lab?.id) {
    await focusRunningLab(running)
    return
  }
  launchingLab.value = true
  launchingImage.value = image
  spawnError.value = ''
  labPreparing.value = false
  sessionExpired.value = false
  startSpawnTimer()
  try {
    const body = image
      ? { rangebox: true, rangebox_image: image }
      : { rangebox: false }
    const { data: sp } = await axios.post(spawnUrl(activeLab.value.lab.slug), body)
    if (sp?.session_id && sp.status !== 'running') {
      await pollSpawnStatus(sp.session_id)
    }
    if (image) activeRangeboxImage.value = image
    await openActiveLab({ id: activeLab.value.lab.id })
    if (track.value) {
      fetchTrack(route.params.trackSlug).catch(() => {})
    }
  } catch (error) {
    console.error('Failed to launch lab:', error)
    setSpawnFailure(parseApiError(error, 'The lab environment failed to start.'))
  } finally {
    stopSpawnTimer()
    launchingLab.value = false
    launchingImage.value = null
  }
}

const stopLab = () => {
  if (stoppingLab.value) return
  stopError.value = ''
  showStopConfirm.value = true
}

const confirmStopLab = async () => {
  showStopConfirm.value = false
  if (stoppingLab.value) return
  stoppingLab.value = true
  stopError.value = ''
  try {
    await axios.post('/labs/stop')
    activeLab.value = null
    // If launched from a course, navigate back to its overview
    if (courseExercisesLink.value) {
      router.push(courseExercisesLink.value)
      return
    }
    fetchTrack(route.params.trackSlug).catch(err => console.error('Failed to refresh track:', err))
  } catch (error) {
    console.error('Failed to stop lab:', error)
    stopError.value = parseApiError(error, 'Could not stop the exercise. Try again, or refresh the page.')
  } finally {
    stoppingLab.value = false
  }
}

const extendSession = async () => {
  if (extendingSession.value) return
  extendingSession.value = true
  try {
    const sessionId = activeLab.value?.session?.id
    const { data } = await axios.post('/labs/extend', null, {
      params: sessionId ? { session_id: sessionId } : {},
    })
    if (activeLab.value?.session) {
      activeLab.value.session.expires_at = data.expires_at
    }
    localTimeRemaining.value += 3600
  } catch (error) {
    console.error('Failed to extend session:', error)
    alert(parseApiError(error, 'Could not extend the session.'))
  } finally {
    extendingSession.value = false
  }
}

const applyPausedSession = (data) => {
  if (!activeLab.value?.session) return
  Object.assign(activeLab.value.session, {
    is_paused: data.is_paused,
    paused_at: data.paused_at,
    paused_seconds: data.paused_seconds,
    pause_reason: data.pause_reason,
    expires_at: data.expires_at,
  })
  localTimeRemaining.value = data.time_remaining_seconds
}

const pauseSession = async () => {
  if (pausingClock.value) return
  const reason = await promptAction({
    title: 'Pause exercise clock',
    message: 'Give a reason for pausing the clock. It is recorded in the audit trail.',
    textLabel: 'Reason (minimum 3 characters)',
    placeholder: 'Why is the clock being paused?',
    confirmLabel: 'Pause clock',
    minLength: 3,
  })
  if (!reason) return
  pausingClock.value = true
  try {
    const { data } = await axios.post('/labs/pause', { reason: reason.trim() })
    applyPausedSession(data)
  } catch (error) {
    console.error('Failed to pause session:', error)
    alert(parseApiError(error, 'Could not pause the exercise clock.'))
  } finally {
    pausingClock.value = false
  }
}

const resumeSession = async () => {
  if (resumingClock.value) return
  resumingClock.value = true
  try {
    const { data } = await axios.post('/labs/resume')
    applyPausedSession(data)
  } catch (error) {
    console.error('Failed to resume session:', error)
    alert(parseApiError(error, 'Could not resume the exercise clock.'))
  } finally {
    resumingClock.value = false
  }
}

// Achievement IDs are fetched alongside the submission so the celebration can
// reveal badges that the backend awards in its background task. Returns null
// when the baseline cannot be read; in that case the overlay still celebrates
// the capture but skips the badge reveal.
const fetchAchievementIds = async () => {
  try {
    const { data } = await axios.get('/profile/summary')
    return new Set((data.achievements || []).map((achievement) => String(achievement.id)))
  } catch {
    return null
  }
}

const pollNewAchievements = async (beforeIds) => {
  if (!beforeIds) return
  for (let attempt = 0; attempt < 4; attempt++) {
    await new Promise((resolve) => setTimeout(resolve, 1200))
    if (!celebrationShow.value) return
    try {
      const { data } = await axios.get('/profile/summary')
      const fresh = (data.achievements || []).filter(
        (achievement) => !beforeIds.has(String(achievement.id))
      )
      if (fresh.length) {
        celebrationAchievements.value = fresh
        return
      }
    } catch {
      return
    }
  }
}

const openCelebration = (result, achievementIdsBeforePromise) => {
  const lab = activeLab.value?.lab
  celebrationData.value = {
    labName: lab?.name || 'Exercise complete',
    timeSeconds: result.time_to_solve_seconds || 0,
    attempts: result.attempts || 0,
    hintsUsed: result.hints_used || 0,
    durationMinutes: lab?.duration_minutes || 0,
    nextLabId: result.next_lab?.id || null,
    nextLabel: result.next_lab ? 'Next objective' : 'Back to exercises',
  }
  celebrationAchievements.value = []
  celebrationShow.value = true
  // Show the capture immediately; the badge reveal arrives when the profile
  // baseline resolves and the background achievement check has landed.
  Promise.resolve(achievementIdsBeforePromise)
    .then((ids) => pollNewAchievements(ids))
    .catch(() => {})
}

const celebrationHeadline = computed(() => {
  const data = celebrationData.value
  if (data.attempts === 1 && data.hintsUsed === 0) return 'Flawless capture'
  if (data.attempts === 1) return 'First-try flag'
  if (data.hintsUsed === 0) return 'Clean solve'
  if (
    data.timeSeconds > 0 &&
    data.durationMinutes > 0 &&
    data.timeSeconds < data.durationMinutes * 60 * 0.5
  ) {
    return 'Speed run'
  }
  return 'Flag captured'
})

const navigateAfterCelebration = (nextLabId) => {
  if (courseExercisesLink.value) {
    router.push(courseExercisesLink.value)
    return
  }
  if (nextLabId && route.params.trackSlug) {
    router.push({
      path: `/exercises/${route.params.trackSlug}`,
      query: { labId: String(nextLabId) },
    })
    return
  }
  router.push('/exercises')
}

const handleCelebrationClose = () => {
  celebrationShow.value = false
  if (pendingPulseLab.value) {
    pulseShow.value = true
    return
  }
  if (pendingCourseRedirect) {
    const target = pendingCourseRedirect
    pendingCourseRedirect = null
    router.push(target)
  }
}

const handleCelebrationNext = () => {
  celebrationShow.value = false
  if (pendingPulseLab.value) {
    pulseAfterNext.value = true
    pulseShow.value = true
    return
  }
  navigateAfterCelebration(celebrationData.value.nextLabId)
}

const handlePulseDone = () => {
  pulseShow.value = false
  const goNext = pulseAfterNext.value
  pulseAfterNext.value = false
  pendingPulseLab.value = null
  if (goNext) {
    navigateAfterCelebration(celebrationData.value.nextLabId)
    return
  }
  if (pendingCourseRedirect) {
    const target = pendingCourseRedirect
    pendingCourseRedirect = null
    router.push(target)
  }
}

const loadReviewRequest = async () => {
  if (!activeLab.value?.lab?.id) return
  try {
    const { data } = await axios.get('/reviews/mine')
    const labId = activeLab.value.lab.id
    reviewRequest.value = (data.reviews || []).find((r) => r.lab_id === labId) || null
  } catch {
    reviewRequest.value = null
  }
}

const requestHumanReview = async () => {
  if (!activeLab.value?.lab?.id || reviewBusy.value) return
  const reason = await promptAction({
    title: 'Request instructor review',
    message: 'Include what you expected and what happened. Your instructor will see this request.',
    textLabel: 'What should the instructor review? (minimum 5 characters)',
    placeholder: 'Expected result and what actually happened',
    confirmLabel: 'Request review',
    minLength: 5,
  })
  if (!reason) return
  reviewBusy.value = true
  reviewMessage.value = ''
  try {
    const { data } = await axios.post('/reviews', {
      lab_id: activeLab.value.lab.id,
      course_id: activeCourseId.value || null,
      source: 'flag',
      reason: reason.trim(),
    })
    reviewRequest.value = data
    reviewMessage.value = 'Review requested. Your instructor will see it.'
  } catch (e) {
    if (e.response?.status === 409) {
      await loadReviewRequest()
      reviewMessage.value = 'You already have a pending review for this exercise.'
    } else {
      reviewMessage.value = parseApiError(e, 'Could not request a review.')
    }
  } finally {
    reviewBusy.value = false
  }
}

// Learners often copy more than the flag (prompt, newline, Markdown). Keep the
// OCR{...} token when one is present, otherwise trim the surrounding text.
const normalizeFlag = (value) => {
  const text = String(value || '')
  const match = text.match(/OCR\{[^}\r\n]+\}/i)
  return match ? match[0] : text.trim()
}

const pasteFlagFromClipboard = async () => {
  flagPasteNote.value = ''
  try {
    const text = await navigator.clipboard.readText()
    if (!text.trim()) {
      flagPasteNote.value = 'Your clipboard is empty.'
      return
    }
    flagInput.value = normalizeFlag(text)
    nextTick(() => document.getElementById('lab-flag-input')?.focus())
  } catch {
    flagPasteNote.value =
      'Clipboard access is blocked. Click the field and press Ctrl+V.'
  }
}

const onFlagPaste = (event) => {
  const text = event.clipboardData?.getData('text') || ''
  if (!text) return
  const cleaned = normalizeFlag(text)
  if (cleaned !== text) {
    event.preventDefault()
    flagInput.value = cleaned
  }
}

const submitFlag = async () => {
  const candidate = normalizeFlag(flagInput.value)
  if (!candidate || submittingFlag.value) return
  flagInput.value = candidate

  submittingFlag.value = true
  flagMessage.value = ''
  flagError.value = false
  flagSuccess.value = false
  flagStoppedSession.value = !!activeLab.value?.session

  const achievementIdsBefore = fetchAchievementIds()

  try {
    const flagUrl = activeCourseId.value
      ? `/exercises/labs/${activeLab.value.lab.id}/submit-flag?course_id=${activeCourseId.value}`
      : `/exercises/labs/${activeLab.value.lab.id}/submit-flag`
    const { data } = await axios.post(flagUrl, { flag: candidate })

    flagMessage.value = data.message

    if (data.correct) {
      flagSuccess.value = true
      stopHintTimer()
      pendingPulseLab.value = {
        id: activeLab.value.lab.id,
        name: activeLab.value.lab.name,
      }
      openCelebration(data, achievementIdsBefore)
      // The backend commits the completion before it responds, so refresh
      // immediately. Waiting used to leave the next lab locked until the
      // delayed refresh landed; a second refresh catches the background
      // session stop (Docker teardown can take a while).
      if (courseExercisesLink.value) {
        pendingCourseRedirect = courseExercisesLink.value
      } else {
        activeLab.value = null
        await fetchTrack(route.params.trackSlug)
        setTimeout(() => fetchTrack(route.params.trackSlug), 3000)
      }
    } else {
      flagError.value = true
      nextTick(() => {
        const input = document.getElementById('lab-flag-input')
        input?.focus()
        input?.select()
      })
    }
  } catch (error) {
    flagMessage.value = parseApiError(error, 'Could not submit the flag. Check the value and try again.')
    flagError.value = true
    nextTick(() => document.getElementById('lab-flag-input')?.focus())
  } finally {
    submittingFlag.value = false
  }
}

const requestHint = async () => {
  if (requestingHint.value) return
  requestingHint.value = true
  hintMessage.value = ''

  try {
    const { data } = await axios.get(`/exercises/labs/${activeLab.value.lab.id}/hint`)

    if (data.hint) {
      receivedHints.value.push({
        text: data.hint,
        number: data.hint_number || receivedHints.value.length + 1
      })
      if (data.hint_number !== undefined) activeLab.value.lab.hints_used = data.hint_number
      if (data.hints_total !== undefined) activeLab.value.lab.hints_total = data.hints_total
      if (data.hints_available !== undefined) activeLab.value.lab.hints_available = data.hints_available

      if (data.hints_remaining !== undefined && data.hints_remaining > 0) {
        hintMessage.value = ''
        stopHintTimer()
      } else if (data.next_unlock_in_seconds !== undefined) {
        hintUnlockSeconds.value = data.next_unlock_in_seconds
        hintMessage.value = `Next hint unlocks in ${hintUnlockTime.value}`
        startHintTimer()
      } else if (data.next_unlock_in_minutes) {
        hintUnlockSeconds.value = data.next_unlock_in_minutes * 60
        hintMessage.value = `Next hint unlocks in ${hintUnlockTime.value}`
        startHintTimer()
      } else {
        hintMessage.value = ''
        stopHintTimer()
      }
    } else if (data.message) {
      if (data.next_unlock_in_seconds !== undefined) {
        hintUnlockSeconds.value = data.next_unlock_in_seconds
        hintMessage.value = data.message || `Next hint unlocks in ${hintUnlockTime.value}`
        startHintTimer()
      } else if (data.next_unlock_in_minutes) {
        hintUnlockSeconds.value = data.next_unlock_in_minutes * 60
        hintMessage.value = data.message || `Next hint unlocks in ${hintUnlockTime.value}`
        startHintTimer()
      } else {
        hintMessage.value = data.message
        stopHintTimer()
        hintUnlockSeconds.value = 0
      }
      if (data.hints_available !== undefined) activeLab.value.lab.hints_available = data.hints_available
      if (data.hints_total !== undefined) activeLab.value.lab.hints_total = data.hints_total
      if (data.hints_revealed !== undefined) activeLab.value.lab.hints_used = data.hints_revealed
    } else {
      stopHintTimer()
      hintUnlockSeconds.value = 0
    }
  } catch (error) {
    console.error('Failed to get hint:', error)
    hintMessage.value = 'Failed to retrieve hint'
  } finally {
    requestingHint.value = false
  }
}

const startHintTimer = () => {
  stopHintTimer()
  if (hintUnlockSeconds.value > 0) {
    hintTimerInterval = setInterval(() => {
      if (hintUnlockSeconds.value > 0) {
        hintUnlockSeconds.value--
        if (hintUnlockTime.value) {
          hintMessage.value = `Next hint unlocks in ${hintUnlockTime.value}`
        }
      } else {
        stopHintTimer()
        hintMessage.value = ''
      }
    }, 1000)
  }
}

const stopHintTimer = () => {
  if (hintTimerInterval) {
    clearInterval(hintTimerInterval)
    hintTimerInterval = null
  }
}

// Two visibility-gated usePoll instances cover the two speeds: a 3s
// boot-progress poll that hands off to the normal 10s poll once every
// container reports ready. Both pause while the tab is hidden and clean
// themselves up on unmount.

// Hints and scenarios share the platform markdown path. The shared helper
// escapes angle-bracket placeholders before marked sees them; scenarios also
// unwrap hard-wrapped lines so paragraphs flow naturally.
const renderMarkdown = (text) => renderLabMarkdown(text)

const renderScenario = (text) => renderLabMarkdown(text, { unwrap: true })

// Lifecycle
onMounted(async () => {
  loadCelebrationEffect()
  const slug = route.params.trackSlug
  if (!slug) {
    router.push('/exercises')
    return
  }

  // Support deep-link to specific lab
  const labId = route.query.labId
  const courseIdParam = route.query.courseId
  if (courseIdParam) {
    activeCourseId.value = Number(courseIdParam)
  }
  const wikiSlugParam = route.query.wikiSlug
  if (wikiSlugParam) {
    activeWikiSlug.value = wikiSlugParam
  } else if (activeCourseId.value && !activeWikiSlug.value) {
    // Fetch course wiki_slug if we have a courseId but no wikiSlug param
    try {
      const token = localStorage.getItem('token')
      const { data } = await axios.get(`/courses/${activeCourseId.value}`, {
        headers: token ? { 'Authorization': `Bearer ${token}` } : {}
      })
      if (data.wiki_slug) {
        activeWikiSlug.value = data.wiki_slug
      }
    } catch { /* ignore */ }
  }

  await fetchTrack(slug)

  if (labId) {
    await openActiveLab({ id: Number(labId) })
    // Keep the lab and tab in the URL so a refresh or a shared link restores
    // the same workspace; the course context still travels with it.
    const carried = { labId: String(labId), tab: workspaceTab.value }
    if (route.query.courseId) carried.courseId = route.query.courseId
    if (route.query.wikiSlug) carried.wikiSlug = route.query.wikiSlug
    router.replace({ path: `/exercises/${slug}`, query: carried })
  }

  timerInterval = setInterval(() => {
    if (activeLab.value?.session?.is_paused) return
    if (localTimeRemaining.value > 0) {
      localTimeRemaining.value--
    }
  }, 1000)
})

onUnmounted(() => {
  if (timerInterval) clearInterval(timerInterval)
  stopHintTimer()
  stopSpawnTimer()
})

// When the countdown hits zero, keep the panel open and show an explicit
// expiry notice with a relaunch action instead of silently closing it.
// Guard on an actual session so opening a session-less lab (which resets the
// countdown to zero) cannot trigger the notice.
watch(timeRemaining, (val) => {
  if (val === '00:00:00' && activeLab.value?.session) {
    activeLab.value.session = null
    sessionExpired.value = true
    fetchTrack(route.params.trackSlug)
  }
})
</script>

<style scoped>
.track-page {
  min-height: 100vh;
  padding: 2rem;
  background: var(--bg-primary);
}

.track-page--panel-open {
  padding-bottom: 75vh;
}

.track-state {
  max-width: 640px;
  margin: 3rem auto;
  padding: 1.5rem;
  border: 1px solid var(--border-color);
  border-radius: 16px;
  background: var(--bg-secondary);
  text-align: center;
}

.track-state h1 {
  margin: 0 0 0.5rem;
  color: var(--text-primary);
  font-size: 1.25rem;
}

.track-state p {
  margin: 0 0 1.25rem;
  color: var(--text-secondary);
  line-height: 1.55;
}

.track-state__actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 0.75rem;
}

/* Breadcrumb */
.track-breadcrumb {
  margin-bottom: 1.5rem;
}

.breadcrumb-link {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  color: var(--text-secondary);
  text-decoration: none;
  font-size: 0.875rem;
  transition: color 0.2s ease;
}

.breadcrumb-link:hover {
  color: var(--text-primary);
}

.breadcrumb-link svg {
  width: 18px;
  height: 18px;
}

/* Track Header */
.track-header {
  padding: 1.5rem 2rem;
  background: var(--bg-secondary);
  border-radius: 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.track-header__left {
  display: flex;
  align-items: center;
  gap: 1rem;
  min-width: 0;
}

.track-header__icon {
  width: 48px;
  height: 48px;
  background: var(--bg-tertiary);
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--track-color);
}

.track-header__icon svg {
  width: 28px;
  height: 28px;
}

.track-header__title {
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 0.25rem;
  overflow-wrap: anywhere;
}

.track-header__description {
  color: var(--text-secondary);
  font-size: 0.875rem;
  overflow-wrap: anywhere;
}

.track-header__stats {
  display: flex;
  gap: 2rem;
}

.stat-item {
  text-align: center;
}

.stat-value {
  display: block;
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--text-primary);
}

.stat-label {
  font-size: 0.75rem;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

/* Track-level VM panel */
/* Per-level compact VM status strip */
.level-vm-strip {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 1rem;
  margin: 0 0.5rem;
  background: rgba(30, 41, 59, 0.4);
  border: 1px solid rgba(71, 85, 105, 0.25);
  border-radius: 8px;
  flex-wrap: wrap;
}
.level-vm-strip__icon {
  width: 18px;
  height: 18px;
  color: var(--accent);
  flex-shrink: 0;
}
.level-vm-chip {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  padding: 0.2rem 0.6rem;
  border-radius: 999px;
  font-size: 0.75rem;
  background: rgba(51, 65, 85, 0.5);
  border: 1px solid rgba(71, 85, 105, 0.3);
}
.level-vm-chip__dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  flex-shrink: 0;
}
.level-vm-chip--clickable { cursor: pointer; transition: border-color 0.2s, background 0.2s; }
.level-vm-chip--clickable:hover { border-color: rgba(148, 163, 184, 0.5); background: rgba(51, 65, 85, 0.7); }
.level-vm-chip--clickable.level-vm-chip--offline:hover { border-color: rgba(34, 197, 94, 0.4); }
.level-vm-chip--clickable.level-vm-chip--ready:hover { border-color: rgba(239, 68, 68, 0.4); }
.level-vm-chip--ready .level-vm-chip__dot { background: var(--success); }
.level-vm-chip--booting .level-vm-chip__dot { background: var(--warning); animation: pulse 1.5s infinite; }
.level-vm-chip--offline .level-vm-chip__dot { background: var(--text-muted); }
.level-vm-chip__name {
  font-weight: 600;
  color: var(--text-primary);
}
.level-vm-chip__state {
  color: var(--text-muted);
}
.level-vm-chip--ready .level-vm-chip__state { color: var(--success); }
.level-vm-chip--booting .level-vm-chip__state { color: var(--warning); }
@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

/* Levels */
.cert-pathways {
  margin: 0 0 1.25rem;
  border: 1px solid var(--border-color);
  border-radius: 12px;
  background: var(--bg-secondary);
  overflow: hidden;
}

.cert-pathways__summary {
  display: flex;
  align-items: center;
  gap: 0.7rem;
  padding: 0.85rem 1rem;
  cursor: pointer;
  list-style: none;
}

.cert-pathways__summary::-webkit-details-marker {
  display: none;
}

.cert-pathways__summary:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: -2px;
}

.cert-pathways__icon {
  display: grid;
  place-items: center;
  width: 34px;
  height: 34px;
  flex-shrink: 0;
  border-radius: 9px;
  background: color-mix(in srgb, var(--accent) 14%, var(--bg-tertiary));
  color: var(--accent);
}

.cert-pathways__icon svg {
  width: 18px;
  height: 18px;
}

.cert-pathways__heading {
  display: flex;
  flex-direction: column;
  gap: 0.1rem;
  min-width: 0;
}

.cert-pathways__heading strong {
  color: var(--text-primary);
  font-size: 0.86rem;
}

.cert-pathways__heading small {
  color: var(--text-muted);
  font-size: 0.7rem;
}

.cert-pathways__chevron {
  margin-left: auto;
  color: var(--text-muted);
  transition: transform 0.18s ease;
}

.cert-pathways__chevron svg {
  width: 17px;
  height: 17px;
  display: block;
}

.cert-pathways[open] .cert-pathways__chevron {
  transform: rotate(180deg);
}

.cert-pathways__body {
  padding: 0 1rem 1rem;
  border-top: 1px solid var(--border-color);
}

.cert-pathways__summary-text {
  margin: 0.85rem 0;
  color: var(--text-secondary);
  font-size: 0.8rem;
  line-height: 1.5;
}

.cert-pathways__grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.75rem;
}

.cert-pathways__grid section {
  min-width: 0;
  padding: 0.7rem 0.75rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-primary);
}

.cert-pathways__grid h3 {
  margin: 0 0 0.4rem;
  color: var(--text-muted);
  font-size: 0.66rem;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.cert-pathways__grid ul {
  margin: 0;
  padding: 0;
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
}

.cert-pathways__grid li {
  color: var(--text-primary);
  font-size: 0.74rem;
  line-height: 1.4;
}

.cert-pathways__grid li::before {
  content: '·';
  margin-right: 0.35rem;
  color: var(--accent);
  font-weight: 800;
}

.cert-pathways__roles {
  margin: 0.85rem 0 0;
  color: var(--text-secondary);
  font-size: 0.76rem;
  line-height: 1.5;
}

.cert-pathways__roles strong {
  color: var(--text-primary);
}

.cert-pathways__footer {
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
  margin-top: 0.85rem;
  padding-top: 0.7rem;
  border-top: 1px solid var(--border-color);
}

.cert-pathways__links {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem 0.9rem;
}

.cert-pathways__footer a {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  align-self: flex-start;
  color: var(--accent);
  font-size: 0.78rem;
  font-weight: 600;
  text-decoration: none;
}

.cert-pathways__footer a:hover {
  text-decoration: underline;
}

.cert-pathways__footer a svg {
  width: 13px;
  height: 13px;
}

.cert-pathways__footer span {
  color: var(--text-muted);
  font-size: 0.66rem;
  line-height: 1.45;
}

@media (max-width: 900px) {
  .cert-pathways__grid {
    grid-template-columns: 1fr;
  }
}

.levels-container {
  background: var(--bg-secondary);
  border-radius: 16px;
  padding: 1rem;
}

.level-section {
  margin-bottom: 0.5rem;
  border-radius: 8px;
  overflow: hidden;
  background: var(--bg-primary);
}

.level-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.75rem;
  padding: 1rem 1.5rem;
  cursor: pointer;
  transition: background 0.2s ease;
}

.level-header:hover {
  background: var(--bg-tertiary);
}

.level-header__main {
  display: flex;
  align-items: center;
  flex: 1 1 auto;
  gap: 1rem;
  min-width: 0;
  padding: 0;
  border: 0;
  background: transparent;
  color: inherit;
  font: inherit;
  text-align: left;
  cursor: pointer;
}

.level-header__main:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
  border-radius: 6px;
}

.level-info {
  display: block;
  min-width: 0;
}

.level-title,
.level-description {
  display: block;
}

.level-header__left {
  display: flex;
  align-items: center;
  gap: 1rem;
  min-width: 0;
}

.level-info {
  min-width: 0;
}

.level-number {
  width: 36px;
  height: 36px;
  background: var(--bg-tertiary);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  color: var(--text-primary);
}

.level-title {
  font-size: 1rem;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 0.125rem;
  overflow-wrap: anywhere;
}

.level-description {
  font-size: 0.875rem;
  color: var(--text-secondary);
  overflow-wrap: anywhere;
}

.level-header__right {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  flex-wrap: wrap;
  gap: 0.5rem 1rem;
}

.level-progress {
  font-size: 0.875rem;
  color: var(--text-secondary);
}

.level-certificate-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  padding: 0.3rem 0.65rem;
  border-radius: 999px;
  border: 1px solid rgba(176, 141, 60, 0.5);
  background: rgba(245, 158, 11, 0.12);
  color: var(--warning);
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.02em;
  cursor: pointer;
  transition: all 0.18s ease;
}

.level-certificate-btn svg {
  width: 14px;
  height: 14px;
}

.level-certificate-btn:hover {
  background: rgba(245, 158, 11, 0.22);
  border-color: var(--warning);
}

.level-progress-ring {
  width: 36px;
  height: 36px;
}

.level-progress-ring svg {
  width: 100%;
  height: 100%;
  transform: rotate(-90deg);
}

.ring-bg {
  fill: none;
  stroke: var(--bg-tertiary);
  stroke-width: 3;
}

.ring-fill {
  fill: none;
  stroke: var(--track-color, #22c55e);
  stroke-width: 3;
  stroke-linecap: round;
  transition: stroke-dasharray 0.3s ease;
}

.level-progress-ring--complete .ring-fill {
  stroke: var(--success);
}

.level-progress-ring--complete .ring-bg {
  fill: rgba(34, 197, 94, 0.1);
}

.level-toggle {
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  padding: 0;
  border: 0;
  border-radius: 10px;
  background: transparent;
  color: var(--text-secondary);
  cursor: pointer;
}

.level-toggle:hover {
  background: var(--bg-tertiary);
  color: var(--text-primary);
}

.level-toggle:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.level-chevron {
  width: 20px;
  height: 20px;
  color: currentColor;
  transition: transform 0.2s ease;
}

.level-section--expanded .level-chevron {
  transform: rotate(180deg);
}

/* Labs List */
.labs-list {
  border-top: 1px solid var(--border-color);
}

.lab-row {
  display: flex;
  align-items: center;
  padding: 1rem 1.5rem;
  gap: 1rem;
  border-bottom: 1px solid var(--border-color);
  transition: background 0.2s ease;
}

.lab-row:last-child {
  border-bottom: none;
}

.lab-row:hover {
  background: rgba(255, 255, 255, 0.02);
}

.lab-row--current {
  background: rgba(34, 197, 94, 0.05);
  border-left: 3px solid var(--success);
}

.lab-row--active {
  background: var(--accent-bg);
  border-left: 3px solid var(--accent);
}

.lab-row--locked {
  background: color-mix(in srgb, var(--bg-secondary) 55%, transparent);
}

.lab-row__status {
  flex-shrink: 0;
}

.status-icon {
  width: 24px;
  height: 24px;
}

.status-icon--active { color: var(--accent); }
.status-icon--current { color: var(--warning); }
.status-icon--locked { color: var(--text-muted); }
.status-icon--available { color: var(--text-secondary); }

.status-bar {
  display: inline-block;
  width: 4px;
  height: 20px;
  border-radius: 2px;
}

.status-bar--completed {
  background: var(--success);
}

.lab-row--completed {
  border-left: 3px solid var(--success);
  background: rgba(34, 197, 94, 0.05);
  opacity: 1;
}

.lab-row--completed .lab-row__title {
  color: var(--text-primary);
}

.lab-status {
  display: inline-flex;
  align-items: center;
  padding: 0.1rem 0.45rem;
  border: 1px solid var(--border-color);
  border-radius: 999px;
  font-size: 0.66rem;
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  white-space: nowrap;
}

.knowledge-check-link {
  display: inline-flex;
  align-items: center;
  min-height: 24px;
  border: 0;
  background: transparent;
  color: var(--accent-text);
  font-size: 0.7rem;
  font-weight: 600;
  cursor: pointer;
  padding: 0;
  text-decoration: underline;
  text-underline-offset: 2px;
}

.knowledge-check-link:hover { color: var(--text-primary); }

.lab-status--completed {
  border-color: color-mix(in srgb, var(--success) 45%, var(--border-color));
  background: color-mix(in srgb, var(--success) 12%, transparent);
  color: var(--success);
}

.lab-status--active {
  border-color: color-mix(in srgb, var(--accent) 45%, var(--border-color));
  background: var(--accent-bg);
  color: var(--accent);
}

.lab-status--current {
  border-color: color-mix(in srgb, var(--warning) 45%, var(--border-color));
  background: color-mix(in srgb, var(--warning) 12%, transparent);
  color: var(--warning);
}

.lab-status--locked {
  color: var(--text-muted);
}

.lab-status--contract {
  border-color: color-mix(in srgb, var(--warning) 45%, var(--border-color));
  background: color-mix(in srgb, var(--warning) 10%, transparent);
  color: var(--warning);
}
.kvm-badge {
  display: inline-block;
  font-size: 0.6rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  padding: 0.1rem 0.4rem;
  border-radius: 4px;
  background: rgba(245, 158, 11, 0.15);
  color: var(--warning);
  margin-left: 0.5rem;
}

.drill-badge {
  display: inline-block;
  font-size: 0.6rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  padding: 0.1rem 0.4rem;
  border-radius: 4px;
  background: rgba(59, 130, 246, 0.15);
  color: var(--accent-text);
  margin-left: 0.5rem;
  vertical-align: middle;
  position: relative;
  top: -1px;
}

.lab-row__content {
  flex: 1;
  min-width: 0;
}

.bonus-badge {
  display: inline-block;
  font-size: 0.6rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  padding: 0.1rem 0.4rem;
  border-radius: 4px;
  background: var(--warning-bg);
  color: var(--warning);
  margin-left: 0.5rem;
  vertical-align: middle;
}

.lab-row__title {
  font-size: 0.9375rem;
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 0.25rem;
  overflow-wrap: anywhere;
}

.lab-row__title-btn {
  background: none;
  border: 0;
  padding: 0;
  margin: 0;
  font: inherit;
  color: inherit;
  text-align: left;
  cursor: pointer;
}

.lab-row__title-btn:hover {
  text-decoration: underline;
  text-underline-offset: 2px;
}

.lab-row__title-btn:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
  border-radius: 3px;
}

.lab-row__scenario-brief {
  color: var(--text-secondary);
  font-size: 0.875rem;
  margin-top: 0.25rem;
  margin-bottom: 0.5rem;
  line-height: 1.4;
  overflow-wrap: anywhere;
}

.lab-row__meta {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.lab-difficulty {
  font-size: 0.75rem;
  padding: 0.125rem 0.5rem;
  border-radius: 4px;
  font-weight: 500;
}

.lab-chapter {
  font-size: 0.75rem;
  color: var(--text-muted);
  font-weight: 600;
  letter-spacing: 0.02em;
}

.lab-difficulty--beginner { background: var(--success-bg); color: var(--success); }
.lab-difficulty--intermediate { background: var(--warning-bg); color: var(--warning); }
.lab-difficulty--advanced { background: var(--danger-bg); color: var(--danger); }

.lab-duration {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  font-size: 0.75rem;
  color: var(--text-secondary);
}

.lab-duration svg {
  width: 14px;
  height: 14px;
}

.lab-tool {
  font-size: 0.75rem;
  color: var(--text-muted);
  background: var(--bg-tertiary);
  padding: 0.125rem 0.5rem;
  border-radius: 4px;
}

.lab-row__actions {
  display: flex;
  gap: 0.75rem;
  flex-shrink: 0;
}

.locked-text {
  font-size: 0.75rem;
  color: var(--text-muted);
}

/* Buttons */
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  padding: 0.5rem 1rem;
  border-radius: 6px;
  font-weight: 500;
  font-size: 0.875rem;
  border: none;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn--sm {
  padding: 0.375rem 0.75rem;
  font-size: 0.8125rem;
}

.btn--primary {
  background: var(--accent);
  color: white;
}

.btn--primary:hover:not(:disabled) {
  filter: brightness(1.08);
}

.btn--secondary {
  background: var(--bg-tertiary);
  color: var(--text-primary);
}

.btn--secondary:hover:not(:disabled) {
  background: var(--nav-label);
}

.btn--danger {
  background: var(--danger);
  color: white;
}

.btn--danger:hover:not(:disabled) {
  filter: brightness(1.08);
}

.btn--workbook {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: var(--bg-tertiary);
  color: var(--text-primary);
  border: 1px solid var(--border-color);
  border-radius: 6px;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s, border-color 0.2s, color 0.2s, transform 0.1s;
  width: 100%;
  justify-content: center;
}

.btn--workbook:disabled,
.btn--workbook:disabled:hover {
  background: var(--bg-tertiary, #2a3142);
  color: var(--text-muted, #8892a4);
  border-color: var(--border-color);
  cursor: not-allowed;
}

.workbook-hint--unavailable {
  color: var(--warning);
}

.btn--workbook:hover {
  background: var(--accent-bg);
  border-color: var(--accent);
  color: var(--accent-text);
  transform: translateY(-1px);
}

.btn--workbook:active {
  transform: translateY(0);
}

.btn--workbook .btn-icon {
  width: 18px;
  height: 18px;
  flex-shrink: 0;
}

.btn--workbook .btn-icon--external {
  width: 14px;
  height: 14px;
  opacity: 0.7;
}

.workbook-hint {
  color: var(--text-secondary);
  font-size: 0.85rem;
  margin-bottom: 12px;
}

.workbook-btn-row {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.workbook-btn-row .btn-icon {
  width: 14px;
  height: 14px;
  flex-shrink: 0;
}

.btn--workbook-sm {
  background: var(--bg-tertiary) !important;
  color: var(--text-primary) !important;
  border: 1px solid var(--border-color);
}

.btn--workbook-sm:hover {
  background: var(--accent-bg) !important;
  border-color: var(--accent);
  color: var(--accent-text) !important;
}

/* Active Lab Panel */
.active-lab-panel {
  position: fixed;
  bottom: 0;
  left: var(--app-sidebar-width, 250px);
  right: 0;
  max-height: 70vh;
  background: var(--bg-secondary);
  border-top: 1px solid var(--border-color);
  border-radius: 16px 16px 0 0;
  box-shadow: 0 -4px 20px rgba(0, 0, 0, 0.3);
  z-index: 100;
  overflow-y: auto;
}

.exercise-stopping {
  position: absolute;
  inset: 0;
  z-index: 20;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  padding: 1.5rem;
  background: rgba(10, 12, 24, 0.82);
  -webkit-backdrop-filter: blur(3px);
  backdrop-filter: blur(3px);
  color: #f8fafc;
  text-align: center;
}

.exercise-stopping__spinner {
  width: 34px;
  height: 34px;
  border: 3px solid rgba(248, 250, 252, 0.25);
  border-top-color: #f8fafc;
  border-radius: 50%;
  animation: exercise-stopping-spin 0.8s linear infinite;
}

.exercise-stopping strong {
  font-size: 1rem;
}

.exercise-stopping p {
  max-width: 32rem;
  margin: 0;
  color: #cbd5e1;
  font-size: 0.85rem;
  line-height: 1.45;
}

@keyframes exercise-stopping-spin {
  to { transform: rotate(360deg); }
}

@media (prefers-reduced-motion: reduce) {
  .exercise-stopping__spinner {
    animation: none;
  }
}

.active-lab-panel__header {
  position: sticky;
  top: 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 0.75rem;
  padding: 1rem 1.5rem;
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);
  z-index: 10;
}

.active-lab-panel__title-group {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.75rem;
  min-width: 0;
}

.lab-tools-menu {
  position: relative;
}

.lab-tools-menu > summary {
  list-style: none;
  cursor: pointer;
}

.lab-tools-menu > summary::-webkit-details-marker {
  display: none;
}

.lab-tools-menu > summary::marker {
  content: '';
}

.lab-tools-menu__items {
  position: absolute;
  top: calc(100% + 0.35rem);
  left: 0;
  z-index: 40;
  display: grid;
  gap: 0.35rem;
  min-width: 190px;
  padding: 0.5rem;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  background: var(--bg-secondary);
  box-shadow: 0 14px 30px rgba(0, 0, 0, 0.28);
}

.lab-tools-menu__items .btn {
  justify-content: flex-start;
  width: 100%;
}

.contract-notice {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem 0.6rem;
  margin: 0.75rem 1.5rem 0;
  padding: 0.65rem 0.85rem;
  border: 1px solid var(--border-color);
  border-left: 4px solid var(--accent);
  border-radius: 0.5rem;
  background: var(--bg-secondary);
  color: var(--text-secondary);
  font-size: 0.82rem;
}

.contract-notice strong {
  color: var(--text-primary);
}

.contract-notice--warning {
  border-left-color: var(--warning);
  background: color-mix(in srgb, var(--warning) 8%, var(--bg-secondary));
}

.stop-error {
  margin: 0.4rem 0 0;
  padding: 0.5rem 0.7rem;
  border-left: 3px solid var(--danger);
  background: var(--bg-secondary);
  color: var(--text-secondary);
  font-size: 0.82rem;
  border-radius: 0 0.35rem 0.35rem 0;
}

.active-lab-panel__title-group h2 {
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--text-primary);
  overflow-wrap: anywhere;
}

.exam-badge {
  background: #7c2d12;
  color: #fed7aa;
  font-size: 0.72rem;
  padding: 0.22rem 0.5rem;
  border-radius: 4px;
  font-weight: 600;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.active-badge {
  background: var(--accent);
  color: white;
  font-size: 0.75rem;
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  font-weight: 500;
}

.completed-badge {
  background: var(--success);
  color: white;
  font-size: 0.75rem;
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  font-weight: 500;
}

.active-lab-panel__timer-section {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-left: auto;
}

.active-lab-panel__timer {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 1.25rem;
  font-weight: 700;
  font-family: monospace;
  color: var(--success);
}

.active-lab-panel__timer svg {
  width: 20px;
  height: 20px;
}

.timer--warning {
  color: var(--danger);
  animation: pulse 1s infinite;
}

.timer--paused {
  color: var(--warning, #f59e0b);
  animation: none;
}

.extend-btn {
  font-size: 0.875rem;
  padding: 0.25rem 0.75rem;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.close-btn {
  background: transparent;
  border: none;
  color: var(--text-secondary);
  cursor: pointer;
  padding: 0.5rem;
}

.close-btn svg {
  width: 24px;
  height: 24px;
}

.active-lab-panel__body {
  padding: 1.5rem;
}

.active-lab-jump {
  display: none;
}

@media (max-width: 768px) {
  .active-lab-jump {
    position: sticky;
    top: 52px;
    z-index: 40;
    display: flex;
    gap: 0.35rem;
    margin: -1.5rem -1.5rem 1rem;
    padding: 0.5rem 0.75rem;
    background: var(--bg-secondary);
    border-bottom: 1px solid var(--border-color);
    overflow-x: auto;
  }

  .active-lab-jump button {
    flex: 1 0 auto;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-height: 44px;
    padding: 0.4rem 0.7rem;
    border: none;
    border-radius: 8px;
    background: var(--bg-primary);
    color: var(--text-secondary);
    font: inherit;
    font-size: 0.78rem;
    font-weight: 600;
    white-space: nowrap;
    cursor: pointer;
  }

  .active-lab-jump button:active {
    background: var(--accent-bg);
    color: var(--accent);
  }

  .active-lab-panel .panel-section[id] {
    scroll-margin-top: 120px;
  }

  /* Give the last sections enough trailing space to reach the top of the
     panel when a jump-bar button is used. */
  .active-lab-panel__body {
    padding-bottom: 60vh;
  }
}

.active-lab-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1.5rem;
}

/* Desktop exercise workspace: the lab is the main surface, details and the
   flag stay beside it, and the workbook is a full-width pane underneath. */
.active-lab-panel--workspace {
  top: 0;
  bottom: 0;
  height: 100vh;
  height: 100dvh;
  max-height: none;
  border-radius: 0;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

/* Mobile keeps a 78vh cap for the inline panel; the workspace owns the
   viewport instead. */
.active-lab-panel.active-lab-panel--workspace {
  max-height: none;
}

.active-lab-panel--workspace .active-lab-panel__header {
  flex: 0 0 auto;
}

.active-lab-panel__body--workspace {
  flex: 1 1 auto;
  min-height: 0;
  display: flex;
  flex-direction: column;
  padding: 1rem;
}

/* The old panel reserved 60vh for the mobile tab bar. The full-screen
   workspace owns the viewport, so that reserve would collapse the tab pane. */
.active-lab-panel--workspace .active-lab-panel__body--workspace {
  padding-bottom: 0.75rem;
}

.workspace-tabs {
  flex: 0 0 auto;
  display: flex;
  gap: 0.35rem;
  margin-bottom: 0.75rem;
  padding-bottom: 0.35rem;
  border-bottom: 1px solid var(--border-color);
  overflow-x: auto;
  overscroll-behavior-x: contain;
  scrollbar-width: thin;
}

.workspace-tabs__notebook-link {
  align-self: center;
  margin-left: 0.5rem;
  padding: 0.35rem 0.85rem;
  border: 1px solid #334155;
  border-radius: 6px;
  color: #38bdf8;
  font-size: 0.78rem;
  font-weight: 600;
  white-space: nowrap;
  text-decoration: none;
}

.workspace-tabs__notebook-link:hover {
  background: rgba(56, 189, 248, 0.12);
}

.workspace-tabs__tab {
  flex: 0 0 auto;
  padding: 0.35rem 0.85rem;
  border: 1px solid transparent;
  border-radius: 6px;
  background: transparent;
  color: var(--text-secondary);
  font-size: 0.78rem;
  font-weight: 600;
  white-space: nowrap;
  cursor: pointer;}

.workspace-tabs__tab:hover:not(:disabled) {
  background: var(--bg-secondary);
  color: var(--text-primary);
}

.workspace-tabs__tab--active {
  background: var(--bg-secondary);
  border-color: var(--border-color);
  color: var(--text-primary);
}

.workspace-tabs__tab:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.active-lab-grid--workspace.active-lab-grid--tabs {
  display: block;
  flex: 1 1 auto;
  min-height: 0;
  overflow: hidden;
}

.active-lab-grid--tabs > .panel-section,
.active-lab-grid--tabs > .lab-details--workspace {
  height: 100%;
}

.active-lab-grid--tabs > .lab-details--workspace {
  padding-bottom: 0.25rem;
}

.panel-section--desktop-fallback {
  grid-area: rangebox;
  padding: 1.5rem;
  border: 1px solid var(--border-color);
  overflow-y: auto;
}

.desktop-fallback {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 0.85rem;
  max-width: 720px;
}

.desktop-fallback .section-title {
  margin: 0;
}

.desktop-fallback p {
  margin: 0;
  color: var(--text-secondary);
  line-height: 1.6;
}

.desktop-fallback__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.desktop-fallback__meta code {
  font-family: var(--font-mono, monospace);
}

.active-lab-grid--workspace {
  position: relative;
  flex: 1 1 auto;
  display: grid;
  grid-template-columns: minmax(0, 1.5fr) minmax(340px, 1fr);
  grid-template-rows: minmax(0, 1.2fr) minmax(260px, 42vh);
  grid-template-areas:
    "rangebox workbook"
    "details workbook";
  gap: 1rem;
  min-height: 0;
}

.workspace-splitter {
  position: absolute;
  z-index: 8;
  touch-action: none;
  border: 0;
  background: transparent;
  padding: 0;
}

.workspace-splitter--vertical {
  top: 0;
  bottom: 0;
  width: 16px;
  margin-left: -8px;
  cursor: col-resize;
}

.workspace-splitter--horizontal {
  left: 0;
  right: auto;
  height: 16px;
  margin-top: -8px;
  cursor: row-resize;
}

.workspace-splitter::after {
  content: '';
  display: block;
  margin: auto;
  border-radius: 999px;
  background: color-mix(in srgb, var(--border-color) 75%, transparent);
  transition: background 0.15s ease;
}

.workspace-splitter--vertical::after {
  width: 3px;
  height: 100%;
}

.workspace-splitter--horizontal::after {
  width: 100%;
  height: 3px;
}

.workspace-splitter:hover::after,
.workspace-splitter:focus-visible::after {
  background: var(--accent);
}

.workspace-splitter:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

:global(body.workspace-resizing--vertical),
:global(body.workspace-resizing--vertical *) {
  cursor: col-resize !important;
  user-select: none !important;
}

:global(body.workspace-resizing--horizontal),
:global(body.workspace-resizing--horizontal *) {
  cursor: row-resize !important;
  user-select: none !important;
}

.active-lab-grid--workspace.active-lab-grid--workbook-expanded {
  grid-template-columns: minmax(0, 1fr) minmax(460px, 1.25fr);
}

.active-lab-grid--workspace.active-lab-grid--no-workbook {
  grid-template-columns: 1fr;
  grid-template-rows: minmax(0, 1fr) minmax(260px, 42vh);
  grid-template-areas:
    "rangebox"
    "details";
}

.lab-details {
  display: contents;
}

.lab-details--workspace {
  grid-area: details;
  display: flex;
  flex-direction: column;
  gap: 1rem;
  min-height: 0;
  overflow-y: auto;
  padding-right: 0.25rem;
}

.workspace-context {
  position: sticky;
  top: 0;
  z-index: 9;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.4rem;
  padding: 0.5rem 0.25rem;
  margin-bottom: 0.25rem;
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);
}

.workspace-context__label {
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--text-muted);
}

.workspace-context__hints {
  margin-left: auto;
  font-size: 0.78rem;
  color: var(--text-muted);
  white-space: nowrap;
}

.workspace-context__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.35rem;
  margin-left: 0.35rem;
}

.workspace-context__actions .btn {
  white-space: nowrap;
}

@media (max-width: 700px) {
  .workspace-context__actions {
    width: 100%;
    margin-left: 0;
  }

  .workspace-context__actions .btn {
    flex: 1 1 auto;
    justify-content: center;
  }
}

.lab-details--workspace #lab-briefing,
.lab-details--workspace #lab-targets,
.lab-details--workspace #lab-flag,
.lab-details--workspace #lab-hints {
  scroll-margin-top: 3rem;
}

/* The workspace details pane puts the working essentials first: briefing,
   targets, then the flag. Supporting evidence and help follow in the scroll. */
.lab-details--workspace #lab-briefing {
  order: 1;
}

.lab-details--workspace #lab-targets {
  order: 2;
}

.lab-details--workspace #lab-flag {
  order: 3;
  position: static;
  padding: 0.75rem 0.9rem;
  border: 1px solid var(--border-color);
  border-left: 3px solid var(--accent);
  box-shadow: none;
}

.lab-details--workspace .panel-disclosure {
  order: 20;
}

.lab-details--workspace #lab-hints {
  order: 30;
}

.lab-details--workspace #lab-flag .section-title {
  margin-bottom: 0.5rem;
}

.lab-details--workspace #lab-flag .flag-guidance {
  display: none;
}

.lab-details--workspace #lab-flag .flag-autostop-warning {
  margin-top: 0.45rem;
  padding: 0.45rem 0.6rem;
  font-size: 0.72rem;
  line-height: 1.35;
}

.lab-details--workspace #lab-flag .review-request {
  margin-top: 0.5rem;
}

.lab-details--workspace #lab-flag .review-request__note {
  display: none;
}

.panel-section--rangebox,
.panel-section--workbook,
.panel-section--briefing {
  display: flex;
  flex-direction: column;
  min-height: 0;
  padding: 0;
  overflow: hidden;
  border: 1px solid var(--border-color);
}

.panel-section--rangebox {
  grid-area: rangebox;
}

.panel-section--workbook {
  grid-area: workbook;
}

.workspace-frame__head {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.5rem 0.75rem;
  padding: 0.55rem 0.8rem;
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);
}

.active-lab-grid--workspace .workspace-frame__hint {
  display: none;
}

.workspace-frame__head .section-title {
  margin: 0;
  min-width: 0;
}

.workspace-frame__actions {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 0.5rem;
  margin-left: auto;
  min-width: 0;
}

.workspace-frame__hint {
  font-size: 0.72rem;
  line-height: 1.35;
  color: var(--text-muted);
}

.workspace-rangebox {
  flex: 1 1 auto;
  min-height: 0;
  padding: 0.35rem;
  background: #0a0a1a;
}

.workspace-rangebox :deep(.rangebox) {
  height: 100%;
  margin: 0;
  border: 0;
  border-radius: 0;
}

.workspace-rangebox :deep(.rangebox__viewport) {
  min-height: 0;
}

.workspace-workbook {
  flex: 1 1 auto;
  min-height: 0;
  background: var(--bg-primary);
}

.workspace-workbook iframe {
  display: block;
  width: 100%;
  height: 100%;
  border: 0;
}

.workspace-empty {
  padding: 1rem;
  color: var(--text-secondary);
  font-size: 0.9rem;
  line-height: 1.55;
}

@media (max-width: 1100px) {
  .active-lab-grid--workspace {
    grid-template-columns: 1fr;
    grid-template-rows: minmax(300px, 48vh) minmax(280px, auto) minmax(190px, 34vh);
    grid-template-areas:
      "rangebox"
      "details"
      "workbook";
    overflow-y: auto;
  }

  .lab-details--workspace {
    overflow: visible;
  }

  .lab-details--workspace #lab-flag {
    position: static;
    box-shadow: none;
  }

  .workspace-frame__hint {
    display: none;
  }
}

@media (max-width: 768px) {
  /* Leave the compact app top bar visible above the full-screen workspace. */
  .active-lab-panel.active-lab-panel--workspace {
    top: 56px;
    height: calc(100vh - 56px);
    height: calc(100dvh - 56px);
  }

  .workspace-tabs {
    overflow-x: auto;
    flex-wrap: nowrap;
    scrollbar-width: none;
    -webkit-overflow-scrolling: touch;
  }

  .workspace-tabs::-webkit-scrollbar {
    display: none;
  }

  .workspace-tabs__tab,
  .workspace-tabs__notebook-link {
    flex: 0 0 auto;
    min-height: 44px;
    padding: 0.5rem 0.8rem;
    white-space: nowrap;
  }

  .active-lab-panel__header {
    padding: 0.55rem 0.75rem;
  }
}

@media (max-height: 720px) {
  .active-lab-grid--workspace {
    grid-template-rows: minmax(0, 1fr) minmax(150px, 28vh);
  }
}

.panel-section {
  background: var(--bg-primary);
  border-radius: 8px;
  padding: 1rem;
}

.panel-section--full {
  grid-column: 1 / -1;
}

/* Secondary exercise detail is collapsed by default so the working pane is
   short: the flag form, network targets, and hints stay visible. */
.panel-disclosure {
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 8px;
  padding: 0.6rem 0.85rem;
}

.panel-disclosure + .panel-disclosure {
  margin-top: 0;
}

.panel-disclosure__summary {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  min-height: 2rem;
  color: var(--text-secondary);
  font-size: 0.82rem;
  font-weight: 600;
  cursor: pointer;
  list-style: none;
}

.panel-disclosure__summary::-webkit-details-marker {
  display: none;
}

.panel-disclosure__summary::after {
  content: '+';
  margin-left: auto;
  color: var(--text-muted);
  font-size: 1rem;
  font-weight: 700;
}

.panel-disclosure[open] > .panel-disclosure__summary::after {
  content: '−';
}

.panel-disclosure__summary:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
  border-radius: 4px;
}

.panel-disclosure__count {
  margin-left: auto;
  padding: 0.05rem 0.4rem;
  border-radius: 999px;
  background: var(--bg-tertiary);
  color: var(--text-muted);
  font-size: 0.68rem;
  font-weight: 600;
}

.panel-disclosure__summary + * {
  margin-top: 0.7rem;
}

.panel-disclosure__toggle {
  margin-top: 0.5rem;
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--accent-text);
  font-size: 0.78rem;
  font-weight: 600;
  cursor: pointer;
}

.panel-disclosure__toggle:hover {
  text-decoration: underline;
}

.panel-disclosure__toggle:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
  border-radius: 4px;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-bottom: 1rem;
}

.section-title svg {
  width: 18px;
  height: 18px;
}

.exercise-reaction__lead {
  margin: -0.35rem 0 0.8rem;
  color: var(--text-secondary);
  font-size: 0.82rem;
  line-height: 1.5;
}

.exercise-reaction__buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 0.6rem;
}

.exercise-reaction__btn {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  padding: 0.5rem 0.9rem;
  border: 1px solid var(--border-color);
  border-radius: 999px;
  background: var(--bg-secondary);
  color: var(--text-primary);
  font-size: 0.82rem;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.15s ease, border-color 0.15s ease, background 0.15s ease;
}

.exercise-reaction__btn:hover:not(:disabled) {
  transform: translateY(-1px);
  border-color: var(--accent);
}

.exercise-reaction__btn--active {
  border-color: var(--accent);
  background: color-mix(in srgb, var(--accent) 16%, var(--bg-secondary));
  box-shadow: 0 0 0 1px color-mix(in srgb, var(--accent) 35%, transparent);
}

.exercise-reaction__btn:disabled {
  opacity: 0.6;
  cursor: wait;
}

.exercise-reaction__message {
  margin: 0.7rem 0 0;
  color: var(--success);
  font-size: 0.76rem;
}

.exercise-reaction__message--error {
  color: var(--danger);
}

.exercise-reaction-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 0.7rem 1.25rem;
  border-bottom: 1px solid var(--border-color);
  background: color-mix(in srgb, var(--accent) 4%, var(--bg-secondary));
}

.exercise-reaction-bar__text {
  display: flex;
  flex-direction: column;
  gap: 0.1rem;
  min-width: 0;
}

.exercise-reaction-bar__text strong {
  color: var(--text-primary);
  font-size: 0.84rem;
}

.exercise-reaction-bar__text span {
  color: var(--text-muted);
  font-size: 0.7rem;
}

.exercise-reaction-bar__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.45rem;
  flex-shrink: 0;
}

.exercise-reaction-bar--disabled {
  background: var(--bg-secondary);
}

.exercise-reaction-bar--disabled .exercise-reaction__btn {
  opacity: 0.55;
  cursor: not-allowed;
}

.exercise-reaction-bar__actions .exercise-reaction__message {
  margin: 0 0 0 0.35rem;
}

.exercise-reaction__btn svg {
  width: 15px;
  height: 15px;
}

@media (max-width: 640px) {
  .exercise-reaction-bar {
    flex-direction: column;
    align-items: flex-start;
    padding: 0.7rem 1rem;
  }

  .exercise-reaction-bar__actions {
    width: 100%;
  }

  .exercise-reaction-bar__actions .exercise-reaction__message {
    width: 100%;
    margin-left: 0;
  }
}

.objectives-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.objectives-list li {
  position: relative;
  padding-left: 1.5rem;
  margin-bottom: 0.5rem;
  color: var(--text-primary);
  font-size: 0.9375rem;
}

.objectives-list li::before {
  content: '\25CB';
  position: absolute;
  left: 0;
  color: var(--text-secondary);
}

.panel-section--scenario {
  grid-column: 1 / -1;
  background: var(--bg-primary);
  border-left: 4px solid var(--accent);
}








.scenario-content {
  color: var(--text-primary);
  line-height: 1.6;
  font-size: 0.9375rem;
}

.scenario-content :deep(p) { margin: 0 0 1rem 0; }
.scenario-content :deep(p:last-child) { margin-bottom: 0; }

.scenario-content :deep(pre) {
  background: #1e1e1e;
  padding: 12px;
  border-radius: 4px;
  overflow-x: auto;
  margin: 12px 0;
}

.scenario-content :deep(code) {
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 13px;
  background: #1e1e1e;
  padding: 2px 6px;
  border-radius: 3px;
  color: #d4d4d4;
}

.scenario-content :deep(pre code) { background: transparent; padding: 0; }
.scenario-content :deep(strong) { color: #93c5fd; font-weight: 600; }
.scenario-content :deep(ul), .scenario-content :deep(ol) { margin: 0.75rem 0; padding-left: 1.5rem; }
.scenario-content :deep(li) { margin-bottom: 0.5rem; }
.scenario-content :deep(li:last-child) { margin-bottom: 0; }
.scenario-content :deep(h1), .scenario-content :deep(h2), .scenario-content :deep(h3) {
  color: var(--text-primary);
  margin: 1rem 0 0.5rem 0;
}
.scenario-content :deep(table) { border-collapse: collapse; width: 100%; margin: 0.75rem 0; }
.scenario-content :deep(th), .scenario-content :deep(td) { border: 1px solid var(--border-color); padding: 0.5rem 0.75rem; text-align: left; }
.scenario-content :deep(th) { background: var(--bg-tertiary); font-weight: 600; }

.network-info {
  font-size: 0.875rem;
}

.network-info--prominent {
  background: var(--bg-secondary);
  padding: 0.75rem 1rem;
  border-radius: 6px;
  margin-bottom: 0.5rem;
}

.network-label {
  color: var(--text-secondary);
}

.network-value {
  color: var(--success);
  font-family: monospace;
  font-weight: 600;
  font-size: 1rem;
}

.network-hint {
  font-size: 0.8rem;
  color: var(--text-secondary);
  margin: 0;
  font-style: italic;
}

.target-ips {
  margin-top: 0.5rem;
}
.target-ips-heading {
  font-size: 0.8rem;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.08em;
  margin-bottom: 0.375rem;
}
.target-ip-list {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}
.target-ip-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  padding: 0.4rem 0.75rem;
  background: var(--bg-secondary);
  border-radius: 4px;
  font-size: 0.875rem;
}
.target-ip-label {
  color: var(--text-secondary);
  margin-right: 0.75rem;
}
.target-ip-value {
  color: var(--success);
  font-family: monospace;
  font-weight: 600;
}

/* ICS Techniques (ATT&CK for ICS) */
.mitre-list {
  display: flex;
  flex-direction: column;
  gap: 0.6rem;
}

.mitre-item {
  padding: 0.65rem 0.8rem;
  border: 1px solid var(--border-color);
  border-left: 3px solid var(--accent);
  border-radius: 8px;
  background: var(--bg-tertiary, rgba(148, 163, 184, 0.06));
}

.mitre-item__head {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 0.4rem 0.6rem;
}

.mitre-tactic {
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--accent);
}

.mitre-technique {
  font-size: 0.82rem;
  font-weight: 600;
  color: var(--text-primary);
}

.mitre-detection {
  margin: 0.35rem 0 0;
  font-size: 0.78rem;
  line-height: 1.45;
  color: var(--text-secondary);
}

.mitre-detection strong {
  color: var(--text-primary);
}

.ics-tech-list {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}
.ics-tech-chip {
  display: inline-flex;
  flex-direction: column;
  gap: 0.15rem;
  padding: 0.35rem 0.65rem;
  border-radius: 8px;
  font-size: 0.8125rem;
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-left: 3px solid var(--accent);
  cursor: default;
}
.ics-tech-chip__tactic {
  font-size: 0.625rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--text-muted);
}
.ics-tech-chip__label {
  display: inline-flex;
  align-items: baseline;
  gap: 0.35rem;
}
.ics-tech-chip__id {
  font-family: monospace;
  font-weight: 700;
  color: var(--accent);
}
.ics-tech-chip__name {
  color: var(--text-primary);
}
/* Tactic accent colors (left border + tactic label tint) */
.ics-tech-chip--initial-access { border-left-color: #60a5fa; }
.ics-tech-chip--initial-access .ics-tech-chip__tactic { color: var(--accent-text); }
.ics-tech-chip--execution { border-left-color: #a78bfa; }
.ics-tech-chip--execution .ics-tech-chip__tactic { color: var(--purple); }
.ics-tech-chip--persistence { border-left-color: #34d399; }
.ics-tech-chip--persistence .ics-tech-chip__tactic { color: var(--success); }
.ics-tech-chip--privilege-escalation { border-left-color: #fbbf24; }
.ics-tech-chip--privilege-escalation .ics-tech-chip__tactic { color: var(--warning); }
.ics-tech-chip--evasion { border-left-color: #94a3b8; }
.ics-tech-chip--evasion .ics-tech-chip__tactic { color: var(--text-secondary); }
.ics-tech-chip--discovery { border-left-color: #22d3ee; }
.ics-tech-chip--discovery .ics-tech-chip__tactic { color: var(--badge-cyan); }
.ics-tech-chip--lateral-movement { border-left-color: #818cf8; }
.ics-tech-chip--lateral-movement .ics-tech-chip__tactic { color: #818cf8; }
.ics-tech-chip--collection { border-left-color: #2dd4bf; }
.ics-tech-chip--collection .ics-tech-chip__tactic { color: #2dd4bf; }
.ics-tech-chip--command-and-control { border-left-color: #f472b6; }
.ics-tech-chip--command-and-control .ics-tech-chip__tactic { color: var(--badge-pink); }
.ics-tech-chip--inhibit-response-function { border-left-color: var(--warning); }
.ics-tech-chip--inhibit-response-function .ics-tech-chip__tactic { color: var(--warning); }
.ics-tech-chip--impair-process-control { border-left-color: #f87171; }
.ics-tech-chip--impair-process-control .ics-tech-chip__tactic { color: var(--danger); }
.ics-tech-chip--impact { border-left-color: #ef4444; }
.ics-tech-chip--impact .ics-tech-chip__tactic { color: var(--danger); }

.hostname-dns-note {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  font-size: 0.78rem;
  color: var(--success);
  margin: 0.5rem 0 0.75rem;
}

.hostname-dns-note::before {
  content: '';
  width: 0.45rem;
  height: 0.45rem;
  border-radius: 50%;
  background: var(--success);
  box-shadow: 0 0 8px var(--success);
  flex: 0 0 auto;
}

.hosts-file-hint {
  font-size: 0.8rem;
  color: var(--text-secondary);
  margin: 0 0 0.5rem 0;
}

/* Flag Form */
.flag-form {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.flag-panel {
  border-left: 3px solid var(--accent);
}

.flag-panel__head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.flag-panel__head .section-title {
  margin-bottom: 0;
}

.flag-panel__meta {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  color: var(--text-muted);
  font-size: 0.75rem;
}

.flag-panel__meta code {
  padding: 0.05rem 0.3rem;
  border-radius: 3px;
  background: var(--bg-secondary);
  color: var(--text-primary);
  font-family: monospace;
}

.flag-panel__hint-link {
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--accent);
  font: inherit;
  font-weight: 600;
  cursor: pointer;
}

.flag-panel__hint-link:hover {
  text-decoration: underline;
}

.flag-input {
  flex: 1 1 14rem;
  min-width: 0;
  background: var(--bg-secondary);
  border: 2px solid var(--border-color);
  border-radius: 6px;
  padding: 0.75rem 1rem;
  color: var(--text-primary);
  font-family: monospace;
  font-size: 1rem;
}

.flag-paste,
.flag-submit {
  min-width: 5.5rem;
}

.flag-paste-note {
  margin: 0.5rem 0 0;
  color: var(--warning, #b8860b);
  font-size: 0.78rem;
}

.beginner-workbook-callout {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 0.75rem;
  padding: 0.9rem 1rem;
  border: 1px solid var(--border-color);
  border-left: 3px solid var(--accent);
  border-radius: 8px;
  background: var(--bg-secondary);
}

.beginner-workbook-callout strong {
  display: block;
  margin-bottom: 0.2rem;
}

.beginner-workbook-callout p {
  margin: 0;
  color: var(--text-secondary);
  font-size: 0.82rem;
  line-height: 1.45;
}

.beginner-workbook-callout .btn {
  white-space: nowrap;
  flex: 0 0 auto;
}

@media (max-width: 700px) {
  .beginner-workbook-callout {
    flex-direction: column;
    align-items: flex-start;
  }
}


.flag-input:focus {
  border-color: var(--accent);
}

.flag-input--error { border-color: var(--danger); }
.flag-input--success { border-color: var(--success); }

.flag-message {
  margin-top: 0.75rem;
  font-size: 0.875rem;
}

.flag-message--success { color: var(--success); }
.flag-message--error { color: var(--danger); }

.review-request {
  margin-top: 0.85rem;
  padding-top: 0.75rem;
  border-top: 1px solid var(--border-color);
}

.review-request__note {
  margin: 0 0 0.5rem;
  color: var(--text-muted);
  font-size: 0.75rem;
  line-height: 1.45;
}

.review-request__actions {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  flex-wrap: wrap;
}

.review-request__status {
  color: var(--text-secondary);
  font-size: 0.72rem;
  text-transform: capitalize;
}

.review-request__message {
  margin: 0.4rem 0 0;
  color: var(--text-secondary);
  font-size: 0.75rem;
}

/* Hints */
.hint-count {
  font-weight: 400;
  font-size: 0.75rem;
  color: var(--text-muted);
  margin-left: 0.5rem;
}

.hint-box {
  background: var(--bg-secondary);
  border-left: 3px solid var(--warning);
  padding: 1rem;
  margin-bottom: 1rem;
  border-radius: 0 6px 6px 0;
  line-height: 1.6;
  color: var(--text-primary);
}

.hint-number {
  font-weight: 600;
  color: var(--warning);
  margin-bottom: 0.5rem;
  font-size: 0.875rem;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.hint-box p { color: var(--text-primary); margin: 0 0 0.75rem 0; }
.hint-box p:last-child { margin-bottom: 0; }

.hint-box pre {
  background: #1e1e1e;
  padding: 12px;
  border-radius: 4px;
  overflow-x: auto;
  margin: 12px 0;
}

.hint-box code {
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 13px;
  background: #1e1e1e;
  padding: 2px 6px;
  border-radius: 3px;
  color: #d4d4d4;
}

.hint-box pre code { background: transparent; padding: 0; }
.hint-box strong { color: var(--warning); font-weight: 600; }
.hint-box ul, .hint-box ol { margin: 0.75rem 0; padding-left: 1.5rem; }
.hint-box li { margin-bottom: 0.5rem; color: var(--text-primary); }
.hint-box li:last-child { margin-bottom: 0; }

.hint-message {
  background: rgba(245, 158, 11, 0.1);
  border-left: 3px solid var(--warning);
  padding: 0.75rem 1rem;
  margin-bottom: 1rem;
  border-radius: 0 4px 4px 0;
  color: var(--warning);
  font-size: 0.875rem;
}

.no-hints {
  color: var(--text-muted);
  font-style: italic;
  font-size: 0.875rem;
}

/* VM Card — Student Target Machine */
.vm-card {
  padding: 0.875rem 1rem;
  background: var(--bg-secondary);
  border-radius: 8px;
  margin-bottom: 0.5rem;
}
.vm-card:last-child { margin-bottom: 0; }

.vm-card__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 0.25rem;
}

.vm-card__name {
  font-weight: 600;
  font-size: 0.9375rem;
  color: var(--text-primary);
}

.vm-card__status-row {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.vm-card__status {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  font-size: 0.8125rem;
  font-weight: 600;
}

.vm-status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--text-muted);
}

.vm-card__status--ready .vm-status-dot {
  background: var(--success);
  box-shadow: 0 0 6px rgba(34, 197, 94, 0.5);
}
.vm-card__status--ready { color: var(--success); }

.vm-card__status--booting .vm-status-dot {
  background: var(--warning);
  animation: pulse 1.5s infinite;
}
.vm-card__status--booting { color: var(--warning); }

.vm-card__status--stopped .vm-status-dot { background: var(--text-muted); }
.vm-card__status--stopped { color: var(--text-muted); }

.vm-online-badge {
  font-size: 0.7rem;
  padding: 0.15rem 0.5rem;
  border-radius: 999px;
  background: var(--bg-tertiary);
  color: var(--text-secondary);
}

.vm-card__boot-msg {
  margin: 0.375rem 0 0.25rem;
  font-size: 0.8rem;
  color: var(--text-secondary);
  font-style: italic;
}

.vm-card__timer {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-top: 0.375rem;
  font-size: 0.8rem;
  color: var(--text-secondary);
  font-family: monospace;
}
.vm-card__timer--warning { color: var(--warning, #f59e0b); }

.vm-card__actions {
  display: flex;
  gap: 0.5rem;
  margin-top: 0.5rem;
}

/* Legacy (keep for admin view compatibility) */
.vm-users-toggle {
  background: none;
  border: none;
  color: var(--text-secondary);
  font-size: 0.75rem;
  cursor: pointer;
  padding: 0;
  text-decoration: underline;
}

.vm-users-list {
  list-style: none;
  padding: 0;
  margin: 0.25rem 0 0;
  font-size: 0.75rem;
  color: var(--text-secondary);
}

.vm-users-list li {
  padding: 0.15rem 0;
}

.reboot-banner {
  background: var(--bg-tertiary);
  border: 1px solid var(--warning, #f59e0b);
  border-radius: 0.5rem;
  padding: 0.75rem 1rem;
  margin-top: 0.75rem;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.reboot-banner__text {
  font-size: 0.85rem;
  color: var(--text-primary);
}

.reboot-banner__actions {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.reboot-status {
  font-size: 0.8rem;
  color: var(--text-secondary);
}

.btn--xs {
  padding: 0.15rem 0.4rem;
  font-size: 0.7rem;
}

/* Keyboard focus for the clickable rows and chips */
.level-header__main:focus-visible,
.lab-row:focus-visible,
.level-vm-chip--clickable:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: -2px;
}

/* Panel banners: session expiry + errored session recovery */
.panel-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  flex-wrap: wrap;
  padding: 0.75rem 1.5rem;
  border-bottom: 1px solid var(--border-color);
  font-size: 0.875rem;
}

.panel-banner__text {
  color: var(--text-primary);
  line-height: 1.5;
}

.panel-banner__text strong {
  margin-right: 0.35rem;
}

.panel-banner__actions {
  display: flex;
  gap: 0.5rem;
  flex-shrink: 0;
}

.panel-banner--expired,
.panel-banner--preparing {
  background: rgba(245, 158, 11, 0.1);
  border-left: 4px solid var(--warning, #f59e0b);
}

.panel-banner--expired strong,
.panel-banner--preparing strong {
  color: var(--warning, #f59e0b);
}

.panel-banner--info {
  background: rgba(59, 130, 246, 0.1);
  border-left: 4px solid var(--accent, #3b82f6);
}

.panel-banner--error {
  background: rgba(239, 68, 68, 0.1);
  border-left: 4px solid var(--danger, #ef4444);
}

.panel-banner--error strong {
  color: var(--danger, #ef4444);
}

/* Flag guidance + auto-stop warning */
.flag-guidance {
  margin-top: 0.75rem;
  font-size: 0.8125rem;
  color: var(--text-secondary);
}

.flag-guidance code {
  font-family: monospace;
  background: var(--bg-secondary);
  padding: 0.1rem 0.35rem;
  border-radius: 4px;
  color: var(--text-primary);
}

.flag-autostop-warning {
  margin-top: 0.5rem;
  padding: 0.6rem 0.85rem;
  font-size: 0.8125rem;
  color: var(--warning, #f59e0b);
  background: rgba(245, 158, 11, 0.08);
  border-left: 3px solid var(--warning, #f59e0b);
  border-radius: 0 4px 4px 0;
}

/* Loading */
.loading-overlay {
  position: fixed;
  inset: 0;
  background: rgba(3, 7, 18, 0.82);
  -webkit-backdrop-filter: blur(3px);
  backdrop-filter: blur(3px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 200;
}

/* Solid card so the page text underneath can never bleed through and overlap the
   status text -- the box was fully transparent, which made this unreadable. */
.loading-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.75rem;
  max-width: 360px;
  padding: 1.75rem 2rem;
  text-align: center;
  background: var(--bg-secondary, #111827);
  border: 1px solid var(--border-color, rgba(255, 255, 255, 0.12));
  border-radius: 14px;
  box-shadow: 0 24px 60px -20px rgba(0, 0, 0, 0.7);
}

.loading-box__status {
  margin: 0;
  font-size: 0.9375rem;
  font-weight: 600;
  font-family: monospace;
  color: #ffffff;
}

.loading-box__note {
  margin: 0;
  font-size: 0.8125rem;
  line-height: 1.5;
  color: rgba(255, 255, 255, 0.75);
}

.spinner {
  width: 40px;
  height: 40px;
  border: 3px solid var(--bg-tertiary);
  border-top-color: var(--accent);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Transitions */
.slide-enter-active,
.slide-leave-active {
  transition: all 0.3s ease;
}

.slide-enter-from,
.slide-leave-to {
  opacity: 0;
  max-height: 0;
}

.slide-up-enter-active,
.slide-up-leave-active {
  transition: all 0.3s ease;
}

.slide-up-enter-from,
.slide-up-leave-to {
  transform: translateY(100%);
}

/* Responsive */
@media (max-width: 768px) {
  .track-page {
    padding: 1rem;
  }

  .track-header {
    flex-direction: column;
    text-align: center;
    padding: 1.25rem 1rem;
  }

  .track-header__left {
    flex-direction: column;
    align-items: center;
  }

  .track-header__stats {
    justify-content: center;
    gap: 1.25rem;
    width: 100%;
  }

  .level-header {
    align-items: flex-start;
    flex-wrap: wrap;
    padding: 0.9rem 1rem;
  }

  .level-header__left {
    flex: 1 1 100%;
  }

  .level-header__right {
    width: 100%;
    justify-content: flex-start;
    flex-wrap: wrap;
    gap: 0.6rem;
  }

  .level-progress {
    margin-left: auto;
  }

  .active-lab-panel {
    left: 0;
    max-height: 78vh;
  }

  .active-lab-panel__header {
    display: grid;
    grid-template-columns: minmax(0, 1fr) auto;
    gap: 0.65rem 0.75rem;
    padding: 0.9rem 1rem;
  }

  .active-lab-panel__title-group {
    grid-column: 1 / -1;
    flex-wrap: wrap;
    gap: 0.5rem;
  }

  .active-lab-panel__title-group h2 {
    flex: 1 1 100%;
    font-size: 1.1rem;
  }

  .active-lab-panel__timer-section {
    grid-column: 1;
    flex-wrap: wrap;
    gap: 0.5rem;
  }

  .active-lab-panel__timer {
    font-size: 1.05rem;
  }

  .close-btn {
    grid-column: 2;
    grid-row: 2;
    align-self: start;
    min-width: 44px;
    min-height: 44px;
  }

  .active-lab-panel__body {
    padding: 1rem 1rem 60vh;
  }

  .active-lab-grid {
    grid-template-columns: 1fr;
    gap: 1rem;
  }

  .lab-row {
    flex-wrap: wrap;
    padding: 0.9rem 1rem;
  }

  .lab-row__actions {
    display: flex;
    flex-wrap: wrap;
    gap: 0.6rem;
    width: 100%;
    margin-top: 0.5rem;
  }

  .lab-row__actions .btn {
    flex: 1 1 8rem;
  }

  .lab-row__actions .locked-text {
    flex: 1 1 100%;
  }
}

@media (max-width: 420px) {
  .track-header__stats {
    gap: 0.75rem;
  }

  .stat-value {
    font-size: 1.25rem;
  }

  .level-header__right {
    gap: 0.5rem;
  }

  .level-certificate-btn {
    padding: 0.4rem 0.6rem;
  }

  .lab-row__actions .btn {
    flex: 1 1 100%;
  }
}

@media (prefers-reduced-motion: reduce) {
  .timer--warning,
  .level-chevron,
  .lab-row,
  .breadcrumb-link,
  .exercise-reaction__btn {
    animation: none !important;
    transition: none !important;
  }
}

/* Launch buttons row in header */
.launch-buttons {
  display: flex;
  gap: 0.5rem;
  align-items: center;
}

.launch-choice {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-top: 0.6rem;
}

.launch-help {
  margin-top: 0.7rem;
  padding: 0.55rem 0.7rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-secondary);
  color: var(--text-secondary);
  font-size: 0.86rem;
}

.launch-help summary {
  cursor: pointer;
  font-weight: 600;
  color: var(--text-primary);
}

.launch-help ul {
  margin: 0.45rem 0 0;
  padding-left: 1.1rem;
  display: grid;
  gap: 0.25rem;
}

/* RangeBox launch bar (moved to VPN connection page) */
.rangebox-launch-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.65rem 1rem;
  background: rgba(92, 184, 92, 0.08);
  border: 1px solid rgba(92, 184, 92, 0.25);
  border-radius: 8px;
  margin-bottom: 1rem;
}

.rangebox-launch-bar__label {
  font-size: 0.85rem;
  color: var(--success);
  font-weight: 500;
}
/* Level quiz modal */
.quiz-modal-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10000;
  padding: 1rem;
}
.quiz-modal {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 12px;
  max-width: 720px;
  width: 100%;
  max-height: 85vh;
  overflow: auto;
  padding: 1.5rem;
}
.quiz-modal__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}
.quiz-modal__meta {
  font-size: 0.8rem;
  color: var(--text-muted);
  margin-bottom: 1rem;
}
.quiz-modal__loading {
  padding: 2rem 1rem;
  color: var(--text-secondary);
  text-align: center;
}
.quiz-question {
  margin: 0 0 0.75rem;
  padding: 0.85rem;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  background: var(--bg-primary);
}
.quiz-question__text {
  padding: 0 0.25rem;
  font-weight: 600;
  color: var(--text-primary);
  font-size: 0.9rem;
  line-height: 1.45;
}
.quiz-question__number {
  display: block;
  margin-bottom: 0.15rem;
  color: var(--accent-text);
  font-size: 0.64rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
}
.quiz-option {
  display: flex;
  align-items: flex-start;
  gap: 0.55rem;
  margin-top: 0.4rem;
  padding: 0.55rem 0.65rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  cursor: pointer;
  color: var(--text-secondary);
  font-size: 0.84rem;
}
.quiz-option:hover {
  border-color: var(--accent);
}
.quiz-option--selected {
  border-color: var(--accent);
  background: var(--accent-bg);
  color: var(--text-primary);
}
.quiz-option input {
  margin-top: 0.15rem;
  accent-color: var(--accent);
}
.quiz-last-hint {
  margin: 0.65rem 0 0;
  padding: 0.55rem 0.75rem;
  border-left: 3px solid var(--accent);
  border-radius: 0 6px 6px 0;
  background: var(--accent-bg);
  color: var(--text-secondary);
  font-size: 0.84rem;
}
.quiz-result {
  padding: 1rem;
  border-radius: 8px;
  margin-bottom: 1rem;
  font-weight: 600;
}
.quiz-result--pass {
  background: rgba(34, 197, 94, 0.16);
  color: var(--success);
}
.quiz-result--fail {
  background: rgba(239, 68, 68, 0.16);
  color: var(--danger);
}
.quiz-result__note {
  font-weight: 400;
  font-size: 0.8rem;
  margin-top: 0.35rem;
}
.quiz-modal__footer {
  display: flex;
  gap: 0.5rem;
  margin-top: 1rem;
  justify-content: flex-end;
}

</style>
