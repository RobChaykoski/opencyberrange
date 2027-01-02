<template>
  <div
    ref="rangeboxRoot"
    class="rangebox"
    :class="{ 'rangebox--fullscreen': isFullscreen, 'rangebox--collapsed': isCollapsed }"
    @dragover.prevent
    @drop.prevent="rejectFileDrop"
    @dragstart.prevent
  >
    <p class="sr-only" role="status" aria-live="polite">{{ liveMessage }}</p>
    <!-- Toolbar -->
    <div class="rangebox__toolbar">
      <div class="rangebox__toolbar-left">
        <div class="rangebox__status" :class="`rangebox__status--${connectionState}`">
          <span class="rangebox__status-dot"></span>
          {{ statusLabel }}
        </div>
        <span v-if="fullscreenMessage" class="rangebox__fullscreen-note" role="status">
          {{ fullscreenMessage }}
        </span>
        <span class="rangebox__label">{{ toolbarLabel }}</span>
        <span v-if="impersonation" class="rangebox__impersonate-badge">
          IMPERSONATING {{ impersonation.username }}
        </span>
        <span v-if="showTimer && timeRemaining !== null" class="rangebox__timer" :class="{ 'rangebox__timer--warning': timeRemaining < 300 }">
          {{ formattedTime }}
        </span>
      </div>
      <div class="rangebox__toolbar-right">
        <select
          v-if="transport !== 'kasm'"
          v-model="qualityPreset"
          class="rangebox__select"
          title="Stream quality"
          aria-label="Stream quality"
        >
          <option v-for="(preset, key) in QUALITY_PRESETS" :key="key" :value="key">
            {{ preset.label }}
          </option>
        </select>
        <button
          v-if="transport === 'kasm'"
          @click="connect"
          class="rangebox__btn"
          title="Reload the KasmVNC desktop"
        >
          Reload desktop
        </button>
        <button
          v-if="transport !== 'kasm' && connectionState === 'connected'"
          @click="sendCtrlAltDel"
          class="rangebox__btn"
          title="Send Ctrl+Alt+Del to the desktop"
        >
          Ctrl+Alt+Del
        </button>
        <button
          v-if="connectionState === 'disconnected'"
          @click="connect"
          class="rangebox__btn"
          title="Reconnect"
        >
          Reconnect
        </button>
        <button
          @click="toggleClipboard"
          class="rangebox__btn"
          :class="{ 'rangebox__btn--active': showClipboard }"
          title="Clipboard"
          aria-controls="rangebox-clipboard"
          :aria-expanded="showClipboard"
        >
          Clipboard
        </button>
        <button @click="toggleCollapse" class="rangebox__btn" :title="isCollapsed ? 'Expand' : 'Minimize'">
          {{ isCollapsed ? 'Expand' : 'Minimize' }}
        </button>
        <button @click="toggleFullscreen" class="rangebox__btn" :title="isFullscreen ? 'Exit Fullscreen' : 'Fullscreen'">
          {{ isFullscreen ? 'Exit fullscreen' : 'Fullscreen' }}
        </button>
        <button
          v-if="showClose"
          @click="closeViewer"
          class="rangebox__btn rangebox__btn--close"
          title="Close RangeBox"
          aria-label="Close RangeBox"
        >
          Close
        </button>
      </div>
    </div>

    <!-- Clipboard panel (noVNC injects keystrokes; KasmVNC uses postMessage) -->
    <div v-if="showClipboard && !isCollapsed" id="rangebox-clipboard" class="rangebox__clipboard">
      <textarea
        v-model="clipboardText"
        placeholder="Type or paste text here, then send it to the desktop..."
        rows="3"
        @paste="onClipboardPanelPaste"
        @drop.prevent="rejectFileDrop"
      ></textarea>
      <p class="rangebox__clipboard-note">
        Text only. Send moves this text to the RangeBox; Copy from desktop
        brings the desktop clipboard back here. Files cannot leave or enter the
        RangeBox.
      </p>
      <p v-if="clipboardNotice" class="rangebox__clipboard-warning">{{ clipboardNotice }}</p>
      <div class="rangebox__clipboard-actions">
        <div class="rangebox__clipboard-group" role="group" aria-label="Send to the desktop">
          <button @click="sendClipboard" class="rangebox__btn rangebox__btn--primary" :disabled="!clipboardText">
            Send to desktop
          </button>
          <button @click="readClipboardIntoPanel" class="rangebox__btn" title="Read text from your browser clipboard">
            Fill from browser
          </button>
        </div>
        <div class="rangebox__clipboard-group" role="group" aria-label="Bring back from the desktop">
          <button @click="receiveClipboard" class="rangebox__btn" title="Copy the desktop clipboard into this panel">
            Copy from desktop
          </button>
          <button
            v-if="labContext"
            @click="useClipboardAsFlag"
            class="rangebox__btn"
            :disabled="!clipboardText"
            title="Copy the clipboard text into the flag field"
          >
            Use as flag
          </button>
        </div>
      </div>
    </div>

    <!-- VNC viewport -->
    <div v-show="!isCollapsed" ref="vncContainer" class="rangebox__viewport">
      <iframe
        v-if="transport === 'kasm' && kasmUrl"
        ref="kasmFrame"
        :src="kasmUrl"
        class="rangebox__kasm"
        title="RangeBox desktop"
        allow="clipboard-read; clipboard-write; fullscreen"
        allowfullscreen
        referrerpolicy="no-referrer"
        @load="onKasmLoad"
      ></iframe>
      <div v-if="connectionState === 'connecting'" class="rangebox__connecting">
        <div class="rangebox__spinner" aria-hidden="true"></div>
        <p>Connecting to RangeBox...</p>
        <p class="rangebox__connecting-hint">Starting {{ imageDisplayName || 'RangeBox' }} desktop environment</p>
      </div>
      <div v-if="connectionState === 'disconnected'" class="rangebox__disconnected">
        <p>Connection lost</p>
        <p v-if="connectionMessage" class="rangebox__disconnected-hint">{{ connectionMessage }}</p>
        <div class="rangebox__disconnected-actions">
          <button @click="connect" class="rangebox__btn rangebox__btn--primary">Reconnect</button>
          <button type="button" @click="reloadPage" class="rangebox__btn">Reload page</button>
        </div>
      </div>
      <div v-if="connectionState === 'expired'" class="rangebox__disconnected">
        <p>Session ended</p>
        <p class="rangebox__disconnected-hint">
          Your lab time ran out. Work you completed before the timer ended is saved.
        </p>
        <button
          v-if="!standalone"
          type="button"
          class="rangebox__btn rangebox__btn--primary"
          :disabled="extending"
          @click="extendSession"
        >
          {{ extending ? 'Extending...' : 'Extend session' }}
        </button>
        <p v-else class="rangebox__disconnected-hint">
          Start a new desktop from the RangeBox page when you are ready.
        </p>
        <p v-if="connectionMessage" class="rangebox__disconnected-hint">{{ connectionMessage }}</p>
      </div>
    </div>

    <!-- Lab dock: target addresses and flag entry without leaving the desktop -->
    <div v-if="labContext && !isCollapsed && !isAdminViewer" class="rangebox__lab-dock">
      <div class="rangebox__lab-meta">
        <strong class="rangebox__lab-name">{{ labContext.lab_name }}</strong>
        <span v-if="labContext.network_subnet" class="rangebox__lab-network">
          Network <code>{{ labContext.network_subnet }}</code>
        </span>
        <span v-if="labContext.target_ips?.length" class="rangebox__lab-target">
          Target <code>{{ labContext.target_ips[0].ip }}</code>
        </span>
        <span v-if="labContext.target_ips?.length" class="rangebox__lab-hint">
          This desktop is your workstation and is already on the lab network. The targets are separate.
        </span>
        <button
          v-for="target in labContext.target_ips"
          :key="target.id || target.ip"
          type="button"
          class="rangebox__ip-chip"
          :title="`Copy ${target.ip} to the clipboard`"
          @click="copyTarget(target)"
        >
          {{ target.label }} <code>{{ target.ip }}</code>
          <span
            v-if="copiedTargetId === (target.id || target.ip)"
            class="rangebox__ip-copied"
          >Copied</span>
        </button>
        <span v-if="labCompleted" class="rangebox__flag-accepted">Flag accepted</span>
      </div>

      <form v-if="!labCompleted" class="rangebox__flag-form" @submit.prevent="submitFlag">
        <label for="rangebox-flag" class="rangebox__flag-label">Flag</label>
        <input
          id="rangebox-flag"
          ref="flagInput"
          v-model="flagValue"
          type="text"
          class="rangebox__flag-input"
          placeholder="OCR{your_flag_here}"
          autocomplete="off"
          autocapitalize="off"
          autocorrect="off"
          spellcheck="false"
          enterkeyhint="go"
          :disabled="flagSubmitting || connectionState !== 'connected'"
          @paste="onFlagPaste"
        />
        <button
          type="button"
          class="rangebox__btn"
          :disabled="flagSubmitting || connectionState !== 'connected'"
          title="Paste and clean the flag from your clipboard"
          @click="pasteFlagFromClipboard"
        >
          Paste
        </button>
        <button type="submit" class="rangebox__btn rangebox__btn--primary" :disabled="flagSubmitting || connectionState !== 'connected' || !flagValue.trim()">
          {{ flagSubmitting ? 'Checking...' : 'Submit flag' }}
        </button>
        <router-link
          v-if="labContext.lab_id"
          :to="`/labs/${labContext.lab_id}/submission`"
          class="rangebox__icon-btn"
          title="Open the evidence notebook for this exercise"
          aria-label="Open the evidence notebook for this exercise"
        >
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M4 4a2 2 0 0 1 2-2h11a1 1 0 0 1 1 1v18a1 1 0 0 1-1 1H6a2 2 0 0 1-2-2Z"/>
            <path d="M8 7h7"/>
            <path d="M8 11h7"/>
            <path d="M8 15h4"/>
          </svg>
        </router-link>
        <span
          v-if="flagMessage"
          class="rangebox__flag-message"
          :class="{ 'rangebox__flag-message--error': flagError }"
          :role="flagError ? 'alert' : 'status'"
          :aria-live="flagError ? 'assertive' : 'polite'"
        >
          {{ flagMessage }}
        </span>
      </form>
      <p v-if="!labCompleted" class="rangebox__flag-hint">
        <template v-if="transport === 'kasm'">
          Copy the flag inside the desktop, then click Paste (or press Ctrl+V) and submit.
        </template>
        <template v-else>
          Copy the flag inside the desktop; it fills here automatically. Or paste with Ctrl+V.
        </template>
      </p>
      <p v-else class="rangebox__flag-done">You can close this window or return to the exercise.</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import axios from '../api/axios'
import { isAdmin } from '../utils/roles'
import { usePoll } from '../composables/usePoll'
import { useKasmClipboard } from '../composables/useKasmClipboard'

const props = defineProps({
  sessionId: { type: Number, default: null },
  standalone: { type: Boolean, default: false },
  imageName: { type: String, default: '' },
  adminTargetUserId: { type: Number, default: null },
  statusData: { type: Object, default: null },
  // Lab metadata for the in-window flag/IP dock (exercise RangeBox only).
  labContext: { type: Object, default: null },
  showClose: { type: Boolean, default: false },
  showTimer: { type: Boolean, default: true },
  // Parent already confirmed the desktop is running and accepting connections.
  ready: { type: Boolean, default: false },
})

const router = useRouter()

const QUALITY_PRESETS = {
  high: { label: 'High quality', quality: 9, compression: 0 },
  balanced: { label: 'Balanced', quality: 6, compression: 2 },
  low: { label: 'Low bandwidth', quality: 3, compression: 6 },
}

// State
const rangeboxRoot = ref(null)
const vncContainer = ref(null)
const kasmFrame = ref(null)
const connectionState = ref('connecting') // connecting | connected | disconnected | expired
const connectionMessage = ref('')
const liveMessage = ref('')
const extending = ref(false)
const announcedThresholds = new Set()
const isFullscreen = ref(false)
const fullscreenMessage = ref('')
const isCollapsed = ref(false)
const showClipboard = ref(false)
const clipboardText = ref('')
const clipboardNotice = ref('')
const copiedTargetId = ref(null)
let copiedTargetTimer = null
const qualityPreset = ref(localStorage.getItem('ocr.rangebox.quality') || 'balanced')
// noVNC is the fallback; the backend probes the running image and reports
// "kasm" when the container serves KasmVNC's own browser client.
const transport = ref('novnc')
const kasmUrl = ref('')

const kasmClipboard = useKasmClipboard({
  clipboardText,
  clipboardNotice,
})

function onWindowMessage(event) {
  kasmClipboard.handleMessage(event, kasmFrame.value?.contentWindow)
}

const FILE_TRANSFER_NOTICE = 'Files cannot leave or enter the RangeBox. Copy text only.'

function rejectFileDrop(event) {
  const files = event.dataTransfer?.files
  if (files?.length) {
    clipboardNotice.value = FILE_TRANSFER_NOTICE
  }
  // Always stop the browser from opening, uploading, or downloading the file.
  event.preventDefault()
  event.stopPropagation()
  if (event.dataTransfer) event.dataTransfer.dropEffect = 'none'
}

function onClipboardPanelPaste(event) {
  const items = Array.from(event.clipboardData?.items || [])
  if (items.some((item) => item.kind === 'file')) {
    event.preventDefault()
    clipboardNotice.value = FILE_TRANSFER_NOTICE
    return
  }
  clipboardNotice.value = ''
}

// In-window flag submission (exercise RangeBox only).
const flagValue = ref('')
const flagMessage = ref('')
const flagError = ref(false)
const flagSubmitting = ref(false)
const flagAccepted = ref(false)
const flagInput = ref(null)

const FLAG_PATTERN = /OCR\{[^}]*\}/i

// Paste and clipboard text can carry newlines, zero-width characters, shell
// prompts, or a whole log line. Keep only the flag when one is present so a
// correct flag is not rejected for the wrapper around it.
function extractFlag(text) {
  if (!text) return ''
  const cleaned = String(text)
    .replace(/[\u200B-\u200D\uFEFF]/g, '')
    .trim()
  const match = cleaned.match(FLAG_PATTERN)
  return match ? match[0] : cleaned
}

function setFlagCandidate(text, message = '') {
  const candidate = extractFlag(text)
  if (!candidate) return
  flagValue.value = candidate
  flagMessage.value = message
  flagError.value = false
  nextTick(() => flagInput.value?.focus())
}

function onFlagPaste(event) {
  const items = Array.from(event.clipboardData?.items || [])
  if (items.some((item) => item.kind === 'file')) {
    event.preventDefault()
    flagMessage.value = FILE_TRANSFER_NOTICE
    flagError.value = true
    return
  }
  const text = event.clipboardData?.getData('text') || ''
  if (!text) return
  event.preventDefault()
  setFlagCandidate(text)
}

async function pasteFlagFromClipboard() {
  try {
    const text = await navigator.clipboard.readText()
    if (!text) {
      flagMessage.value = 'Your clipboard is empty. Copy the flag, then try again.'
      flagError.value = true
      return
    }
    setFlagCandidate(text)
  } catch {
    flagMessage.value = 'Clipboard access is blocked. Click the field and press Ctrl+V.'
    flagError.value = true
    nextTick(() => flagInput.value?.focus())
  }
}

function useClipboardAsFlag() {
  if (!clipboardText.value) return
  setFlagCandidate(clipboardText.value, 'Flag copied from the RangeBox clipboard. Check it and submit.')
}

const timeRemaining = ref(null)
const impersonation = ref(null)

let rfb = null
let reconnectTimer = null
let initialConnectTimer = null
let scaleTimer = null
let resizeTimer = null
let reconnectAttempts = 0
let resizeObserver = null
let timerInterval = null
let unmounted = false
const MAX_RECONNECT_ATTEMPTS = 5

const STATUS_LABELS = {
  connecting: 'Connecting...',
  connected: 'Connected',
  disconnected: 'Disconnected',
  expired: 'Session ended',
}
const statusLabel = computed(() => STATUS_LABELS[connectionState.value] || connectionState.value)

const imageDisplayName = computed(() => {
  if (!props.imageName) return ''
  const names = { kali: 'Kali', ubuntu: 'Ubuntu', remnux: 'REMnux' }
  return names[props.imageName.toLowerCase()] || props.imageName
})

const isAdminViewer = computed(() => !!props.adminTargetUserId)
const labCompleted = computed(() => flagAccepted.value || !!props.labContext?.completed)

const toolbarLabel = computed(() => {
  if (isAdminViewer.value) return `Admin View — Student ${props.adminTargetUserId}`
  return imageDisplayName.value ? `RangeBox - ${imageDisplayName.value}` : 'RangeBox'
})

const formattedTime = computed(() => {
  if (timeRemaining.value === null) return ''
  const t = Math.max(0, timeRemaining.value)
  const h = Math.floor(t / 3600)
  const m = Math.floor((t % 3600) / 60)
  const s = t % 60
  if (h > 0) return `${h}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
  return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
})

const fetchTimeRemaining = async () => {
  if (!props.showTimer) return
  if (isAdminViewer.value) return  // No per-session timer for an admin watching a student
  if (props.standalone && props.statusData) {
    // Parent already fetched /rangebox/standalone/status; reuse it.
    const t = props.statusData.time_remaining
    if (t !== undefined && t !== null) {
      timeRemaining.value = t
    }
    return
  }
  try {
    const endpoint = props.standalone
      ? '/rangebox/standalone/status'
      : `/rangebox/${props.sessionId}/status`
    const { data } = await axios.get(endpoint)
    if (data.time_remaining !== undefined && data.time_remaining !== null) {
      timeRemaining.value = data.time_remaining
    }
    const state = String(data.status || '').toLowerCase()
    if (['stopped', 'exited', 'dead', 'not_found'].includes(state)) {
      connectionState.value = 'disconnected'
      connectionMessage.value = state === 'not_found'
        ? 'This desktop is no longer running.'
        : 'This desktop has been stopped.'
      kasmUrl.value = ''
      stopTimer()
      sessionStatePoll.stop()
    }
  } catch {
    // Silently ignore — timer is a nice-to-have
  }
}

const expireSession = () => {
  connectionState.value = 'expired'
  connectionMessage.value = ''
  kasmUrl.value = ''
  if (rfb) {
    try { rfb.disconnect() } catch {}
    rfb = null
  }
  stopTimer()
  sessionStatePoll.stop()
  liveMessage.value = 'Your lab session ended. Work you completed before the timer ran out is saved.'
}

const startTimer = () => {
  stopTimer()
  timerInterval = setInterval(() => {
    if (timeRemaining.value !== null) {
      timeRemaining.value = Math.max(0, timeRemaining.value - 1)
      if (timeRemaining.value <= 0) {
        expireSession()
        return
      }
      for (const threshold of [600, 300, 60]) {
        if (timeRemaining.value === threshold && !announcedThresholds.has(threshold)) {
          announcedThresholds.add(threshold)
          const minutes = threshold / 60
          liveMessage.value = `${minutes} minute${minutes === 1 ? '' : 's'} left in your lab session.`
        }
      }
    }
  }, 1000)
}

const stopTimer = () => {
  if (timerInterval) {
    clearInterval(timerInterval)
    timerInterval = null
  }
}

const fetchImpersonationStatus = async () => {
  if (!props.standalone) return
  try {
    const { data } = await axios.get('/admin/impersonate/status')
    impersonation.value = data.active ? data : null
  } catch {
    // Keep badge visible on errors (auth hiccups, network blips)
  }
}

// Started from onMounted only for admin standalone sessions; pauses while the
// tab is hidden and fires an immediate refresh on return.
const impersonationPoll = usePoll(fetchImpersonationStatus, 10000, { auto: false, immediate: true })

// RFB is imported lazily inside connect() so noVNC stays out of the shared
// bundle and only loads when a VNC connection is actually opened.

const rangeboxProxyPath = () => {
  if (isAdminViewer.value) {
    // Admin viewing a student's RangeBox
    return `admin/${props.adminTargetUserId}/${props.sessionId}/vnc`
  }
  if (props.standalone) return 'standalone/vnc'
  return `${props.sessionId}/vnc`
}

const transportQuery = () => {
  if (isAdminViewer.value) {
    return {
      admin_target_user_id: props.adminTargetUserId,
      session_id: props.sessionId,
    }
  }
  if (props.standalone) return { standalone: true }
  return { session_id: props.sessionId }
}

const getWsTicket = async () => {
  // Exchange JWT for a short-lived, single-use ticket to avoid leaking
  // the long-lived JWT into WebSocket URLs, logs, and browser history.
  try {
    const { data } = await axios.post('/rangebox/ws-ticket')
    return data.ticket
  } catch {
    // Do NOT fall back to raw JWT — it would leak into URLs, logs, and browser history.
    // Force the user to retry instead.
    console.warn('Failed to obtain WebSocket ticket — connection will not be established.')
    return null
  }
}

const getWsUrl = async () => {
  const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  const credential = await getWsTicket()
  if (!credential) return null
  return `${proto}//${window.location.host}/api/rangebox/${rangeboxProxyPath()}?token=${encodeURIComponent(credential)}`
}

const startSessionCountdown = () => {
  if (!props.showTimer) return
  fetchTimeRemaining().then(() => {
    if (timeRemaining.value !== null) startTimer()
  })
}

const sessionStatePoll = usePoll(fetchTimeRemaining, 30000, { auto: false })

const onKasmLoad = () => {
  if (unmounted) return
  connectionState.value = 'connected'
  connectionMessage.value = ''
  reconnectAttempts = 0
  liveMessage.value = 'Desktop connected.'
  startSessionCountdown()
  if (props.showTimer) sessionStatePoll.start()
}

const connectKasm = async () => {
  const ticket = await getWsTicket()
  if (!ticket) {
    connectionState.value = 'disconnected'
    return
  }
  // KasmVNC's own client speaks its server's protocol; the bundled noVNC
  // client can render the framebuffer but cannot send input or resize.
  const wsPath = `api/rangebox/${rangeboxProxyPath()}?token=${encodeURIComponent(ticket)}`
  const params = new URLSearchParams({
    autoconnect: '1',
    show_control_bar: '1',
    resize: 'remote',
    reconnect: '0',
    path: wsPath,
  })
  if (isAdminViewer.value) params.set('view_only', '1')
  kasmUrl.value = `/kasm/vnc.html?${params.toString()}`
}

const connect = async () => {
  if (rfb) {
    try { rfb.disconnect() } catch {}
    rfb = null
  }
  kasmUrl.value = ''

  connectionState.value = 'connecting'
  connectionMessage.value = ''

  await nextTick()

  // Older images use noVNC; KasmVNC images need KasmVNC's own client.
  let detected
  try {
    const { data } = await axios.get('/rangebox/transport', {
      params: transportQuery(),
    })
    detected = data.transport
  } catch {
    detected = null
  }  if (detected !== 'kasm' && detected !== 'novnc') {
    // The container exists but its web server is not ready yet. Do not guess
    // noVNC against a KasmVNC image: it renders but cannot send input.
    connectionState.value = 'connecting'
    connectionMessage.value = 'Waiting for the desktop to start...'
    if (!unmounted && reconnectAttempts < MAX_RECONNECT_ATTEMPTS) {
      reconnectAttempts++
      const delay = Math.min(2000 * reconnectAttempts, 10000)
      reconnectTimer = setTimeout(connect, delay)
    } else {
      connectionState.value = 'disconnected'
      connectionMessage.value = 'The desktop did not start after 5 attempts. Try reloading the page.'
    }
    return
  }
  transport.value = detected
  if (transport.value === 'kasm') {
    await connectKasm()
    return
  }

  const target = vncContainer.value
  if (!target) return

  // Clear previous canvas
  while (target.firstChild) {
    if (!target.firstChild.classList?.contains('rangebox__connecting') &&
        !target.firstChild.classList?.contains('rangebox__disconnected')) {
      target.removeChild(target.firstChild)
    } else {
      break
    }
  }

  try {
    const { default: RFB } = await import('@novnc/novnc')
    const url = await getWsUrl()
    if (!url) {
      connectionState.value = 'disconnected'
      return
    }
    rfb = new RFB(target, url, {
      wsProtocols: ['binary'],
    })

    rfb.viewOnly = false
    rfb.scaleViewport = true
    rfb.resizeSession = true
    rfb.clipViewport = false
    rfb.showDotCursor = true
    applyQuality()

    rfb.addEventListener('connect', () => {
      connectionState.value = 'connected'
      connectionMessage.value = ''
      reconnectAttempts = 0
      try { rfb.focus() } catch {}
      // Force noVNC to recalculate scale after layout settles
      scaleTimer = setTimeout(() => {
        if (rfb && !unmounted) {
          rfb.scaleViewport = false
          rfb.scaleViewport = true
        }
      }, 200)
      // Fetch session time remaining and start countdown
      startSessionCountdown()
    })

    rfb.addEventListener('securityfailure', (e) => {
      connectionMessage.value =
        e.detail?.reason || 'The desktop rejected the connection. Try reconnecting.'
    })

    rfb.addEventListener('credentialsrequired', () => {
      connectionMessage.value =
        'The desktop asked for credentials this viewer does not hold. Reconnect the session.'
    })

    rfb.addEventListener('disconnect', (e) => {
      connectionState.value = 'disconnected'
      liveMessage.value = 'Connection lost. Reconnecting.'
      rfb = null

      // Auto-reconnect on unexpected disconnect
      if (!e.detail.clean && reconnectAttempts < MAX_RECONNECT_ATTEMPTS) {
        reconnectAttempts++
        const delay = Math.min(2000 * reconnectAttempts, 10000)
        console.log(`RangeBox reconnecting in ${delay}ms (attempt ${reconnectAttempts})`)
        reconnectTimer = setTimeout(connect, delay)
      }
    })

    rfb.addEventListener('clipboard', (e) => {
      if (e.detail.text) {
        clipboardText.value = e.detail.text
        // Copying a flag inside the guest should land it in the flag field,
        // so the learner can submit without a second copy/paste round trip.
        if (props.labContext && !labCompleted.value && FLAG_PATTERN.test(e.detail.text)) {
          flagValue.value = extractFlag(e.detail.text)
          flagMessage.value = 'Flag captured from the desktop clipboard. Check it and submit.'
          flagError.value = false
        }
      }
    })

  } catch (e) {
    console.error('RangeBox connection failed:', e)
    connectionState.value = 'disconnected'
    // The container can be "running" before websockify accepts connections.
    // Retry a few times rather than leaving the user on a dead desktop.
    if (!unmounted && reconnectAttempts < MAX_RECONNECT_ATTEMPTS) {
      reconnectAttempts++
      const delay = Math.min(2000 * reconnectAttempts, 10000)
      reconnectTimer = setTimeout(connect, delay)
    }
  }
}

const applyQuality = () => {
  const preset = QUALITY_PRESETS[qualityPreset.value] || QUALITY_PRESETS.balanced
  if (rfb) {
    rfb.qualityLevel = preset.quality
    rfb.compressionLevel = preset.compression
  }
}

watch(qualityPreset, (value) => {
  localStorage.setItem('ocr.rangebox.quality', value)
  applyQuality()
})

const focusRfb = () => {
  try { rfb?.focus() } catch {}
}

const sendCtrlAltDel = () => {
  try { rfb?.sendCtrlAltDel() } catch {}
  focusRfb()
}

async function copyTarget(target) {  const text = String(target?.ip || '')
  if (!text) return
  let copied
  try {
    await navigator.clipboard.writeText(text)
    copied = true
  } catch {
    const area = document.createElement('textarea')
    area.value = text
    area.style.position = 'fixed'
    area.style.opacity = '0'
    document.body.appendChild(area)
    area.select()
    try {
      copied = document.execCommand('copy')
    } catch {
      copied = false
    } finally {
      area.remove()
    }
  }
  if (!copied) return
  copiedTargetId.value = target.id || target.ip
  liveMessage.value = `Copied ${text} to the clipboard.`
  if (copiedTargetTimer) clearTimeout(copiedTargetTimer)
  copiedTargetTimer = setTimeout(() => {
    copiedTargetId.value = null
    copiedTargetTimer = null
  }, 1600)
}

async function readClipboardIntoPanel() {
  try {
    clipboardText.value = await navigator.clipboard.readText()
  } catch {
    // Clipboard permission is commonly blocked on http:// or by the browser.
    // Leave the textarea focused so Ctrl+V still works.
    showClipboard.value = true
  }
}

const handleFullscreenChange = () => {
  const active = document.fullscreenElement === rangeboxRoot.value
  if (active) {
    isFullscreen.value = true
    fullscreenMessage.value = ''
    return
  }
  if (!document.fullscreenElement) isFullscreen.value = false
}

const handleFullscreenError = () => {
  // Edge can refuse the native request when the page is embedded, when an
  // enterprise policy disables it, or when the gesture is lost. Fall back to
  // the in-page focus layout so the desktop is still usable.
  isFullscreen.value = true
  fullscreenMessage.value = 'Native fullscreen was blocked. Using focus mode; open the desktop in its own tab for true full screen.'
}

const clearFullscreenMode = async () => {
  isFullscreen.value = false
  if (document.fullscreenElement === rangeboxRoot.value) {
    try { await document.exitFullscreen() } catch {}
  }
}

const toggleFullscreen = async () => {
  fullscreenMessage.value = ''
  if (document.fullscreenElement === rangeboxRoot.value) {
    await clearFullscreenMode()
    return
  }
  if (isFullscreen.value) {
    isFullscreen.value = false
    return
  }

  const root = rangeboxRoot.value
  if (!root) return
  if (isCollapsed.value) isCollapsed.value = false

  if (document.fullscreenEnabled === false || typeof root.requestFullscreen !== 'function') {
    isFullscreen.value = true
    fullscreenMessage.value = 'Native fullscreen is unavailable here. Using focus mode.'
    return
  }

  try {
    await root.requestFullscreen()
    isFullscreen.value = true
  } catch {
    isFullscreen.value = true
    fullscreenMessage.value = 'Native fullscreen was blocked. Using focus mode; open the desktop in its own tab for true full screen.'
  }
}

const toggleCollapse = () => {
  isCollapsed.value = !isCollapsed.value
  if (isCollapsed.value && isFullscreen.value) {
    clearFullscreenMode()
  }
}

const toggleClipboard = () => {
  showClipboard.value = !showClipboard.value
}

const closeViewer = () => {
  if (window.history.length > 1) {
    router.back()
  } else {
    router.push('/exercises')
  }
}

const extendSession = async () => {
  if (extending.value) return
  extending.value = true
  connectionMessage.value = ''
  try {
    await axios.post('/labs/extend', null, {
      params: props.sessionId ? { session_id: props.sessionId } : {},
    })
    await fetchTimeRemaining()
    announcedThresholds.clear()
    if (timeRemaining.value !== null) startTimer()
    liveMessage.value = 'Session extended. Reloading the desktop.'
    await connect()
  } catch (e) {
    connectionMessage.value = e.response?.data?.detail || 'Could not extend the session. Try reloading the page.'
  } finally {
    extending.value = false
  }
}

const submitFlag = async () => {  const labId = props.labContext?.lab_id
  const flag = extractFlag(flagValue.value)
  if (!labId || !flag || flagSubmitting.value) return
  flagValue.value = flag
  flagSubmitting.value = true
  flagMessage.value = ''
  flagError.value = false
  try {
    const params = props.labContext?.course_id
      ? { course_id: props.labContext.course_id }
      : {}
    const { data } = await axios.post(
      `/exercises/labs/${labId}/submit-flag`,
      { flag },
      { params },
    )
    flagError.value = !data?.correct
    flagMessage.value = data?.message || (data?.correct ? 'Flag accepted.' : 'Flag not accepted yet.')
    if (data?.correct) {
      flagValue.value = ''
      flagAccepted.value = true
    }
  } catch (error) {
    flagError.value = true
    flagMessage.value = error.response?.data?.detail || 'Could not submit the flag. Try again.'
  } finally {
    flagSubmitting.value = false
  }
}

// Getting text into the guest by TYPING it as keystrokes. rfb.clipboardPasteFrom
// only sets the RFB clipboard channel, which needs a clipboard agent inside the
// guest to land anywhere -- Dockur Windows ships none, so the old "Send to VM"
// silently did nothing. sendKey injects each character as a real keypress, which
// the guest receives regardless of clipboard support, landing directly in the
// focused window (e.g. PowerShell). QEMU's VNC maps keysyms (incl. shift for
// uppercase/symbols) itself, so a keysym-only event per char is enough.
const _KEYSYMS = { '\n': 0xff0d, '\r': 0xff0d, '\t': 0xff09 }
function _charKeysym(ch) {
  if (_KEYSYMS[ch] != null) return _KEYSYMS[ch]
  const cp = ch.codePointAt(0)
  return cp < 0x100 ? cp : 0x01000000 + cp   // Latin-1: keysym==codepoint; else X11 Unicode keysym
}
const sendClipboard = async () => {
  if (!clipboardText.value) return
  const text = clipboardText.value
  if (transport.value === 'kasm') {
    if (kasmClipboard.send(kasmFrame.value?.contentWindow, text)) {
      clipboardNotice.value = 'Sent to the desktop clipboard.'
    }
    return
  }
  if (!rfb) return
  try { rfb.focus() } catch {}
  // Best-effort clipboard set too (harmless; helps guests that DO have an agent).
  try { rfb.clipboardPasteFrom(text) } catch {}
  for (const ch of text) {
    const keysym = _charKeysym(ch)
    try {
      rfb.sendKey(keysym, null, true)
      rfb.sendKey(keysym, null, false)
    } catch {}
    await new Promise(r => setTimeout(r, 15))   // pace so the guest keeps up
  }
}

const receiveClipboard = () => {
  if (transport.value === 'kasm') {
    clipboardNotice.value = 'Copy inside the desktop; the text appears here automatically.'
    return
  }
  // Request clipboard from VNC — the 'clipboard' event handler above will catch it
  if (rfb) {
    rfb.focus()
  }
}

// Escape is the browser's own fullscreen exit key. Keep the in-page focus
// fallback in step when native fullscreen is not active.
const handleKeydown = (e) => {
  if (e.key === 'Escape' && isFullscreen.value && !document.fullscreenElement) {
    isFullscreen.value = false
  }
}

const reloadPage = () => window.location.reload()

const onVisibilityChange = () => {
  // A backgrounded tab often loses its websocket. Reconnect when the learner
  // returns, but never resurrect an ended session.
  if (
    document.visibilityState === 'visible' &&
    connectionState.value === 'disconnected' &&
    !unmounted
  ) {
    connect()
  }
}

onMounted(async () => {
  window.addEventListener('keydown', handleKeydown)
  window.addEventListener('message', onWindowMessage)
  document.addEventListener('visibilitychange', onVisibilityChange)
  document.addEventListener('fullscreenchange', handleFullscreenChange)
  document.addEventListener('fullscreenerror', handleFullscreenError)

  // Watch viewport container for size changes and re-trigger noVNC scaling.
  // Debounce so dragging a window edge does not flip scaleViewport on every
  // frame (which made the desktop visibly jump).
  if (vncContainer.value) {
    resizeObserver = new ResizeObserver(() => {
      if (!rfb) return
      if (resizeTimer) clearTimeout(resizeTimer)
      resizeTimer = setTimeout(() => {
        resizeTimer = null
        if (!rfb || unmounted) return
        rfb.scaleViewport = false
        rfb.scaleViewport = true
      }, 150)
    })
    resizeObserver.observe(vncContainer.value)
  }

  // Check impersonation status for standalone RangeBox (admin only)
  if (isAdmin() && props.standalone) {
    impersonationPoll.start()
  }

  // Skip the startup grace period when the parent already knows the desktop
  // is ready; otherwise wait briefly for the container's VNC server to start.
  if (props.ready) {
    connect()
  } else {
    initialConnectTimer = setTimeout(connect, 2000)
  }
})

onUnmounted(() => {
  unmounted = true
  window.removeEventListener('keydown', handleKeydown)
  window.removeEventListener('message', onWindowMessage)
  document.removeEventListener('visibilitychange', onVisibilityChange)
  document.removeEventListener('fullscreenchange', handleFullscreenChange)
  document.removeEventListener('fullscreenerror', handleFullscreenError)
  if (document.fullscreenElement === rangeboxRoot.value) {
    document.exitFullscreen().catch(() => {})
  }
  stopTimer()
  if (resizeObserver) { resizeObserver.disconnect(); resizeObserver = null }
  if (reconnectTimer) clearTimeout(reconnectTimer)
  if (initialConnectTimer) clearTimeout(initialConnectTimer)
  if (scaleTimer) clearTimeout(scaleTimer)
  if (resizeTimer) clearTimeout(resizeTimer)
  kasmUrl.value = ''
  if (rfb) {
    try { rfb.disconnect() } catch {}
    rfb = null
  }
})

// Reconnect if session changes
watch(() => props.sessionId, (newVal, oldVal) => {
  if (newVal !== oldVal) {
    reconnectAttempts = 0
    connect()
  }
})
</script>

<style scoped>
.rangebox {
  display: flex;
  flex-direction: column;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  overflow: hidden;
  background: var(--bg-secondary);
  color: var(--text-primary);
  margin-bottom: 1rem;
}

.rangebox--fullscreen {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 9999;
  border-radius: 0;
  margin: 0;
}

.rangebox--collapsed {
  height: auto;
}

/* Toolbar */
.rangebox__toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.5rem 0.75rem;
  background: var(--bg-primary);
  border-bottom: 1px solid var(--border-color);
  flex-shrink: 0;
  gap: 0.5rem;
  flex-wrap: wrap;
  row-gap: 0.35rem;
}

.rangebox__toolbar-left,
.rangebox__toolbar-right {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  flex-wrap: wrap;
  min-width: 0;
}

.rangebox__toolbar-right {
  justify-content: flex-end;
}

.rangebox__label {
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--text-secondary);
  letter-spacing: 0.05em;
  text-transform: uppercase;
}

.rangebox__fullscreen-note {
  max-width: 34rem;
  padding: 0.15rem 0.5rem;
  border: 1px solid color-mix(in srgb, var(--warning) 40%, transparent);
  border-radius: 4px;
  background: var(--warning-bg);
  color: var(--warning-text);
  font-size: 0.68rem;
  line-height: 1.4;
}

.rangebox__impersonate-badge {
  font-size: 0.7rem;
  font-weight: 700;
  color: var(--bg-primary);
  background: var(--danger);
  padding: 0.15rem 0.6rem;
  border-radius: 4px;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  animation: pulse 2s infinite;
}

.rangebox__timer {
  font-family: 'JetBrains Mono', 'Fira Code', monospace;
  font-size: 0.8rem;
  color: var(--success);
  background: var(--success-bg);
  padding: 0.15rem 0.5rem;
  border-radius: 4px;
  letter-spacing: 0.05em;
}

.rangebox__timer--warning {
  color: var(--danger);
  background: var(--danger-bg);
  animation: pulse 1.5s infinite;
}

.rangebox__status {
  display: flex;
  align-items: center;
  gap: 0.35rem;
  font-size: 0.75rem;
  color: var(--text-muted);
}

.rangebox__status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--text-muted);
}

.rangebox__status--connecting .rangebox__status-dot {
  background: var(--warning);
  animation: pulse 1.5s infinite;
}

.rangebox__status--connected .rangebox__status-dot {
  background: var(--success);
}

.rangebox__status--disconnected .rangebox__status-dot {
  background: var(--danger);
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

.rangebox__btn {
  padding: 0.25rem 0.6rem;
  font-size: 0.75rem;
  border: 1px solid var(--border-color);
  border-radius: 4px;
  background: transparent;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.15s;
}

.rangebox__select {
  padding: 0.25rem 0.4rem;
  border: 1px solid var(--border-color);
  border-radius: 4px;
  background: var(--bg-secondary);
  color: var(--text-primary);
  font-size: 0.72rem;
}

.rangebox__btn:hover {
  background: var(--hover-bg);
  color: var(--hover-text);
}

.rangebox__btn--active {
  background: var(--accent-bg);
  border-color: color-mix(in srgb, var(--accent) 40%, transparent);
  color: var(--accent-text);
}

.rangebox__btn--primary {
  background: var(--success-bg);
  border-color: color-mix(in srgb, var(--success) 40%, transparent);
  color: var(--success);
}

.rangebox__btn--primary:hover {
  background: color-mix(in srgb, var(--success) 28%, transparent);
  color: var(--success);
}

.rangebox__btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* Touch and narrow screens: keep the toolbar reachable without a mouse. */
@media (pointer: coarse), (max-width: 640px) {
  .rangebox__btn,
  .rangebox__select {
    min-height: 44px;
  }

  .rangebox__btn {
    padding: 0.45rem 0.7rem;
  }
}

/* Clipboard panel */
.rangebox__clipboard {
  padding: 0.5rem 0.75rem;
  background: var(--bg-primary);
  border-bottom: 1px solid var(--border-color);
}

.rangebox__clipboard textarea {
  width: 100%;
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 4px;
  color: var(--text-primary);
  padding: 0.5rem;
  font-family: 'JetBrains Mono', 'Fira Code', monospace;
  font-size: 0.8rem;
  resize: vertical;
}

.rangebox__clipboard-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  margin-top: 0.4rem;
}

.rangebox__clipboard-group {
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
}

.rangebox__disconnected-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  justify-content: center;
}

.rangebox__clipboard-note {
  margin: 0.35rem 0 0;
  color: var(--text-muted);
  font-size: 0.66rem;
}

.rangebox__clipboard-warning {
  margin: 0.25rem 0 0;
  color: var(--warning-text);
  font-size: 0.7rem;
  font-weight: 600;
}

/* VNC viewport */
.rangebox__viewport {
  position: relative;
  flex: 1;
  min-height: 400px;
  background: #000;
  overflow: hidden;
}

.rangebox__kasm {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  border: 0;
  background: #000;
  z-index: 1;
}

.rangebox--fullscreen .rangebox__viewport {
  min-height: 0;
}

/* noVNC handles canvas sizing via scaleViewport — do NOT override
   width/height here or mouse coordinates will be offset. */

/* Lab dock: target IPs and flag entry inside the RangeBox window */
.rangebox__lab-dock {
  flex-shrink: 0;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem 0.9rem;
  padding: 0.55rem 0.75rem;
  background: var(--bg-primary);
  border-top: 1px solid var(--border-color);
}

.rangebox__lab-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.35rem 0.75rem;
  min-width: 0;
}

.rangebox__lab-name {
  color: var(--text-primary);
  font-size: 0.8rem;
  white-space: nowrap;
}

.rangebox__lab-network,
.rangebox__lab-target,
.rangebox__ip-chip {
  color: var(--text-secondary);
  font-size: 0.72rem;
  white-space: nowrap;
}

.rangebox__lab-hint {
  color: var(--text-muted);
  font-size: 0.68rem;
  font-style: italic;
}

.rangebox__ip-chip {
  padding: 0.12rem 0.45rem;
  border: 1px solid color-mix(in srgb, var(--accent) 28%, transparent);
  border-radius: 999px;
  background: var(--accent-bg);
  cursor: pointer;
  font: inherit;
  color: inherit;
}

.rangebox__ip-chip:hover {
  border-color: color-mix(in srgb, var(--accent) 55%, transparent);
  background: color-mix(in srgb, var(--accent) 18%, transparent);
}

.rangebox__ip-chip:focus-visible {
  outline: 2px solid var(--accent-text);
  outline-offset: 2px;
}

.rangebox__ip-copied {
  margin-left: 0.2rem;
  color: var(--success);
  font-size: 0.62rem;
  font-weight: 700;
  text-transform: uppercase;
}

.rangebox__lab-network code,
.rangebox__lab-target code,
.rangebox__ip-chip code {
  color: var(--accent-text);
}

.rangebox__flag-accepted {
  color: var(--success);
  font-size: 0.72rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.rangebox__flag-form {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.45rem;
  margin-left: auto;
  min-width: 0;
}

.rangebox__flag-label {
  color: var(--text-secondary);
  font-size: 0.72rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.rangebox__flag-input {
  width: min(260px, 40vw);
  padding: 0.35rem 0.55rem;
  border: 1px solid var(--border-color);
  border-radius: 4px;
  background: var(--bg-secondary);
  color: var(--text-primary);
  font-family: 'JetBrains Mono', 'Fira Code', monospace;
  font-size: 0.78rem;
}

.rangebox__flag-input:focus {
  outline: 2px solid var(--accent-text);
  outline-offset: 1px;
}

/* Icon-only actions in the dock: compact, still labelled for assistive tech
   through title/aria-label on the control itself. */
.rangebox__icon-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  width: 1.75rem;
  height: 1.75rem;
  padding: 0;
  border: 1px solid var(--border-color);
  border-radius: 4px;
  background: transparent;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.15s;
}

.rangebox__icon-btn svg {
  width: 0.95rem;
  height: 0.95rem;
}

.rangebox__icon-btn:hover {
  border-color: color-mix(in srgb, var(--accent) 50%, transparent);
  background: var(--accent-bg);
  color: var(--accent-text);
}

.rangebox__icon-btn:focus-visible {
  outline: 2px solid var(--accent-text);
  outline-offset: 1px;
}

@media (pointer: coarse), (max-width: 640px) {
  .rangebox__icon-btn {
    width: 2.25rem;
    height: 2.25rem;
  }

  .rangebox__icon-btn svg {
    width: 1.05rem;
    height: 1.05rem;
  }
}

.rangebox__flag-message {
  flex-basis: 100%;
  color: var(--success);
  font-size: 0.72rem;
}

.rangebox__flag-hint {
  margin: 0.35rem 0 0;
  color: var(--text-muted);
  font-size: 0.68rem;
  line-height: 1.4;
}

.rangebox__disconnected-hint {
  max-width: 32rem;
  margin: 0.35rem 0 0.75rem;
  color: var(--warning-text);
  font-size: 0.78rem;
  line-height: 1.45;
  text-align: center;
}

.rangebox__flag-message--error,
.rangebox__flag-done {
  color: var(--warning-text);
}

.rangebox__flag-done {
  margin: 0;
  font-size: 0.72rem;
}

/* Connecting overlay */
.rangebox__connecting,
.rangebox__disconnected {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 2;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: color-mix(in srgb, var(--bg-primary) 88%, transparent);
  color: var(--text-secondary);
  z-index: 10;
}

.rangebox__connecting-hint {
  font-size: 0.8rem;
  color: var(--text-muted);
  margin-top: 0.25rem;
}

.rangebox__spinner {
  width: 36px;
  height: 36px;
  border: 3px solid var(--border-color);
  border-top-color: var(--success);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 1rem;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.rangebox__btn--close {
  margin-left: 0.35rem;
  border-color: color-mix(in srgb, var(--danger) 45%, transparent);
  color: var(--danger);
}

.rangebox__btn--close:hover {
  background: var(--danger-bg);
  color: var(--danger);
}

/* Phone workspace: a compact scrollable toolbar, a docked thumb-friendly
   flag form, and 16px form controls so mobile browsers do not auto-zoom. */
@media (max-width: 768px) {
  .rangebox {
    margin-bottom: 0;
  }

  .rangebox__toolbar {
    padding: 0.4rem 0.5rem;
    gap: 0.3rem;
  }

  .rangebox__toolbar-left {
    flex: 1 1 100%;
    justify-content: space-between;
    gap: 0.35rem;
    flex-wrap: nowrap;
  }

  .rangebox__status {
    font-size: 0.7rem;
    white-space: nowrap;
  }

  .rangebox__label,
  .rangebox__fullscreen-note {
    display: none;
  }

  .rangebox__toolbar-right {
    flex: 0 0 100%;
    justify-content: flex-start;
    flex-wrap: nowrap;
    gap: 0.3rem;
    overflow-x: auto;
    padding-bottom: 2px;
    scrollbar-width: none;
    -webkit-overflow-scrolling: touch;
  }

  .rangebox__toolbar-right::-webkit-scrollbar {
    display: none;
  }

  .rangebox__btn,
  .rangebox__select {
    flex: 0 0 auto;
    min-height: 44px;
    white-space: nowrap;
    touch-action: manipulation;
  }

  .rangebox__btn {
    padding: 0.45rem 0.6rem;
    font-size: 0.76rem;
  }

  .rangebox__select {
    font-size: 16px;
  }

  .rangebox__btn--close {
    order: -1;
    margin-left: 0;
  }

  .rangebox__viewport {
    min-height: 220px;
  }

  .rangebox__clipboard {
    padding: 0.5rem;
    max-height: 42dvh;
    overflow-y: auto;
  }

  .rangebox__clipboard textarea {
    font-size: 16px;
  }

  .rangebox__clipboard-actions,
  .rangebox__clipboard-group {
    width: 100%;
  }

  .rangebox__clipboard-group {
    flex-direction: row;
    flex-wrap: wrap;
  }

  .rangebox__clipboard-group .rangebox__btn {
    flex: 1 1 auto;
  }

  .rangebox__lab-dock {
    flex-direction: column;
    align-items: stretch;
    gap: 0.4rem;
    padding: 0.5rem 0.55rem calc(0.5rem + env(safe-area-inset-bottom));
  }

  .rangebox__lab-meta {
    flex-wrap: nowrap;
    gap: 0.4rem;
    overflow-x: auto;
    padding-bottom: 2px;
    scrollbar-width: none;
    -webkit-overflow-scrolling: touch;
  }

  .rangebox__lab-meta::-webkit-scrollbar {
    display: none;
  }

  .rangebox__lab-name {
    max-width: 55vw;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .rangebox__lab-hint,
  .rangebox__flag-hint {
    display: none;
  }

  .rangebox__ip-chip {
    display: inline-flex;
    align-items: center;
    min-height: 36px;
  }

  .rangebox__flag-form {
    width: 100%;
    margin-left: 0;
    flex-wrap: nowrap;
    align-items: stretch;
    gap: 0.35rem;
  }

  .rangebox__flag-label {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip: rect(0, 0, 0, 0);
    white-space: nowrap;
  }

  .rangebox__flag-input {
    flex: 1 1 auto;
    width: auto;
    min-width: 0;
    min-height: 44px;
    font-size: 16px;
  }

  .rangebox__flag-form .rangebox__btn {
    flex: 0 0 auto;
    min-height: 44px;
    padding: 0.45rem 0.65rem;
  }

  .rangebox__flag-form .rangebox__icon-btn {
    flex: 0 0 auto;
    width: 44px;
    height: 44px;
  }

  .rangebox__flag-message {
    flex-basis: 100%;
    order: 10;
  }

  .rangebox__disconnected {
    padding: 1rem;
  }

  .rangebox__disconnected-actions {
    width: 100%;
  }

  .rangebox__disconnected-actions .rangebox__btn {
    flex: 1 1 auto;
  }
}

@media (prefers-reduced-motion: reduce) {
  .rangebox__spinner,
  .rangebox__status--connecting .rangebox__status-dot,
  .rangebox__impersonate-badge,
  .rangebox__timer--warning {
    animation: none;
  }
  .rangebox__btn,
  .rangebox__icon-btn {
    transition: none;
  }
}
</style>


