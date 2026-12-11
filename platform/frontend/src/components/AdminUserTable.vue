<template>
  <!-- Users Search & Filter Bar -->
  <div class="user-toolbar">
    <div class="user-toolbar__search">
      <label class="visually-hidden" for="admin-user-search">Search users</label>
      <input
        id="admin-user-search"
        v-model="userSearch"
        type="search"
        placeholder="Search name, username, email, or student ID..."
        class="search-input"
        autocomplete="off"
      />
    </div>

    <div class="user-toolbar__filters">
      <label class="filter-field">
        <span class="filter-field__label">Status</span>
        <select v-model="userStatusFilter" class="filter-select" aria-label="Filter users by status">
          <option value="">All statuses</option>
          <option value="active">Active</option>
          <option value="pending">Pending approval</option>
          <option value="locked">Locked</option>
          <option value="disabled">Disabled</option>
        </select>
      </label>

      <label class="filter-field">
        <span class="filter-field__label">Role</span>
        <select v-model="userRoleFilter" class="filter-select" aria-label="Filter users by role">
          <option value="">All roles</option>
          <option value="admin">Admin</option>
          <option value="instructor">Instructor</option>
          <option value="student">Student</option>
        </select>
      </label>

      <label class="filter-field">
        <span class="filter-field__label">Last sign-in</span>
        <select v-model="userLoginFilter" class="filter-select" aria-label="Filter users by last sign-in">
          <option value="">Any time</option>
          <option value="today">Today</option>
          <option value="7d">Last 7 days</option>
          <option value="30d">Last 30 days</option>
          <option value="never">Never signed in</option>
        </select>
      </label>

      <label class="filter-field">
        <span class="filter-field__label">VPN</span>
        <select v-model="userVpnFilter" class="filter-select" aria-label="Filter users by VPN registration">
          <option value="">Any VPN state</option>
          <option value="registered">Registered</option>
          <option value="unregistered">Not registered</option>
        </select>
      </label>

      <label class="filter-field">
        <span class="filter-field__label">Sort by</span>
        <select v-model="userSort" class="filter-select" aria-label="Sort users">
          <option value="attention">Needs attention first</option>
          <option value="last_login_desc">Last sign-in: newest</option>
          <option value="last_login_asc">Last sign-in: oldest</option>
          <option value="username">Username A-Z</option>
          <option value="created_desc">Newest accounts</option>
        </select>
      </label>
    </div>

    <div class="user-toolbar__summary">
      <span class="results-count">
        Showing {{ userRangeStart }}–{{ userRangeEnd }} of {{ filteredUsers.length }}
        user{{ filteredUsers.length !== 1 ? 's' : '' }}
        <span v-if="userFiltersActive"> (filtered)</span>
      </span>
      <button
        v-if="userViewAdjusted"
        type="button"
        class="btn btn--secondary btn--sm"
        @click="clearUserFilters"
      >
        Clear filters
      </button>
    </div>
  </div>

  <!-- Users Table -->
  <div class="table-container user-table-container" tabindex="0" role="region" aria-label="Users table">
    <table class="data-table user-table">
      <caption class="visually-hidden">Users with role, account status, last sign-in, and VPN registration</caption>
      <thead>
        <tr>
          <th scope="col">User</th>
          <th scope="col">Email</th>
          <th scope="col">Role</th>
          <th scope="col">Status</th>
          <th scope="col">Last sign-in</th>
          <th scope="col">VPN</th>
          <th scope="col" class="cell-actions-header">Actions</th>
        </tr>
      </thead>
      <tbody>
        <tr v-if="filteredUsers.length === 0">
          <td colspan="7" class="empty-row">
            No users match the current filters.
            <button
              v-if="userViewAdjusted"
              type="button"
              class="link-button"
              @click="clearUserFilters"
            >
              Clear filters
            </button>
          </td>
        </tr>
        <tr
          v-for="user in paginatedUsers"
          :key="user.id"
          :class="{ 'row--inactive': !user.is_active }"
        >
          <td class="cell-primary" data-label="User">
            <div class="user-identity">
              <span
                class="exercise-status-dot"
                :class="user.is_active ? 'exercise-status-dot--active' : 'exercise-status-dot--inactive'"
                aria-hidden="true"
              ></span>
              <div class="user-identity__body">
                <div class="user-identity__name">
                  <PrivacyText :value="user.username" fallback="Deleted user" />
                  <span
                    v-if="user.must_change_password"
                    class="password-change-badge"
                    title="Password change required"
                  >
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                      <rect x="4" y="10" width="16" height="11" rx="2"/>
                      <path d="M8 10V7a4 4 0 0 1 8 0v3"/>
                    </svg>
                    <span class="visually-hidden">Password change required</span>
                  </span>
                  <span
                    v-if="user.password_login_disabled"
                    class="status-badge status-badge--sso"
                    title="Managed by an identity provider"
                  >
                    SSO
                  </span>
                </div>
              </div>
            </div>
          </td>
          <td class="masked-email" data-label="Email"><PrivacyText :value="user.email" type="email" /></td>
          <td data-label="Role">
            <span class="status-badge" :class="roleBadgeClass(user.role)">
              {{ roleLabel(user.role) }}
            </span>
          </td>
          <td data-label="Status">
            <span class="status-badge" :class="statusBadgeClass(user)">
              {{ statusLabel(user) }}
            </span>
          </td>
          <td class="cell-last-login" data-label="Last sign-in">
            <span
              :class="['last-login', { 'last-login--never': !user.last_login_at }]"
              :title="lastLoginTitle(user)"
            >
              {{ lastLoginLabel(user) }}
            </span>
          </td>
          <td data-label="VPN">
            <span v-if="user.vpn_registered" class="vpn-status vpn-status--yes" title="VPN registered">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                <polyline points="20 6 9 17 4 12"/>
              </svg>
              <span class="visually-hidden">Registered</span>
            </span>
            <span v-else class="vpn-status vpn-status--no" title="VPN not registered">-</span>
          </td>
          <td class="cell-actions" data-label="Actions">
            <button @click="$emit('view', user.id)" class="action-btn action-btn--view" title="View Details" aria-label="View details">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M1 12S5 4 12 4S23 12 23 12S19 20 12 20S1 12 1 12Z"/>
                <circle cx="12" cy="12" r="3"/>
              </svg>
            </button>
            <button v-if="user.is_locked" @click="$emit('unlock', user.id)" class="action-btn action-btn--unlock" title="Unlock" aria-label="Unlock account">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                <path d="M7 11V7C7 4.2 9.2 2 12 2C13.5 2 14.8 2.6 15.8 3.6"/>
              </svg>
            </button>
            <button v-if="!user.is_approved" @click="$emit('approve', user.id)" class="action-btn action-btn--approve" title="Approve" aria-label="Approve account">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="20 6 9 17 4 12"/>
              </svg>
            </button>
            <button @click="$emit('edit', user)" class="action-btn action-btn--reset" title="Edit User" aria-label="Edit user">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M21 2L19 4M19 4L15.5 7.5L16.5 8.5L20 5L19 4Z"/>
                <path d="M11 6C7.7 6 5 8.7 5 12S7.7 18 11 18C12.7 18 14.2 17.3 15.2 16.2"/>
                <path d="M13.5 9.5L15 8"/>
              </svg>
            </button>
            <button
              @click="$emit('toggle-active', user)"
              :class="['action-btn', user.is_active ? 'action-btn--archive' : 'action-btn--approve']"
              :title="user.is_active ? 'Disable' : 'Enable'" :aria-label="user.is_active ? 'Disable account' : 'Enable account'"
            >
              <svg v-if="!user.is_active" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="20 6 9 17 4 12"/>
              </svg>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="10"/><line x1="4.93" y1="4.93" x2="19.07" y2="19.07"/>
              </svg>
            </button>
            <button @click="$emit('delete', user.id)" class="action-btn action-btn--delete" title="Delete" aria-label="Delete account">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="3 6 5 6 21 6"/>
                <path d="M19 6V20C19 21.1 18.1 22 17 22H7C5.9 22 5 21.1 5 20V6M8 6V4C8 2.9 8.9 2 10 2H14C15.1 2 16 2.9 16 4V6"/>
              </svg>
            </button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
  <div v-if="userTotalPages > 1" class="user-pagination">
    <button type="button" @click="userPage = userPage - 1" :disabled="userPage <= 1" class="btn btn--secondary btn--sm">Prev</button>
    <span class="pagination__status">Page {{ userPage }} of {{ userTotalPages }}</span>
    <button type="button" @click="userPage = userPage + 1" :disabled="userPage >= userTotalPages" class="btn btn--secondary btn--sm">Next</button>
  </div>
</template>

<script setup>
// The users list itself stays in the parent: this component owns only the view
// state (filters, sort, page) and reports the action the operator chose. That
// keeps every request and its authorization in one place.
import { computed, ref, watch } from 'vue'

import PrivacyText from './PrivacyText.vue'
import { getUserTimeZone } from '../utils/timezone'

const props = defineProps({
  users: { type: Array, default: () => [] },
})

defineEmits(['view', 'unlock', 'approve', 'edit', 'toggle-active', 'delete'])

const userSearch = ref('')
const userStatusFilter = ref('')
const userRoleFilter = ref('')
const userLoginFilter = ref('')
const userVpnFilter = ref('')
const userSort = ref('attention')
const userPage = ref(1)
const usersPerPage = 25

// The tab unmounts when the admin looks at another section, so keep the view
// state in the session rather than losing a filter on every tab switch.
const FILTER_STORAGE_KEY = 'ocr_admin_user_filters'
const savedFilters = (() => {
  try {
    return JSON.parse(sessionStorage.getItem(FILTER_STORAGE_KEY) || '{}') || {}
  } catch {
    return {}
  }
})()

if (typeof savedFilters.search === 'string') userSearch.value = savedFilters.search
if (typeof savedFilters.status === 'string') userStatusFilter.value = savedFilters.status
if (typeof savedFilters.role === 'string') userRoleFilter.value = savedFilters.role
if (typeof savedFilters.login === 'string') userLoginFilter.value = savedFilters.login
if (typeof savedFilters.vpn === 'string') userVpnFilter.value = savedFilters.vpn
if (typeof savedFilters.sort === 'string') userSort.value = savedFilters.sort
if (Number.isInteger(savedFilters.page) && savedFilters.page > 0) userPage.value = savedFilters.page

// Lets the parent jump to a named account, e.g. after "Review new registrations".
defineExpose({
  setSearch(value) {
    userSearch.value = value || ''
    userPage.value = 1
  },
  setStatus(value) {
    userStatusFilter.value = value || ''
    userPage.value = 1
  },
})

const userFiltersActive = computed(() => Boolean(
  userSearch.value.trim() ||
  userStatusFilter.value ||
  userRoleFilter.value ||
  userLoginFilter.value ||
  userVpnFilter.value
))

const userViewAdjusted = computed(() => userFiltersActive.value || userSort.value !== 'attention')

const lastLoginTime = (user) => {
  if (!user.last_login_at) return null
  const raw = String(user.last_login_at)
  const date = new Date(raw.endsWith('Z') || raw.includes('+') ? raw : raw + 'Z')
  return Number.isNaN(date.getTime()) ? null : date.getTime()
}

const userMatchesLoginFilter = (user) => {
  if (!userLoginFilter.value) return true
  if (userLoginFilter.value === 'never') return !user.last_login_at
  const time = lastLoginTime(user)
  if (time === null) return false
  if (userLoginFilter.value === 'today') {
    const date = new Date(time)
    const now = new Date()
    return date.toDateString() === now.toDateString()
  }
  const days = userLoginFilter.value === '7d' ? 7 : 30
  return Date.now() - time <= days * 24 * 60 * 60 * 1000
}

const compareLastLogin = (a, b) => {
  const at = lastLoginTime(a)
  const bt = lastLoginTime(b)
  if (at === null && bt === null) return 0
  if (at === null) return 1
  if (bt === null) return -1
  return at - bt
}

const filteredUsers = computed(() => {
  let list = props.users
  const q = userSearch.value.trim().toLowerCase()
  if (q) {
    list = list.filter(u => [
      u.username,
      u.email,
      u.first_name,
      u.last_name,
      u.student_id,
      u.organization,
    ].some(value => value && String(value).toLowerCase().includes(q)))
  }
  if (userStatusFilter.value) {
    switch (userStatusFilter.value) {
      case 'locked': list = list.filter(u => u.is_locked); break
      case 'pending': list = list.filter(u => !u.is_approved && u.is_active); break
      case 'active': list = list.filter(u => u.is_active && u.is_approved && !u.is_locked); break
      case 'disabled': list = list.filter(u => !u.is_active); break
    }
  }
  if (userRoleFilter.value) {
    list = list.filter(u => (u.role || 'student') === userRoleFilter.value)
  }
  if (userLoginFilter.value) {
    list = list.filter(userMatchesLoginFilter)
  }
  if (userVpnFilter.value) {
    list = list.filter(u => userVpnFilter.value === 'registered' ? u.vpn_registered : !u.vpn_registered)
  }

  const staffRank = (u) => (u.role === 'admin' || u.role === 'instructor' ? 1 : 0)
  const approvalRank = (u) => (u.is_approved ? 1 : 0)
  const nameKey = (u) => (u.username || '').toLocaleLowerCase()
  const sorters = {
    attention: (a, b) => approvalRank(a) - approvalRank(b) || staffRank(a) - staffRank(b) || nameKey(a).localeCompare(nameKey(b)),
    last_login_desc: (a, b) => compareLastLogin(b, a) || nameKey(a).localeCompare(nameKey(b)),
    last_login_asc: (a, b) => compareLastLogin(a, b) || nameKey(a).localeCompare(nameKey(b)),
    username: (a, b) => nameKey(a).localeCompare(nameKey(b)),
    created_desc: (a, b) => (Date.parse(b.created_at || 0) || 0) - (Date.parse(a.created_at || 0) || 0),
  }
  return [...list].sort(sorters[userSort.value] || sorters.attention)
})

const userTotalPages = computed(() => Math.max(1, Math.ceil(filteredUsers.value.length / usersPerPage)))

const userRangeStart = computed(() => filteredUsers.value.length === 0 ? 0 : (userPage.value - 1) * usersPerPage + 1)
const userRangeEnd = computed(() => Math.min(userPage.value * usersPerPage, filteredUsers.value.length))

const paginatedUsers = computed(() => {
  const start = (userPage.value - 1) * usersPerPage
  return filteredUsers.value.slice(start, start + usersPerPage)
})

const clearUserFilters = () => {
  userSearch.value = ''
  userStatusFilter.value = ''
  userRoleFilter.value = ''
  userLoginFilter.value = ''
  userVpnFilter.value = ''
  userSort.value = 'attention'
}

const roleLabel = (role) => role === 'admin' ? 'Admin' : role === 'instructor' ? 'Instructor' : 'Student'
const roleBadgeClass = (role) => role === 'admin' ? 'status-badge--admin' : role === 'instructor' ? 'status-badge--instructor' : 'status-badge--student'

const statusLabel = (user) => {
  if (user.is_locked) return 'Locked'
  if (!user.is_active) return 'Disabled'
  if (!user.is_approved) return 'Pending'
  return 'Active'
}
const statusBadgeClass = (user) => {
  if (user.is_locked) return 'status-badge--locked'
  if (!user.is_active) return 'status-badge--muted'
  if (!user.is_approved) return 'status-badge--pending'
  return 'status-badge--approved'
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const d = new Date(dateStr.endsWith('Z') || dateStr.includes('+') ? dateStr : dateStr + 'Z')
  return d.toLocaleString('en-US', { timeZone: getUserTimeZone() })
}

const formatDateShort = (dt) => {
  if (!dt) return ''
  const d = new Date(dt.endsWith('Z') || dt.includes('+') ? dt : dt + 'Z')
  return d.toLocaleDateString('en-US', { timeZone: getUserTimeZone(), month: 'short', day: 'numeric', year: 'numeric' })
}

const lastLoginLabel = (user) => {
  if (!user.last_login_at) return 'Never'
  const time = lastLoginTime(user)
  if (time === null) return 'Unknown'
  const minutes = Math.floor((Date.now() - time) / 60000)
  if (minutes < 1) return 'Just now'
  if (minutes < 60) return `${minutes} min ago`
  const hours = Math.floor(minutes / 60)
  if (hours < 24) return `${hours} hr${hours === 1 ? '' : 's'} ago`
  const days = Math.floor(hours / 24)
  if (days === 1) return 'Yesterday'
  if (days < 7) return `${days} days ago`
  return formatDateShort(user.last_login_at)
}

const lastLoginTitle = (user) => user.last_login_at
  ? `Last sign-in: ${formatDate(user.last_login_at)}`
  : 'This account has not signed in yet'

watch([userSearch, userStatusFilter, userRoleFilter, userLoginFilter, userVpnFilter, userSort], () => { userPage.value = 1 })
watch(userTotalPages, (pages) => { if (userPage.value > pages) userPage.value = pages })

watch(
  [userSearch, userStatusFilter, userRoleFilter, userLoginFilter, userVpnFilter, userSort, userPage],
  () => {
    try {
      sessionStorage.setItem(FILTER_STORAGE_KEY, JSON.stringify({
        search: userSearch.value,
        status: userStatusFilter.value,
        role: userRoleFilter.value,
        login: userLoginFilter.value,
        vpn: userVpnFilter.value,
        sort: userSort.value,
        page: userPage.value,
      }))
    } catch {
      // Private mode or a full quota: the filters simply reset next visit.
    }
  },
)
</script>

<style scoped>
/* Buttons (the panel's own copy of the admin button scale) */
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  padding: 0.625rem 1rem;
  font-size: 0.875rem;
  font-weight: 500;
  border-radius: 6px;
  border: none;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn--secondary {
  background: var(--bg-tertiary);
  color: var(--text-primary);
}

.btn--secondary:hover {
  background: var(--nav-label);
}

.btn--sm {
  padding: 0.375rem 0.75rem;
  font-size: 0.8125rem;
}

.btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* Tables */
.table-container {
  width: 100%;
  max-width: 100%;
  min-width: 0;
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th,
.data-table td {
  padding: 0.5rem 0.75rem;
  text-align: left;
  border-bottom: 1px solid var(--border-color);
}

.data-table th {
  font-size: 0.6875rem;
  font-weight: 600;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.data-table td {
  font-size: 0.8125rem;
  color: var(--text-secondary);
}

.cell-primary {
  color: var(--text-primary);
  font-weight: 500;
}

.masked-email {
  color: var(--text-muted);
  font-size: 0.8rem;
  letter-spacing: 0.02em;
}

.cell-actions {
  display: flex;
  gap: 0.5rem;
}

/* Action Buttons */
.action-btn {
  width: 32px;
  height: 32px;
  border-radius: 6px;
  border: none;
  background: transparent;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
  color: var(--text-secondary);
}

.action-btn svg {
  width: 16px;
  height: 16px;
}

.action-btn--unlock {
  background: rgba(59, 130, 246, 0.15);
  color: var(--accent);
}

.action-btn--unlock:hover {
  background: var(--accent);
  color: white;
}

.action-btn--approve {
  background: rgba(34, 197, 94, 0.15);
  color: var(--success);
}

.action-btn--approve:hover {
  background: var(--success);
  color: white;
}

.action-btn--reset {
  background: rgba(245, 158, 11, 0.15);
  color: var(--warning);
}

.action-btn--reset:hover {
  background: var(--warning);
  color: white;
}

.action-btn--delete {
  background: rgba(239, 68, 68, 0.15);
  color: var(--danger);
}

.action-btn--delete:hover {
  background: var(--danger);
  color: white;
}

.action-btn--archive {
  background: rgba(148, 163, 184, 0.15);
  color: var(--text-secondary);
}

.action-btn--archive:hover {
  background: var(--text-secondary);
  color: white;
}

/* Status Badges */
.status-badge {
  display: inline-block;
  padding: 0.25rem 0.625rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 500;
}

.status-badge--locked {
  background: rgba(239, 68, 68, 0.15);
  color: var(--danger);
}

.status-badge--admin {
  background: rgba(139, 92, 246, 0.15);
  color: var(--purple);
}

.status-badge--instructor {
  background: rgba(59, 130, 246, 0.15);
  color: var(--accent-text);
}

.status-badge--approved {
  background: rgba(34, 197, 94, 0.15);
  color: var(--badge-green);
}

.status-badge--pending {
  background: rgba(245, 158, 11, 0.15);
  color: var(--warning);
}

.status-badge--muted {
  background: rgba(148, 163, 184, 0.15);
  color: var(--text-muted);
}

.status-badge--student {
  background: rgba(148, 163, 184, 0.15);
  color: var(--text-secondary);
}

.status-badge--sso {
  margin-left: 0.35rem;
  background: var(--accent-bg);
  color: var(--accent);
  font-size: 0.625rem;
  letter-spacing: 0.04em;
}

/* VPN Status */
.vpn-status {
  display: flex;
  align-items: center;
  justify-content: center;
}

.vpn-status svg {
  width: 16px;
  height: 16px;
}

.vpn-status--yes {
  color: var(--success);
}

.vpn-status--no {
  color: var(--text-muted);
}

.exercise-status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.exercise-status-dot--active {
  background: var(--success);
  box-shadow: 0 0 4px rgba(34, 197, 94, 0.5);
}

.exercise-status-dot--inactive {
  background: var(--text-muted);
}

.search-input {
  flex: 1;
  min-width: 160px;
  padding: 0.5rem 0.75rem;
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 6px;
  color: var(--text-primary);
  font-size: 0.8125rem;
}

.search-input::placeholder {
  color: var(--text-muted);
}

.filter-select {
  padding: 0.5rem 0.75rem;
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 6px;
  color: var(--text-primary);
  font-size: 0.8125rem;
}

.results-count {
  font-size: 0.75rem;
  color: var(--text-muted);
  margin-bottom: 0.75rem;
}

.empty-row {
  text-align: center;
  color: var(--text-muted);
  padding: 2rem 1rem !important;
}

.row--inactive {
  opacity: 0.65;
}

.visually-hidden {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

/* User management toolbar and table */
.user-toolbar {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.user-toolbar__search {
  width: 100%;
}

/* The wrapper is full width but the input is not a flex child, so without this
   it collapses to its default size and the placeholder is cut off. */
.user-toolbar__search .search-input {
  width: 100%;
  box-sizing: border-box;
}

.user-toolbar__filters {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  align-items: flex-end;
}

.filter-field {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  min-width: 9.5rem;
}

.filter-field__label {
  font-size: 0.6875rem;
  font-weight: 600;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  color: var(--text-muted);
}

.user-toolbar__summary {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.user-toolbar__summary .results-count {
  margin-bottom: 0;
}

.user-table {
  min-width: 62rem;
}

.user-table .cell-actions {
  flex-wrap: nowrap;
}

.cell-actions-header {
  text-align: right;
}

.user-identity {
  display: flex;
  align-items: flex-start;
  gap: 0.5rem;
}

.user-identity__body {
  min-width: 0;
}

.user-identity__name {
  color: var(--text-primary);
  font-weight: 600;
}

.cell-last-login {
  white-space: nowrap;
}

.last-login {
  color: var(--text-secondary);
}

.last-login--never {
  color: var(--text-muted);
  font-style: italic;
}

.password-change-badge {
  margin-left: 0.5rem;
  font-size: 0.875rem;
  opacity: 0.8;
}

.password-change-badge {
  display: inline-flex;
  align-items: center;
  margin-left: 0.375rem;
  color: var(--warning);
  vertical-align: middle;
}

.password-change-badge svg {
  width: 0.875rem;
  height: 0.875rem;
}

.user-pagination {
  display: flex;
  gap: 0.5rem;
  margin-top: 1rem;
  justify-content: center;
  align-items: center;
}

.pagination__status {
  color: var(--text-muted);
  font-size: 0.8125rem;
  padding: 0.4rem 0.75rem;
}

.link-button {
  border: 0;
  background: transparent;
  color: var(--accent);
  cursor: pointer;
  font: inherit;
  text-decoration: underline;
  padding: 0 0.25rem;
}

.link-button:hover {
  color: var(--accent-hover, var(--accent));
}

@media (max-width: 900px) {
  .user-toolbar__filters {
    flex-direction: column;
    align-items: stretch;
  }

  .filter-field {
    min-width: 0;
  }

  .user-table {
    min-width: 0;
  }

  .user-table thead {
    display: none;
  }

  .user-table tr {
    display: block;
    border-bottom: 1px solid var(--border-color);
    padding: 0.75rem 0;
  }

  .user-table td {
    display: flex;
    justify-content: space-between;
    gap: 1rem;
    border: 0;
    padding: 0.25rem 0.75rem;
  }

  .user-table td::before {
    content: attr(data-label);
    color: var(--text-muted);
    font-size: 0.6875rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
  }

  .user-table td.empty-row::before {
    content: none;
  }

  .user-table .cell-actions {
    justify-content: flex-end;
  }
}
</style>
