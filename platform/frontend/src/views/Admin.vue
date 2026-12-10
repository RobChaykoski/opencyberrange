<template>
  <div class="admin-page">
    <div class="admin-container">
      <MobileEfficiencyNotice
        title="Admin workspace"
        message="Tables, bulk actions, and settings forms are designed for a wide screen. Reviewing is fine here; use a desktop for edits and bulk changes."
        storage-key="ocr.notice.admin"
      />
      <!-- Header -->
      <div class="admin-header">
        <div>
          <h1 class="page-title">Administration</h1>
          <p class="page-subtitle">{{ adminSummary }}</p>
        </div>
        <div class="admin-header__links">
          <router-link to="/admin/usage" class="btn btn--secondary btn--sm">
            Usage dashboard
          </router-link>
          <router-link to="/reports" class="btn btn--secondary btn--sm">
            Reports &amp; analytics
          </router-link>
        </div>
      </div>

      <nav class="admin-section-nav" aria-label="Admin sections">
        <div v-for="group in adminTabGroups" :key="group.label" class="admin-section-nav__group">
          <span class="admin-section-nav__group-label" aria-hidden="true">{{ group.label }}</span>
          <div class="admin-section-nav__items" role="group" :aria-label="group.label">
            <button
              v-for="tab in group.tabs"
              :key="tab.key"
              type="button"
              class="admin-section-nav__item"
              :class="{ 'admin-section-nav__item--active': activeTab === tab.key }"
              :aria-current="activeTab === tab.key ? 'page' : undefined"
              @click="selectAdminTab(tab.key)"
            >
              {{ tab.label }}
              <span v-if="tab.count" class="admin-section-nav__count">{{ tab.count }}</span>
            </button>
          </div>
        </div>
      </nav>

      <!-- Alert messages render through the shared global toast -->
      <Toast />

      <!-- New registration notification: shown while the admin is on the portal -->
      <div v-if="newRegistrations.length" class="registration-banner" role="status" aria-live="polite">
        <div class="registration-banner__body">
          <span class="registration-banner__dot" aria-hidden="true"></span>
          <div>
            <strong>{{ newRegistrations.length }} new registration{{ newRegistrations.length === 1 ? '' : 's' }}</strong>
            <p>{{ newRegistrationSummary }}</p>
          </div>
        </div>
        <div class="registration-banner__actions">
          <button class="btn btn--success btn--sm" @click="reviewNewRegistrations">
            {{ newRegistrationHasPending ? 'Review pending' : 'View users' }}
          </button>
          <button class="btn btn--secondary btn--sm" @click="dismissNewRegistrations">Dismiss</button>
        </div>
      </div>

      <!-- Stats Cards -->
      <div v-if="activeTab !== 'attention'" class="stats-grid">
        <div
          class="stat-card stat-card--health"
          :class="dashboardHealthClass ? `stat-card--health-${dashboardHealthClass}` : ''"
          role="button"
          tabindex="0"
          :aria-label="`System health: ${dashboardHealthLabel}`"
          @click="openHealth"
          @keydown.enter.prevent="openHealth"
          @keydown.space.prevent="openHealth"
        >
          <div class="stat-card__icon stat-card__icon--health" :class="`stat-card__icon--health-${dashboardHealthClass || 'loading'}`">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M22 12h-4l-3 9L9 3l-3 9H2"/>
            </svg>
          </div>
          <div class="stat-card__content" v-if="dashboardHealthLoaded">
            <div class="health-card-indicators">
              <div class="health-card-row">
                <span class="health-dot" :class="`health-dot--${dashboardHealthStatus === 'ok' ? 'green' : dashboardHealthStatus === 'warning' ? 'amber' : 'red'}`"></span>
                <span class="health-card-label">
                  System
                  <strong class="health-card-status" :class="dashboardHealthClass">{{ dashboardHealthLabel }}</strong>
                  <InfoTip :text="dashboardHealthTip" />
                </span>
              </div>
            </div>
          </div>
          <div class="stat-card__content" v-else>
            <span class="stat-card__label">Checking...</span>
          </div>
        </div>

        <div
          class="stat-card"
          :class="{ 'stat-card--alert': stats.pending_users > 0 }"
          role="button"
          tabindex="0"
          aria-label="Review pending approvals"
          title="View pending approvals"
          @click="openPending"
          @keydown.enter.prevent="openPending"
          @keydown.space.prevent="openPending"
        >
          <div class="stat-card__icon stat-card__icon--pending">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"/>
              <polyline points="12 6 12 12 16 14"/>
            </svg>
          </div>
          <div class="stat-card__content">
            <span class="stat-card__value">{{ stats.pending_users }}</span>
            <span class="stat-card__label">Pending<InfoTip text="Users awaiting admin approval before they can sign in." /></span>
          </div>
          <span v-if="stats.pending_users > 0" class="stat-card__badge">{{ stats.pending_users }}</span>
        </div>

        <div
          class="stat-card"
          role="button"
          tabindex="0"
          aria-label="View locked accounts"
          title="View locked accounts"
          @click="openLockedUsers"
          @keydown.enter.prevent="openLockedUsers"
          @keydown.space.prevent="openLockedUsers"
        >
          <div class="stat-card__icon stat-card__icon--locked">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
              <path d="M7 11V7C7 4.2 9.2 2 12 2C14.8 2 17 4.2 17 7V11"/>
            </svg>
          </div>
          <div class="stat-card__content">
            <span class="stat-card__value">{{ stats.locked_users }}</span>
            <span class="stat-card__label">Locked<InfoTip text="Accounts locked out from too many failed logins or a manual lock. Unlock them from the Users tab." /></span>
          </div>
        </div>

        <div
          class="stat-card"
          role="button"
          tabindex="0"
          aria-label="View active sessions"
          title="View active sessions"
          @click="openActiveLabs"
          @keydown.enter.prevent="openActiveLabs"
          @keydown.space.prevent="openActiveLabs"
        >
          <div class="stat-card__icon stat-card__icon--active">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polygon points="5 3 19 12 5 21 5 3"/>
            </svg>
          </div>
          <div class="stat-card__content">
            <span class="stat-card__value">{{ stats.active_labs }}</span>
            <span class="stat-card__label">Active Exercises<InfoTip text="Lab sessions currently running across all users right now." /></span>
          </div>
        </div>

        <div
          class="stat-card"
          role="button"
          tabindex="0"
          aria-label="View VPN peers"
          title="View VPN peers"
          @click="openVpnPeers"
          @keydown.enter.prevent="openVpnPeers"
          @keydown.space.prevent="openVpnPeers"
        >
          <div class="stat-card__icon stat-card__icon--vpn">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2L3 7V12C3 16.97 7.02 21.45 12 22C16.98 21.45 21 16.97 21 12V7L12 2Z"/>
            </svg>
          </div>
          <div class="stat-card__content">
            <span class="stat-card__value">{{ stats.vpn_registered }}</span>
            <span class="stat-card__label">VPN Peers<InfoTip text="Configured WireGuard peers — students with VPN access to the lab network." /></span>
          </div>
        </div>
      </div>

      <div
        v-if="statsLoaded"
        class="admin-attention"
        :class="{ 'admin-attention--clear': !attentionItems.length }"
        role="status"
      >
        <div class="admin-attention__icon" aria-hidden="true">
          <svg v-if="attentionItems.length" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>
            <line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>
          </svg>
          <svg v-else viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="9"/><path d="m8.5 12.5 2.5 2.5 5-5"/>
          </svg>
        </div>
        <div class="admin-attention__body">
          <strong>
            {{ attentionItems.length ? 'Needs attention' : (dashboardHealthLoaded ? 'You’re all caught up' : 'Checking system health') }}
          </strong>
          <p v-if="attentionItems.length">{{ attentionItems.map(item => item.label).join(' · ') }}</p>
          <p v-else-if="!dashboardHealthLoaded">Waiting for the platform health check to finish.</p>
          <p v-else>No pending approvals, locked accounts, or system warnings right now.</p>
        </div>
        <div v-if="attentionItems.length" class="admin-attention__actions">
          <button
            v-for="item in attentionItems"
            :key="item.key"
            type="button"
            class="btn btn--secondary btn--sm"
            @click="item.action"
          >
            {{ item.actionLabel }}
          </button>
        </div>
      </div>

      <div
        v-if="releaseCheck && releaseCheck.status === 'behind'"
        class="release-banner"
        role="status"
        aria-live="polite"
      >
        <div class="release-banner__icon" aria-hidden="true">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 19V5"/><path d="m5 12 7-7 7 7"/>
          </svg>
        </div>
        <div class="release-banner__body">
          <strong>Update available: {{ releaseCheck.latest_tag || releaseCheck.latest }}</strong>
          <p>
            Installed {{ releaseCheck.installed_normalised || releaseCheck.installed }} ·
            latest GitHub version {{ releaseCheck.latest_normalised || releaseCheck.latest }}.
            {{ releaseCheck.release_name || '' }}
          </p>
        </div>
        <div class="release-banner__actions">
          <a
            v-if="releaseCheck.release_url"
            :href="safeHttpUrl(releaseCheck.release_url)"
            target="_blank"
            rel="noopener noreferrer"
            class="btn btn--secondary btn--sm"
          >
            Release notes
          </a>
          <button type="button" class="btn btn--primary btn--sm" @click="openRelease">
            View upgrade path
          </button>
        </div>
      </div>

      <!-- Tab Content -->
      <div class="tab-content">
        <SecurityCenter v-if="activeTab === 'security'" />

        <AdminAttentionPanel
          v-if="activeTab === 'attention'"
          :stats="stats"
          @navigate="selectAdminTab"
        />

        <!-- Users Tab -->
        <div v-if="activeTab === 'users'" class="panel">
          <!-- Create User Form -->
          <div class="panel-section">
            <button @click="showCreateForm = !showCreateForm" class="expand-btn">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" 
                   class="expand-icon" :class="{ 'expand-icon--open': showCreateForm }">
                <polyline points="9 18 15 12 9 6"/>
              </svg>
              Create New User
            </button>

            <transition name="slide">
              <div v-if="showCreateForm" class="create-form">
                <div class="form-grid">
                  <input v-model="newUser.username" placeholder="Username" class="form-input">
                  <input v-model="newUser.email" type="email" placeholder="Email" class="form-input">
                  <input v-model="newUser.first_name" placeholder="First name (optional)" class="form-input" autocomplete="given-name">
                  <input v-model="newUser.last_name" placeholder="Last name (optional)" class="form-input" autocomplete="family-name">
                  <input v-model="newUser.password" type="password" maxlength="128" autocomplete="new-password" placeholder="Password" class="form-input">
                  <select v-model="newUser.age_band" class="form-input" aria-label="Age group">
                    <option value="18_plus">Age 18 or older</option>
                    <option value="16_17">Age 16–17</option>
                    <option value="13_15">Age 13–15</option>
                    <option value="under_13">Age under 13 (institution-managed)</option>
                  </select>
                  <input
                    v-if="newUser.age_band === 'under_13'"
                    v-model="newUser.parental_consent_reference"
                    maxlength="255"
                    placeholder="Parental/guardian consent reference"
                    aria-label="Parental or guardian consent reference"
                    class="form-input"
                  >
                </div>
                <p class="help-text" style="margin: 0.5rem 0 0;">
                  New accounts start private. Under-13 accounts require a recorded
                  parental or guardian consent reference before creation.
                </p>
                <div class="form-actions">
                  <label class="checkbox-label">
                    <input type="checkbox" v-model="newUser.is_approved">
                    <span>Pre-approved</span>
                  </label>
                  <label class="select-label">
                    <span>Role</span>
                    <select v-model="newUser.role" class="form-select form-select--inline">
                      <option value="student">Student</option>
                      <option value="instructor">Instructor</option>
                      <option value="admin">Admin</option>
                    </select>
                  </label>
                  <button @click="createUser" class="btn btn--success">Create User</button>
                </div>
              </div>
            </transition>
          </div>

          <!-- Import / Export Users -->
          <div class="panel-section">
            <button @click="showUserTransfer = !showUserTransfer" class="expand-btn">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
                   class="expand-icon" :class="{ 'expand-icon--open': showUserTransfer }">
                <polyline points="9 18 15 12 9 6"/>
              </svg>
              Import / Export Users
            </button>

            <transition name="slide">
              <div v-if="showUserTransfer" class="create-form">
                <p class="section-desc">
                  Move accounts between SWOCTS Cyber Range installations. Passwords are
                  carried as hashes, so imported users keep their existing password.
                  MFA, trusted devices, VPN keys, sessions, and learning progress are
                  not included. Treat the export file as sensitive.
                </p>

                <div class="user-transfer-grid">
                  <div class="user-transfer-card">
                    <h4 class="section-title">Export accounts</h4>
                    <p class="cell-muted">
                      Download a JSON file you can import on another installation.
                    </p>
                    <label class="checkbox-label">
                      <input type="checkbox" v-model="userExportIncludeAvatars">
                      <span>Include profile avatars (larger file)</span>
                    </label>
                    <label class="filter-field">
                      <span class="filter-field__label">Reason for export (required)</span>
                      <input
                        v-model="userExportReason"
                        class="form-input"
                        maxlength="500"
                        placeholder="e.g. migrating accounts to a new server"
                      >
                    </label>
                    <button
                      class="btn btn--secondary btn--sm"
                      :disabled="userExporting || userExportReason.trim().length < 5"
                      @click="exportUsers"
                    >
                      {{ userExporting ? 'Preparing...' : 'Download users JSON' }}
                    </button>
                    <p class="cell-muted">
                      The reason is written to the audit log with the export.
                    </p>
                  </div>

                  <div class="user-transfer-card">
                    <h4 class="section-title">Import accounts</h4>
                    <p class="cell-muted">
                      Select a file exported from this or another installation.
                      Preview first to see what would change.
                    </p>
                    <input
                      type="file"
                      accept=".json,application/json"
                      class="form-input"
                      @change="onUserImportFile"
                    >
                    <p v-if="userImportFileName" class="cell-muted file-name">
                      Selected: {{ userImportFileName }}
                    </p>
                    <label class="checkbox-label">
                      <input type="checkbox" v-model="userImportUpdate">
                      <span>Update existing usernames instead of skipping them</span>
                    </label>
                    <div class="form-actions">
                      <button
                        class="btn btn--secondary btn--sm"
                        :disabled="!userImportFile || userImportBusy"
                        @click="previewUserImport"
                      >
                        {{ userImportBusy && userImportDryRun ? 'Checking...' : 'Preview' }}
                      </button>
                      <button
                        class="btn btn--success btn--sm"
                        :disabled="!userImportFile || userImportBusy"
                        @click="importUsers"
                      >
                        {{ userImportBusy && !userImportDryRun ? 'Importing...' : 'Import' }}
                      </button>
                    </div>
                    <div v-if="userImportResult" class="user-import-result">
                      <strong>
                        {{ userImportResult.dry_run ? 'Preview' : 'Import complete' }}:
                      </strong>
                      {{ userImportResult.created }} created,
                      {{ userImportResult.updated }} updated,
                      {{ userImportResult.skipped }} skipped,
                      {{ userImportResult.errors }} error(s).
                      <ul v-if="userImportResult.warnings && userImportResult.warnings.length">
                        <li v-for="(warning, index) in userImportResult.warnings" :key="index">
                          {{ warning }}
                        </li>
                      </ul>
                      <p v-if="userImportResult.warnings_truncated" class="cell-muted">
                        More warnings were not shown.
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </transition>
          </div>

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
                    <button @click="openUserDetailsModal(user.id)" class="action-btn action-btn--view" title="View Details" aria-label="View details">
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M1 12S5 4 12 4S23 12 23 12S19 20 12 20S1 12 1 12Z"/>
                        <circle cx="12" cy="12" r="3"/>
                      </svg>
                    </button>
                    <button v-if="user.is_locked" @click="unlockUser(user.id)" class="action-btn action-btn--unlock" title="Unlock" aria-label="Unlock account">
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                        <path d="M7 11V7C7 4.2 9.2 2 12 2C13.5 2 14.8 2.6 15.8 3.6"/>
                      </svg>
                    </button>
                    <button v-if="!user.is_approved" @click="approveUser(user.id)" class="action-btn action-btn--approve" title="Approve" aria-label="Approve account">
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <polyline points="20 6 9 17 4 12"/>
                      </svg>
                    </button>
                    <button @click="openEditUserModal(user)" class="action-btn action-btn--reset" title="Edit User" aria-label="Edit user">
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M21 2L19 4M19 4L15.5 7.5L16.5 8.5L20 5L19 4Z"/>
                        <path d="M11 6C7.7 6 5 8.7 5 12S7.7 18 11 18C12.7 18 14.2 17.3 15.2 16.2"/>
                        <path d="M13.5 9.5L15 8"/>
                      </svg>
                    </button>
                    <button
                      @click="toggleUserActive(user)"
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
                    <button @click="deleteUser(user.id)" class="action-btn action-btn--delete" title="Delete" aria-label="Delete account">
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
        </div>

        <!-- Pending Tab -->
        <AdminPendingTab
          v-if="activeTab === 'pending'"
          :users="pendingUsers"
          @approve="approveUser"
          @reject="deleteUser"
        />

        <!-- Exercises Tab (consolidated Labs + Curriculum) -->
        <div v-if="activeTab === 'exercises'" class="panel">
          <div class="panel-header">
            <h2 class="panel-title">Exercises</h2>
            <div style="display: flex; gap: 0.5rem;">
              <button @click="openDiskManagement" class="btn btn--secondary btn--sm" title="Manage Docker images and build cache">
                Disk Management
              </button>
              <button @click="scanLabs" :disabled="scanningLabs" class="btn btn--secondary btn--sm">
                {{ scanningLabs ? 'Scanning...' : 'Scan for Exercises' }}
              </button>
              <button @click="openImportExercise" class="btn btn--secondary btn--sm">
                Import Exercise
              </button>
              <button @click="openCreateLabModal" class="btn btn--success btn--sm">+ Create Exercise</button>
            </div>
          </div>

          <div v-if="niceCoverage" class="nice-coverage">
            <div class="nice-coverage__head">
              <div>
                <strong>NICE coverage</strong>
                <span class="nice-coverage__meta">
                  {{ niceCoverage.mapped_labs }}/{{ niceCoverage.total_labs }} mapped ·
                  {{ niceCoverage.provisional }} provisional ·
                  {{ niceCoverage.reviewed }} reviewed
                </span>
              </div>
              <button
                class="btn btn--secondary btn--sm"
                :disabled="niceCoverageBusy"
                @click="seedNiceMappings"
              >
                {{ niceCoverageBusy ? 'Seeding...' : 'Seed provisional mappings' }}
              </button>
            </div>
            <p v-if="niceCoverageError" class="nice-coverage__error">{{ niceCoverageError }}</p>
            <div v-if="niceCoverage.review_queue?.length" class="nice-coverage__queue">
              <div class="nice-coverage__queue-title">Provisional review queue</div>
              <div
                v-for="item in niceCoverage.review_queue.slice(0, 8)"
                :key="item.lab_id"
                class="nice-coverage__row"
              >
                <div class="nice-coverage__lab">
                  <span>{{ item.name }}</span>
                  <small>
                    {{ item.category || 'Uncategorised' }} ·
                    {{ item.source || 'unmapped' }}<span v-if="item.confidence"> · {{ item.confidence }}</span>
                  </small>
                </div>
                <button
                  class="btn btn--secondary btn--sm"
                  @click="reviewNiceLab(item)"
                >
                  Open
                </button>
                <button
                  class="btn btn--secondary btn--sm"
                  :disabled="niceReviewBusy === item.lab_id"
                  @click="markNiceReviewed(item)"
                >
                  {{ niceReviewBusy === item.lab_id ? 'Saving...' : 'Mark reviewed' }}
                </button>
              </div>
              <div v-if="niceCoverage.review_queue.length > 8" class="nice-coverage__more">
                +{{ niceCoverage.review_queue.length - 8 }} more provisional labs
              </div>
            </div>
            <div v-else class="nice-coverage__empty">No provisional labs in the review queue.</div>
          </div>

          <!-- Scan Warnings -->
          <div v-if="scanWarnings.length" class="scan-warnings">
            <div class="scan-warnings__header">
              <span>Scan Warnings ({{ scanWarnings.length }})</span>
              <button
                type="button"
                class="scan-warnings__dismiss"
                aria-label="Dismiss scan warnings"
                title="Dismiss scan warnings"
                @click="scanWarnings = []"
              >&times;</button>
            </div>
            <ul class="scan-warnings__list">
              <li v-for="(w, i) in scanWarnings" :key="i">{{ w }}</li>
            </ul>
          </div>

          <div class="catalog-layout">
            <!-- LEFT: Topic Sidebar -->
            <aside class="topic-sidebar">
              <div class="sidebar-title">Topics</div>
              <button class="topic-item" :class="{ 'topic-item--active': !selectedTrack && exercisesView === 'manage' }" @click="selectedTrack = null; exercisesView = 'manage'">
                <span class="topic-item__name">All Exercises</span>
                <span class="topic-item__count">{{ labs.length }}</span>
              </button>
              <button
                v-for="track in adminTrackSummaries"
                :key="track.slug"
                class="topic-item"
                :class="{ 'topic-item--active': selectedTrack === track.slug && exercisesView === 'manage' }"
                @click="selectedTrack = track.slug; exercisesView = 'manage'"
              >
                <span class="topic-item__dot" :style="{ background: track.color }"></span>
                <span class="topic-item__name">{{ track.name }}</span>
                <span class="topic-item__count">{{ track.lab_count }}</span>
              </button>

              <div class="sidebar-divider"></div>
              <div class="sidebar-title">Status</div>
              <button class="topic-item" :class="{ 'topic-item--active': activeLabStatus === 'all' && exercisesView === 'manage' }" @click="activeLabStatus = 'all'; exercisesView = 'manage'">
                <span class="topic-item__name">All</span>
                <span class="topic-item__count">{{ labs.length }}</span>
              </button>
              <button class="topic-item" :class="{ 'topic-item--active': activeLabStatus === 'enabled' && exercisesView === 'manage' }" @click="activeLabStatus = 'enabled'; exercisesView = 'manage'">
                <span class="topic-item__dot" style="background: var(--success);"></span>
                <span class="topic-item__name">Enabled</span>
                <span class="topic-item__count">{{ enabledLabsCount }}</span>
              </button>
              <button class="topic-item" :class="{ 'topic-item--active': activeLabStatus === 'disabled' && exercisesView === 'manage' }" @click="activeLabStatus = 'disabled'; exercisesView = 'manage'">
                <span class="topic-item__dot" style="background: var(--text-muted);"></span>
                <span class="topic-item__name">Disabled</span>
                <span class="topic-item__count">{{ disabledLabsCount }}</span>
              </button>

              <div class="sidebar-divider"></div>
              <div class="sidebar-title">Management</div>
              <button class="topic-item" :class="{ 'topic-item--active': exercisesView === 'tracks' }" @click="exercisesView = 'tracks'">
                <span class="topic-item__name">Tracks &amp; Levels</span>
              </button>
              <button class="topic-item" :class="{ 'topic-item--active': exercisesView === 'workbook' }" @click="exercisesView = 'workbook'; loadWorkbookChapters()">
                <span class="topic-item__name">Workbook</span>
              </button>
            </aside>

            <!-- RIGHT: Main Content -->
            <div class="labs-panel">

              <!-- Manage Exercises View -->
              <template v-if="exercisesView === 'manage'">
                <div class="filter-bar">
                  <input v-model="labSearch" type="text" placeholder="Search exercises..." class="search-input" />
                  <select v-model="difficultyFilter" class="filter-select" aria-label="Filter exercises by difficulty">
                    <option value="">All difficulties</option>
                    <option value="beginner">Beginner</option>
                    <option value="intermediate">Intermediate</option>
                    <option value="advanced">Advanced</option>
                  </select>
                  <select v-model="labInstructorFilter" class="filter-select" aria-label="Filter exercises by instructor">
                    <option value="">All Instructors</option>
                    <option v-for="[id, name] in labCreators" :key="id" :value="id">{{ name }}</option>
                  </select>
                  <select v-model="labVisibilityFilter" class="filter-select" aria-label="Filter exercises by visibility">
                    <option value="">All Visibility</option>
                    <option value="public">Public</option>
                    <option value="course">Course</option>
                    <option value="draft">Draft</option>
                    <option value="pending_public">Pending Review</option>
                  </select>
                </div>

                <div class="results-count">
                  {{ adminFilteredLabs.length }} exercise{{ adminFilteredLabs.length !== 1 ? 's' : '' }}
                  <span v-if="selectedTrack"> in {{ adminTrackSummaries.find(t => t.slug === selectedTrack)?.name }}</span>
                  <span v-if="activeLabStatus !== 'all'"> &mdash; {{ activeLabStatus }}</span>
                </div>

                <div class="table-wrapper">
                  <table class="data-table">
                    <thead>
                      <tr>
                        <th scope="col">Exercise</th>
                        <th scope="col">Track / Level</th>
                        <th scope="col">Difficulty</th>
                        <th scope="col">Duration</th>
                        <th scope="col">Visibility</th>
                        <th scope="col">Review</th>
                        <th scope="col">Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-if="adminFilteredLabs.length === 0">
                        <td colspan="7" class="empty-row">No exercises match your filters</td>
                      </tr>
                      <template v-for="lab in paginatedAdminLabs" :key="lab.id">
                      <tr :class="{ 'row--inactive': !lab.is_active }">
                        <td>
                          <div class="lab-name">
                            {{ lab.name }}
                          </div>
                        </td>
                        <td>
                          <span class="track-badge" :style="{ background: (adminTrackColorMap[lab.track_name] || '#3b82f6') + '1a', color: adminTrackColorMap[lab.track_name] || '#3b82f6' }">
                            {{ lab.track_name || '—' }}
                          </span>
                          <div v-if="lab.level_name" class="lab-desc">{{ lab.level_name }}</div>
                        </td>
                        <td>
                          <span v-if="lab.difficulty" :class="['difficulty-badge', 'difficulty-' + lab.difficulty]">{{ lab.difficulty }}</span>
                          <span v-else class="lab-desc">&mdash;</span>
                        </td>
                        <td>{{ lab.duration_minutes ? lab.duration_minutes + ' min' : '—' }}</td>
                        <td>
                          <select
                            class="exercise-vis-select"
                            :class="'exercise-vis-select--' + (lab.visibility || 'public')"
                            :value="lab.visibility || 'public'"
                            @change="setLabVisibility(lab, $event.target.value)"
                            @click.stop
                          >
                            <option value="public">Public</option>
                            <option value="course">Course</option>
                            <option value="pending_public">Pending</option>
                            <option value="draft">Draft</option>
                          </select>
                        </td>
                        <td>
                          <span
                            class="review-badge"
                            :class="'review-badge--' + reviewStatusMeta(lab.review_status).class"
                            :title="reviewStatusTitle(lab)"
                          >
                            {{ reviewStatusMeta(lab.review_status).label }}
                          </span>
                        </td>
                        <td>
                          <div class="exercise-actions">
                            <button @click="openLabEditModal(lab)" class="action-btn action-btn--view" title="Edit exercise">
                              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
                            </button>
                            <button
                              @click="runQuickTest(lab)"
                              class="action-btn action-btn--test"
                              :disabled="testerRunning"
                              title="Run exercise tester"
                            >
                              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 3h6v5l3 9H6l3-9V3z"/><path d="M8 3h8"/></svg>
                            </button>
                            <button
                              @click="exportExercise(lab)"
                              class="action-btn action-btn--view"
                              title="Export exercise as a reusable ZIP"
                            >
                              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
                            </button>
                            <button
                              @click="deleteLabImages(lab)"
                              class="action-btn action-btn--cache"
                              :disabled="deletingLabImages[lab.id]"
                              title="Delete cached Docker images"
                            >
                              <svg v-if="deletingLabImages[lab.id]" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="spin"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg>
                              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
                            </button>
                            <button
                              @click="toggleLab(lab.id)"
                              :class="['action-btn', lab.is_active ? 'action-btn--delete' : 'action-btn--available']"
                              :title="lab.is_active ? 'Disable' : 'Enable'"
                            >
                              <svg v-if="lab.is_active" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"/><line x1="1" y1="1" x2="23" y2="23"/></svg>
                              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
                            </button>
                          </div>
                        </td>
                      </tr>
                      <!-- Inline tester row -->
                      <tr v-if="quickTestSlug === lab.slug" class="quick-test-row">
                        <td colspan="6" style="padding: 0;">
                          <div class="diagnostics-terminal" style="margin: 0; border-radius: 0;">
                            <div class="diagnostics-terminal-header">
                              <span class="diagnostics-terminal-dot" :class="{ 'diagnostics-terminal-dot--active': testerRunning }"></span>
                              <span class="diagnostics-terminal-label">Testing: {{ lab.name }}</span>
                              <template v-if="testerRunning && testerProgress.total > 0">
                                <span class="tester-progress-text">{{ testerProgress.current }}/{{ testerProgress.total }}</span>
                              </template>
                              <span style="flex:1"></span>
                              <button v-if="testerRunning" class="btn btn--xs btn--danger" @click="cancelExerciseTest" :disabled="testerCancelling" style="font-size:0.625rem;padding:0.125rem 0.4rem;">
                                {{ testerCancelling ? 'Cancelling...' : 'Cancel' }}
                              </button>
                              <button v-else class="btn btn--xs btn--secondary" @click="quickTestSlug = null" style="font-size:0.625rem;padding:0.125rem 0.4rem;">Close</button>
                            </div>
                            <div ref="quickTestTerminalRef" class="diagnostics-terminal-body" style="max-height: 300px;">
                              <template v-for="(section, sIdx) in testerSections" :key="section.test_key">
                                <div class="diagnostics-section-header">-- {{ section.name }} --</div>
                                <div v-for="(line, lIdx) in section.lines" :key="sIdx + '-' + lIdx" class="diagnostics-line">
                                  <span class="diagnostics-line-time">{{ line.timestamp }}</span>
                                  <span class="diagnostics-line-level" :class="'diagnostics-level--' + line.level">
                                    [{{ line.level === 'ok' ? 'PASS' : line.level === 'error' ? 'FAIL' : line.level === 'warning' ? 'WARN' : 'INFO' }}]
                                  </span>
                                  <span class="diagnostics-line-msg">{{ line.message }}</span>
                                </div>
                              </template>
                              <div v-if="testerRunning" class="diagnostics-cursor">_</div>
                            </div>
                          </div>
                        </td>
                      </tr>
                      </template>
                    </tbody>
                  </table>
                  <div v-if="labTotalPages > 1" class="pagination" style="display: flex; gap: 0.5rem; margin-top: 1rem; justify-content: center; align-items: center;">
                    <button @click="labPage = labPage - 1" :disabled="labPage <= 1" class="btn btn--secondary btn--sm">Prev</button>
                    <span style="padding: 0.4rem 0.75rem; color: var(--text-secondary);">Page {{ labPage }} of {{ labTotalPages }}</span>
                    <button @click="labPage = labPage + 1" :disabled="labPage >= labTotalPages" class="btn btn--secondary btn--sm">Next</button>
                  </div>
                </div>
              </template>

              <!-- Tracks & Levels View -->
              <div v-else-if="exercisesView === 'tracks'" class="sub-tab-content">
                <div class="panel-header">
                  <h2 class="panel-title">Curriculum Management</h2>
                  <button @click="showCreateTrackModal = true" class="btn btn--success btn--sm">+ Create Track</button>
                </div>

                <div v-if="curriculumLoading" class="empty-state">Loading curriculum...</div>
                <div v-else-if="curriculumTracks.length === 0" class="empty-state">
                  No tracks yet. Click "+ Create Track" to get started.
                </div>
                <div v-else class="curriculum-list">
                  <div v-for="track in curriculumTracks" :key="track.id" class="lab-category-section">
                    <button @click="toggleCurriculumTrack(track.id)" class="lab-category-header">
                      <span class="lab-category-name">
                        <div class="exercise-status-dot" :class="track.is_active ? 'exercise-status-dot--active' : 'exercise-status-dot--inactive'"></div>
                        <span class="lab-track-name">{{ track.name }}</span>
                        <span v-if="!track.is_active" class="exercise-badge exercise-badge--creator">Inactive</span>
                      </span>
                      <span class="lab-category-count">({{ track.level_count }} levels, {{ track.lab_count }} exercises)</span>
                      <span class="lab-category-toggle">{{ expandedCurriculumTracks[track.id] ? 'âˆ’' : '+' }}</span>
                    </button>

                    <div v-if="expandedCurriculumTracks[track.id]">
                      <div class="curriculum-track-actions" style="display: flex; gap: 0.5rem; padding: 0.5rem 0.75rem;">
                        <button @click="editTrack(track)" class="exercise-action-btn" title="Edit track">Edit Track</button>
                        <button @click="deleteTrack(track)" class="exercise-action-btn exercise-action-btn--danger" title="Delete track">Delete</button>
                        <button @click="openCreateLevelModal(track)" class="exercise-action-btn exercise-action-btn--success" title="Add level">+ Add Level</button>
                      </div>

                      <div v-if="track.levels && track.levels.length > 0" class="exercise-list" style="margin: 0 0.5rem 0.5rem;">
                        <div v-for="level in track.levels" :key="level.id" class="exercise-item">
                          <div class="exercise-status-dot exercise-status-dot--active"></div>
                          <span class="exercise-name">Level {{ level.level_number }}: {{ level.name }}</span>
                          <span class="exercise-badge exercise-badge--difficulty">{{ level.lab_count }} exercises</span>
                          <span v-if="level.description" class="exercise-badge exercise-badge--creator">{{ level.description }}</span>
                          <div class="exercise-actions">
                            <button @click="editLevel(level)" class="exercise-action-btn" title="Edit level">Edit</button>
                            <button @click="deleteLevel(level)" class="exercise-action-btn exercise-action-btn--danger" :disabled="level.lab_count > 0" title="Delete level">Delete</button>
                          </div>
                        </div>
                      </div>
                      <p v-else class="empty-state" style="padding: 0.5rem;">No levels in this track.</p>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Workbook View -->
              <div v-else-if="exercisesView === 'workbook'" class="sub-tab-content">
                <div class="panel-header">
                  <h2 class="panel-title">Workbook Management</h2>
                  <div style="display: flex; gap: 0.5rem;">
                    <button @click="triggerWorkbookBuild" :disabled="workbookBuilding" class="btn btn--secondary btn--sm">
                      {{ workbookBuilding ? 'Building...' : 'Rebuild Wiki' }}
                    </button>
                  </div>
                </div>

                <!-- Upload Section -->
                <div class="workbook-upload-section" style="margin-bottom: 1.5rem;">
                  <h3 style="margin-bottom: 0.75rem; font-size: 0.95rem; font-weight: 600;">Upload Chapter Files</h3>
                  <div class="workbook-upload-form" style="display: flex; flex-wrap: wrap; gap: 0.75rem; align-items: flex-end;">
                    <div style="flex: 1; min-width: 200px;">
                      <label style="display: block; font-size: 0.8rem; margin-bottom: 0.25rem; opacity: 0.7;">Chapter Directory</label>
                      <input aria-label="Chapter Directory" v-model="workbookUploadDir" type="text" placeholder="e.g. CH_COURSE01_Weekly_Challenges" class="form-input" style="width: 100%;" />
                    </div>
                    <div style="flex: 1; min-width: 200px;">
                      <label style="display: block; font-size: 0.8rem; margin-bottom: 0.25rem; opacity: 0.7;">Nav Section</label>
                      <input aria-label="Nav Section" v-model="workbookUploadSection" type="text" placeholder="e.g. Course Weekly Challenges" class="form-input" style="width: 100%;" />
                    </div>
                    <div style="min-width: 180px;">
                      <label style="display: block; font-size: 0.8rem; margin-bottom: 0.25rem; opacity: 0.7;">ZIP of .md files</label>
                      <input aria-label="ZIP of .md files" ref="workbookFileInput" type="file" accept=".zip" @change="handleWorkbookFileSelect" style="font-size: 0.85rem;" />
                    </div>
                    <button @click="uploadWorkbook" :disabled="workbookUploading || !workbookFile || !workbookUploadDir" class="btn btn--success btn--sm">
                      {{ workbookUploading ? 'Uploading...' : 'Upload & Build' }}
                    </button>
                  </div>
                  <p style="font-size: 0.78rem; opacity: 0.6; margin-top: 0.5rem;">
                    Upload a ZIP containing numbered markdown files (e.g. 00_Introduction.md, 01_Network_Discovery.md).
                    The wiki will auto-rebuild after upload.
                  </p>
                </div>

                <!-- Upload Result -->
                <div v-if="workbookUploadResult" class="workbook-result" style="margin-bottom: 1rem; padding: 0.75rem; border-radius: 6px; font-size: 0.85rem;"
                     :style="{ background: workbookUploadResult.build?.success !== false ? 'var(--success-bg, rgba(46,160,67,0.1))' : 'var(--error-bg, rgba(248,81,73,0.1))' }">
                  <div v-if="workbookUploadResult.files_extracted">
                    <strong>Extracted {{ workbookUploadResult.files_extracted.length }} files</strong> to {{ workbookUploadResult.chapter_dir }}/
                  </div>
                  <div v-if="workbookUploadResult.nav_updated">
                    Nav updated: {{ workbookUploadResult.nav_updated.chapter_label }} ({{ workbookUploadResult.nav_updated.pages }} pages)
                  </div>
                  <div v-if="workbookUploadResult.build">
                    Build: {{ workbookUploadResult.build.success ? 'Success' : 'Failed' }}
                    ({{ workbookUploadResult.build.duration_seconds }}s)
                  </div>
                  <div v-if="workbookUploadResult.warnings?.length">
                    <span style="color: var(--warning-color, #d29922);">Warnings: {{ workbookUploadResult.warnings.join(', ') }}</span>
                  </div>
                </div>

                <!-- Build Result -->
                <div v-if="workbookBuildResult && !workbookUploadResult" class="workbook-result" style="margin-bottom: 1rem; padding: 0.75rem; border-radius: 6px; font-size: 0.85rem;"
                     :style="{ background: workbookBuildResult.success ? 'var(--success-bg, rgba(46,160,67,0.1))' : 'var(--error-bg, rgba(248,81,73,0.1))' }">
                  Wiki build {{ workbookBuildResult.success ? 'succeeded' : 'failed' }} ({{ workbookBuildResult.duration_seconds }}s)
                  <div v-if="!workbookBuildResult.success" style="margin-top: 0.25rem; white-space: pre-wrap; font-family: monospace; font-size: 0.8rem;">{{ workbookBuildResult.output }}</div>
                </div>

                <!-- Chapters List -->
                <div v-if="workbookChaptersLoading" class="empty-state">Loading chapters...</div>
                <div v-else-if="workbookChapters.length === 0" class="empty-state">
                  No workbook chapters found. Upload a ZIP to get started.
                </div>
                <div v-else>
                  <h3 style="margin-bottom: 0.5rem; font-size: 0.95rem; font-weight: 600;">Chapters ({{ workbookChapters.length }})</h3>
                  <div class="workbook-chapters-list">
                    <div v-for="ch in workbookChapters" :key="ch.directory" class="lab-row" style="display: flex; justify-content: space-between; align-items: center; padding: 0.5rem 0.75rem;">
                      <div>
                        <strong style="font-size: 0.9rem;">{{ ch.label }}</strong>
                        <span style="font-size: 0.8rem; opacity: 0.6; margin-left: 0.5rem;">{{ ch.directory }}/</span>
                        <span style="font-size: 0.8rem; opacity: 0.5; margin-left: 0.5rem;">{{ ch.page_count }} pages</span>
                      </div>
                      <div style="display: flex; gap: 0.25rem;">
                        <button @click="toggleChapterExpand(ch.directory)" class="btn btn--secondary btn--sm" style="font-size: 0.75rem; padding: 0.15rem 0.4rem;">
                          {{ expandedChapter === ch.directory ? 'Hide' : 'Files' }}
                        </button>
                        <button @click="deleteWorkbookChapter(ch.directory)" class="btn btn--sm" style="font-size: 0.75rem; padding: 0.15rem 0.4rem; background: var(--danger-color, #da3633); color: white;">
                          Delete
                        </button>
                      </div>
                    </div>
                    <!-- Expanded file list -->
                    <template v-if="expandedChapter">
                      <div v-for="ch in workbookChapters.filter(c => c.directory === expandedChapter)" :key="'files-' + ch.directory"
                           style="padding: 0.5rem 1rem; font-size: 0.8rem; opacity: 0.7; border-top: 1px solid rgba(128,128,128,0.15);">
                        <div v-for="f in ch.files" :key="f" style="padding: 0.15rem 0;">{{ f }}</div>
                      </div>
                    </template>
                  </div>
                </div>
              </div>

            </div><!-- end .labs-panel -->
          </div><!-- end .catalog-layout -->
        </div>

        <!-- Release 6 competency coverage -->
        <div v-if="activeTab === 'quality'" class="panel">
          <div class="panel-header">
            <h2 class="panel-title">Curriculum quality</h2>
            <div class="panel-actions">
              <button @click="fetchCompetencyCoverage" class="btn btn--secondary" :disabled="competencyCoverageLoading">
                {{ competencyCoverageLoading ? 'Refreshing...' : 'Refresh' }}
              </button>
            </div>
          </div>
          <p class="section-desc">
            Release 6 requires a subject-matter-reviewed contract for every lab.
            This is the current coverage from
            <code>competency-contracts.yaml</code>; it is not a learner score.
          </p>
          <div v-if="competencyCoverageLoading" class="empty-state">Loading coverage...</div>
          <div v-else-if="competencyCoverageError" class="empty-state" role="alert">{{ competencyCoverageError }}</div>
          <template v-else-if="competencyCoverage">
            <div class="capacity-grid">
              <div class="capacity-stat">
                <span>Contracts</span>
                <strong>{{ competencyCoverage.total }}</strong>
                <small>one per lab</small>
              </div>
              <div class="capacity-stat">
                <span>Reviewed</span>
                <strong>{{ competencyCoverage.reviewed }}</strong>
                <small>subject-matter sign-off</small>
              </div>
              <div class="capacity-stat">
                <span>Awaiting review</span>
                <strong>{{ competencyCoverage.pending }}</strong>
                <small>baseline-derived</small>
              </div>
              <div class="capacity-stat">
                <span>Coverage</span>
                <strong>{{ competencyCoverage.coverage_percent }}%</strong>
                <small>{{ competencyCoverage.rubrics }} versioned rubrics</small>
              </div>
            </div>
            <div class="table-wrapper">
              <table class="data-table">
                <caption class="visually-hidden">Competency contract coverage by track</caption>
                <thead>
                  <tr>
                    <th scope="col">Track</th>
                    <th scope="col">Total</th>
                    <th scope="col">Reviewed</th>
                    <th scope="col">Awaiting</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="track in competencyCoverage.tracks" :key="track.track">
                    <td>{{ track.track }}</td>
                    <td>{{ track.total }}</td>
                    <td>{{ track.reviewed }}</td>
                    <td>{{ track.pending }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
            <h3 class="settings-group__title">Next up</h3>
            <p class="section-desc">
              First 25 baseline-derived contracts. Review packets are in
              <code>docs/reviews/competency/</code>.
            </p>
            <ul class="quality-next-list">
              <li v-for="lab in competencyCoverage.pending_labs" :key="lab.slug">
                <code>{{ lab.slug }}</code> — {{ lab.track }} / {{ lab.difficulty || 'unknown' }}
              </li>
            </ul>
          </template>
        </div>

        <!-- Live activity tab (consolidated Sessions + VPN + Activity) -->
        <div v-if="activeTab === 'monitoring'" class="panel">
          <div class="panel-header">
            <h2 class="panel-title">Live activity</h2>
          </div>
          <div class="sub-tabs">
            <button @click="monitoringSubTab = 'sessions'" :class="['sub-tab', { active: monitoringSubTab === 'sessions' }]">Sessions</button>
            <button @click="monitoringSubTab = 'vpn'" :class="['sub-tab', { active: monitoringSubTab === 'vpn' }]">VPN Peers</button>
            <button @click="monitoringSubTab = 'activity'" :class="['sub-tab', { active: monitoringSubTab === 'activity' }]">Activity Log</button>
          </div>

          <!-- Sessions sub-tab -->
          <div v-if="monitoringSubTab === 'sessions'" class="sub-tab-content">
            <div class="panel-header">
              <h2 class="panel-title">Active Sessions ({{ sessionsHealth.total_sessions || 0 }})</h2>
              <div class="panel-actions">
                <button @click="refreshSessionsHealth" class="btn btn--secondary" :disabled="loadingHealth">
                  <svg v-if="loadingHealth" class="spinner-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <circle cx="12" cy="12" r="10"/>
                  </svg>
                  {{ loadingHealth ? 'Refreshing...' : 'Refresh' }}
                </button>
                <button @click="showLaunchAsModal = true" class="btn btn--outline impersonate-btn">
                  Launch As Student
                </button>
                <button @click="terminateAll" class="btn btn--danger" :disabled="!sessionsHealth.sessions?.length">
                  Terminate All
                </button>
              </div>
            </div>

            <div v-if="!sessionsHealth.sessions || sessionsHealth.sessions.length === 0" class="empty-state">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="empty-icon">
                <circle cx="12" cy="12" r="10"/>
                <line x1="12" y1="8" x2="12" y2="12"/>
                <line x1="12" y1="16" x2="12.01" y2="16"/>
              </svg>
              <p>No active sessions</p>
            </div>

            <div v-else class="sessions-health-grid">
              <div 
                v-for="session in sessionsHealth.sessions" 
                :key="session.session_id" 
                class="session-health-card"
                :class="{ 'session-health-card--warning': session.time_remaining_seconds < 900, 'session-health-card--stale': session.is_stale, 'session-health-card--diagnostic': session.is_diagnostic }"
              >
                <div class="session-health-header">
                  <div class="session-user-info">
                    <span class="session-username"><PrivacyText :value="session.username" fallback="Deleted user" /></span>
                    <span v-if="session.impersonated_by" class="admin-session-tag">Admin (<PrivacyText :value="session.impersonated_by.admin_username" />)</span>
                    <span v-if="session.is_diagnostic" class="diagnostic-tag">Diagnostics</span>
                    <span class="session-lab">{{ session.lab_name }}</span>
                  </div>
                  <div class="session-time" :class="{ 'session-time--warning': session.time_remaining_seconds < 900 }">
                    {{ formatTimeRemaining(session.time_remaining_seconds) }}
                  </div>
                </div>
                
                <div class="session-connectivity-status">
                  <div class="session-vpn-status">
                    <span class="vpn-status-label">VPN:</span>
                    <span v-if="!session.vpn?.has_config" class="vpn-badge vpn-badge--none">No Config</span>
                    <span v-else-if="session.vpn?.connected" class="vpn-badge vpn-badge--connected">
                      Connected
                      <span v-if="session.vpn.last_handshake" class="vpn-handshake">({{ session.vpn.last_handshake }})</span>
                    </span>
                    <span v-else-if="session.vpn?.registered" class="vpn-badge vpn-badge--disconnected">
                      Disconnected
                      <span v-if="session.vpn.last_handshake" class="vpn-handshake">({{ session.vpn.last_handshake }})</span>
                    </span>
                    <span v-else class="vpn-badge vpn-badge--unregistered">Not Registered</span>
                  </div>
                  <div class="session-rangebox-status">
                    <span class="vpn-status-label">RangeBox:</span>
                    <span
                      v-if="session.rangebox?.status === 'running'"
                      class="vpn-badge vpn-badge--connected"
                    >
                      Active
                      <span v-if="session.rangebox?.mode === 'standalone'" class="vpn-handshake">(standalone)</span>
                    </span>
                    <span v-else-if="session.rangebox?.enabled" class="vpn-badge vpn-badge--disconnected">Stopped</span>
                    <span v-else class="vpn-badge vpn-badge--none">None</span>
                  </div>
                </div>

                <div class="session-network">
                  <span class="network-label">Network:</span>
                  <span class="network-value">{{ session.network_subnet }}</span>
                </div>

                <div v-if="session.is_stale" class="stale-warning">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="stale-warning-icon">
                    <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>
                    <line x1="12" y1="9" x2="12" y2="13"/>
                    <line x1="12" y1="17" x2="12.01" y2="17"/>
                  </svg>
                  <span>Stale session — DB shows running but no containers exist</span>
                </div>

                <div class="containers-section">
                  <h4 class="containers-title">Containers</h4>
                  <div v-if="session.containers && session.containers.length > 0" class="containers-list">
                    <div v-for="container in session.containers" :key="container.name" class="container-row">
                      <span class="container-name">{{ container.name }}</span>
                      <span v-if="container.ip" class="container-ip">{{ container.ip }}</span>
                      <span class="container-status" :class="`container-status--${container.status}`">
                        {{ container.status }}
                      </span>
                      <span v-if="container.health !== 'none'" class="container-health" :class="`container-health--${container.health}`">
                        {{ container.health }}
                      </span>
                      <span v-if="container.ports && container.ports.length > 0" class="container-ports">
                        Port{{ container.ports.length > 1 ? 's' : '' }}: {{ container.ports.join(', ') }}
                      </span>
                      <span class="container-resources">
                        CPU: {{ container.cpu_percent }}% | RAM: {{ container.memory_mb }}MB
                      </span>
                    </div>
                  </div>
                  <div v-else class="no-containers">
                    No containers found
                  </div>
                </div>

                <div class="session-actions">
                  <button @click="viewSessionLogs(session.session_id)" class="btn btn--secondary btn--sm">Logs</button>
                  <button @click="impersonateSession(session.session_id, session.username)" class="btn btn--outline btn--sm impersonate-btn" title="Connect your RangeBox to this student's lab network">
                    {{ impersonatingSessionId === session.session_id ? 'Connected' : 'Impersonate' }}
                  </button>
                  <button v-if="session.is_stale" @click="resetStaleSession(session.session_id, session.username)" class="btn btn--warning btn--sm">
                    Reset Stale
                  </button>
                  <button v-if="session.vpn && !session.vpn.connected && session.vpn.has_config" @click="resyncSessionVpn(session.session_id, session.username)" class="btn btn--primary btn--sm">
                    Re-sync VPN
                  </button>
                  <button @click="terminateSession(session.session_id)" class="btn btn--danger btn--sm">
                    Force Stop
                  </button>
                </div>
              </div>
            </div>

            <!-- Container Logs Modal -->
            <div v-if="viewingLogsSessionId" class="modal-overlay" v-modal-dialog="closeSessionLogs" @click.self="closeSessionLogs">
              <div class="modal" style="max-width: 900px; max-height: 80vh; overflow: auto;">
                <div class="modal-header">
                  <h3 class="modal-title">Container Logs — Session #{{ viewingLogsSessionId }}</h3>
                  <button @click="closeSessionLogs" class="modal-close">&times;</button>
                </div>
                <div v-if="sessionLogsLoading" class="empty-state">Loading logs...</div>
                <div v-else>
                  <div v-for="(info, name) in sessionLogs" :key="name" style="margin-bottom: 1.5rem;">
                    <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem;">
                      <span style="font-weight: 600; color: var(--text-primary);">{{ name }}</span>
                      <span class="status-badge" :class="`status-badge--${info.status}`">{{ info.status }}</span>
                    </div>
                    <pre style="background: var(--bg-primary); border: 1px solid var(--border-color); border-radius: 6px; padding: 0.75rem; font-size: 0.75rem; color: var(--text-secondary); overflow-x: auto; max-height: 300px; white-space: pre-wrap; word-break: break-all;">{{ info.logs }}</pre>
                  </div>
                </div>
              </div>
            </div>

            <div class="session-history">
              <div class="history-header">
                <h3 class="section-title">Recent History</h3>
                <button @click="clearSessionHistory" class="btn btn--secondary btn--sm" :disabled="!sessionHistory.length">
                  Clear History
                </button>
              </div>
              <div class="vpn-filter-bar">
                <div class="vpn-filter-presets">
                  <button
                    v-for="preset in [
                      { key: '1h', label: '1h' },
                      { key: '6h', label: '6h' },
                      { key: '24h', label: '24h' },
                      { key: '7d', label: '7d' },
                      { key: '', label: 'All' },
                      { key: 'custom', label: 'Custom' },
                    ]"
                    :key="preset.key"
                    class="vpn-filter-pill"
                    :class="{ 'vpn-filter-pill--active': sessionsTimeRange === preset.key }"
                    @click="sessionsTimeRange = preset.key; fetchSessionHistory(1)"
                  >{{ preset.label }}</button>
                </div>
                <div v-if="sessionsTimeRange === 'custom'" class="vpn-filter-custom">
                  <input type="datetime-local" v-model="sessionsCustomStart" class="form-input form-input--sm" @change="fetchSessionHistory(1)" />
                  <span style="color: var(--text-muted); font-size: 0.75rem;">to</span>
                  <input type="datetime-local" v-model="sessionsCustomEnd" class="form-input form-input--sm" @change="fetchSessionHistory(1)" />
                </div>
              </div>
              <div v-if="sessionHistoryLoading" class="empty-state" style="padding: 1.5rem;">Loading sessions...</div>
              <div v-else>
                <div class="table-container">
                  <table class="data-table data-table--compact">
                    <thead>
                      <tr>
                        <th scope="col">User</th>
                        <th scope="col">Exercise</th>
                        <th scope="col">Status</th>
                        <th scope="col">Started</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-if="sessionHistory.length === 0">
                        <td colspan="4" class="empty-row">No sessions in selected time range</td>
                      </tr>
                      <tr v-for="session in sessionHistory" :key="session.id" :class="{ 'activity-row--diagnostic': session.is_diagnostic }">
                        <td><PrivacyText :value="session.username" fallback="Deleted user" /></td>
                        <td>{{ session.lab_name }}</td>
                        <td>
                          <span class="event-badge" :class="session.is_diagnostic ? 'event-badge--diagnostic' : `event-badge--session-${session.status}`">
                            {{ session.status }}
                          </span>
                          <span v-if="session.is_diagnostic" class="diagnostic-tag">Diagnostics</span>
                        </td>
                        <td class="cell-muted">{{ formatDate(session.started_at) }}</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
                <div v-if="sessionHistoryPages > 1" class="pagination" style="display: flex; gap: 0.5rem; margin-top: 1rem; justify-content: center; align-items: center;">
                  <button @click="fetchSessionHistory(sessionHistoryPage - 1)" :disabled="sessionHistoryPage <= 1" class="btn btn--secondary btn--sm">Prev</button>
                  <span style="padding: 0.4rem 0.75rem; color: var(--text-secondary);">Page {{ sessionHistoryPage }} of {{ sessionHistoryPages }} ({{ sessionHistoryTotal }} total)</span>
                  <button @click="fetchSessionHistory(sessionHistoryPage + 1)" :disabled="sessionHistoryPage >= sessionHistoryPages" class="btn btn--secondary btn--sm">Next</button>
                </div>
              </div>
            </div>
          </div>

          <!-- VPN Peers sub-tab -->
          <div v-if="monitoringSubTab === 'vpn'" class="sub-tab-content">
            <div class="panel-header">
              <h2 class="panel-title">VPN Peer Management</h2>
              <button @click="syncVpnPeers" :disabled="syncing" class="btn btn--primary">
                <svg v-if="syncing" class="spinner-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <circle cx="12" cy="12" r="10"/>
                </svg>
                {{ syncing ? 'Syncing...' : 'Sync All Peers' }}
              </button>
            </div>

            <!-- Time Range Filter -->
            <div class="vpn-filter-bar">
              <div class="vpn-filter-presets">
                <button
                  v-for="preset in [
                    { key: '1h', label: '1h' },
                    { key: '6h', label: '6h' },
                    { key: '24h', label: '24h' },
                    { key: '7d', label: '7d' },
                    { key: '', label: 'All' },
                    { key: 'custom', label: 'Custom' },
                  ]"
                  :key="preset.key"
                  class="vpn-filter-pill"
                  :class="{ 'vpn-filter-pill--active': vpnTimeRange === preset.key }"
                  @click="vpnTimeRange = preset.key"
                >{{ preset.label }}</button>
              </div>
              <div v-if="vpnTimeRange === 'custom'" class="vpn-filter-custom">
                <input type="datetime-local" v-model="vpnCustomStart" class="form-input form-input--sm" />
                <span style="color: var(--text-muted); font-size: 0.75rem;">to</span>
                <input type="datetime-local" v-model="vpnCustomEnd" class="form-input form-input--sm" />
              </div>
            </div>

            <!-- Sync Status -->
            <div class="vpn-stats">
              <div class="vpn-stat-card vpn-stat-card--registered">
                <span class="vpn-stat-value">{{ vpnStatus.registered_count || 0 }}</span>
                <span class="vpn-stat-label">Registered on VPN Server</span>
              </div>
              <div class="vpn-stat-card vpn-stat-card--unregistered">
                <span class="vpn-stat-value">{{ vpnStatus.unregistered_count || 0 }}</span>
                <span class="vpn-stat-label">Not Registered</span>
              </div>
            </div>

            <!-- Unregistered Users -->
            <div v-if="vpnStatus.unregistered && vpnStatus.unregistered.length > 0" class="unregistered-section">
              <h3 class="section-title section-title--warning">Unregistered Users</h3>
              <div class="unregistered-list">
                <div v-for="user in vpnStatus.unregistered" :key="user.user_id" class="unregistered-item">
                  <div class="unregistered-info">
                    <span class="unregistered-name"><PrivacyText :value="user.username" fallback="Deleted user" /></span>
                    <span class="unregistered-ip">{{ user.client_ip }}</span>
                  </div>
                  <button @click="registerPeer(user.user_id)" class="btn btn--success btn--sm">Register</button>
                </div>
              </div>
            </div>

            <!-- Active Peers Table -->
            <div class="peers-section">
              <h3 class="section-title">Active VPN Peers</h3>
              <div class="table-container">
                <table class="data-table">
                  <thead>
                    <tr>
                      <th scope="col">User</th>
                      <th scope="col">IP</th>
                      <th scope="col">Status</th>
                      <th scope="col">Last Handshake</th>
                      <th scope="col">Transfer</th>
                      <th scope="col">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="peer in paginatedVpnPeers" :key="peer.public_key">
                      <td class="cell-primary">
                        <span v-if="peer.is_labs_server" class="server-badge">Labs Server</span>
                        <span v-else-if="peer.user"><PrivacyText :value="peer.user.username" fallback="Deleted user" /></span>
                        <span v-else class="cell-muted">Unknown</span>
                      </td>
                      <td class="cell-mono">{{ peer.allowed_ips }}</td>
                      <td>
                        <span
                          v-if="peer.is_labs_server || !peer.health || peer.health === 'ok'"
                          class="health-badge health-badge--ok"
                        >OK</span>
                        <span
                          v-else-if="peer.health === 'no_allowed_ips'"
                          class="health-badge health-badge--bad"
                          :title="peer.health_detail || ''"
                        >No allowed_ips</span>
                        <span
                          v-else-if="peer.health === 'duplicate_for_ip'"
                          class="health-badge health-badge--bad"
                          :title="peer.health_detail || ''"
                        >Duplicate</span>
                        <span
                          v-else-if="peer.health === 'orphan_no_db'"
                          class="health-badge health-badge--warn"
                          :title="peer.health_detail || ''"
                        >Orphan</span>
                      </td>
                      <td>
                        <span v-if="peer.latest_handshake" class="handshake-active">{{ peer.latest_handshake }}</span>
                        <span v-else class="cell-muted">Never</span>
                      </td>
                      <td class="cell-muted cell-mono">
                        <template v-if="peer.transfer_rx || peer.transfer_tx">
                          <span class="transfer-down">â†“ {{ peer.transfer_rx || '0 B' }}</span>
                          <span class="transfer-up">â†‘ {{ peer.transfer_tx || '0 B' }}</span>
                        </template>
                        <span v-else class="cell-muted">—</span>
                      </td>
                      <td>
                        <template v-if="!peer.is_labs_server">
                          <button
                            v-if="peer.repair_user_id"
                            @click="repairPeer(peer.repair_user_id)"
                            class="btn btn--primary btn--sm"
                            style="margin-right: 0.25rem;"
                            title="Remove conflicting peers and re-register from DB"
                          >Repair</button>
                          <button
                            @click="peer.user ? removePeer(peer.user.id) : removePeerByKey(peer.public_key)"
                            class="btn btn--danger btn--sm"
                          >Remove</button>
                        </template>
                      </td>
                    </tr>
                  </tbody>
                </table>
                <div v-if="vpnTotalPages > 1" class="pagination" style="display: flex; gap: 0.5rem; margin-top: 1rem; justify-content: center; align-items: center;">
                  <button @click="vpnPage = vpnPage - 1" :disabled="vpnPage <= 1" class="btn btn--secondary btn--sm">Prev</button>
                  <span style="padding: 0.4rem 0.75rem; color: var(--text-secondary);">Page {{ vpnPage }} of {{ vpnTotalPages }}</span>
                  <button @click="vpnPage = vpnPage + 1" :disabled="vpnPage >= vpnTotalPages" class="btn btn--secondary btn--sm">Next</button>
                </div>
              </div>
            </div>
          </div>

          <!-- Activity Log sub-tab -->
          <div v-if="monitoringSubTab === 'activity'" class="sub-tab-content">
            <div class="panel-header">
              <h2 class="panel-title">Activity Log</h2>
              <div class="activity-header-actions">
                <select v-model="activityFilter" @change="fetchActivity(1)" class="form-input form-input--sm" style="width: auto;">
                  <option value="">All Events</option>
                  <option v-for="et in activityEventTypes" :key="et" :value="et">{{ eventTypeLabel(et) }}</option>
                </select>
                <input
                  v-model="activityExportReason"
                  class="form-input form-input--sm"
                  maxlength="500"
                  placeholder="Reason for export (required)"
                  style="width: 230px;"
                >
                <button
                  class="btn btn--secondary btn--sm"
                  :disabled="!!activityExporting || activityExportReason.trim().length < 5"
                  @click="exportActivity('json')"
                >
                  {{ activityExporting === 'json' ? 'Exporting...' : 'Export JSON' }}
                </button>
                <button
                  class="btn btn--secondary btn--sm"
                  :disabled="!!activityExporting || activityExportReason.trim().length < 5"
                  @click="exportActivity('csv')"
                >
                  {{ activityExporting === 'csv' ? 'Exporting...' : 'Export CSV' }}
                </button>
                <button class="btn btn--danger btn--sm" @click="openActivityClear">Clear log</button>
              </div>
            </div>
            <p v-if="activityMessage" class="success-message">{{ activityMessage }}</p>

            <div class="audit-toolbar">
              <input
                v-model="auditUsername"
                class="form-input form-input--sm"
                placeholder="Student or instructor username"
                @keyup.enter="openAdminHistory"
              >
              <button class="btn btn--secondary btn--sm" @click="openAdminHistory">Open history</button>
              <button class="btn btn--outline btn--sm" @click="loadLiveImpersonations">
                Refresh live impersonations
              </button>
              <span v-if="auditError" class="form-error" role="alert">{{ auditError }}</span>
            </div>

            <div v-if="liveImpersonations.length" class="audit-live">
              <h4>Live impersonation sessions</h4>
              <div class="table-container">
                <table class="data-table">
                  <thead>
                    <tr>
                      <th scope="col">Actor</th>
                      <th scope="col">Target</th>
                      <th scope="col">Mode</th>
                      <th scope="col">Started</th>
                      <th scope="col">Expires</th>
                      <th scope="col">IP</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="session in liveImpersonations" :key="session.session_id">
                      <td>{{ session.actor_username }}</td>
                      <td>{{ session.target_username || 'role view' }}</td>
                      <td>{{ session.mode }}</td>
                      <td>{{ new Date(session.started_at).toLocaleString() }}</td>
                      <td>{{ new Date(session.expires_at).toLocaleString() }}</td>
                      <td>{{ session.ip_address || '—' }}</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>

            <AuditHistory
              v-if="auditEndpoint"
              :endpoint="auditEndpoint"
              :title="auditTitle"
              @close="auditEndpoint = ''"
            />
            <div v-if="activityClearOpen" class="activity-clear-panel">
              <h3>Clear activity log</h3>
              <p>
                Export the log first if you need a permanent copy. Clearing is
                recorded in the audit stream and leaves a single "Activity Log
                Cleared" entry.
              </p>
              <div class="activity-clear-options">
                <label><input v-model="activityClearScope" type="radio" value="90" /> Older than 90 days</label>
                <label><input v-model="activityClearScope" type="radio" value="30" /> Older than 30 days</label>
                <label><input v-model="activityClearScope" type="radio" value="all" /> All events</label>
              </div>
              <div class="form-group">
                <label for="activity-clear-confirm">Type <strong>CLEAR</strong> to confirm</label>
                <input id="activity-clear-confirm" v-model="activityClearConfirm" class="form-input form-input--sm" autocomplete="off" />
              </div>
              <p v-if="activityClearError" class="error-message">{{ activityClearError }}</p>
              <div class="activity-clear-actions">
                <button
                  class="btn btn--danger btn--sm"
                  :disabled="activityClearing || activityClearConfirm !== 'CLEAR'"
                  @click="clearActivity"
                >
                  {{ activityClearing ? 'Clearing...' : 'Clear activity log' }}
                </button>
                <button class="btn btn--secondary btn--sm" :disabled="activityClearing" @click="cancelActivityClear">
                  Cancel
                </button>
              </div>
            </div>
            <div class="vpn-filter-bar">
              <div class="vpn-filter-presets">
                <button
                  v-for="preset in [
                    { key: '1h', label: '1h' },
                    { key: '6h', label: '6h' },
                    { key: '24h', label: '24h' },
                    { key: '7d', label: '7d' },
                    { key: '', label: 'All' },
                    { key: 'custom', label: 'Custom' },
                  ]"
                  :key="preset.key"
                  class="vpn-filter-pill"
                  :class="{ 'vpn-filter-pill--active': activityTimeRange === preset.key }"
                  @click="activityTimeRange = preset.key; fetchActivity(1)"
                >{{ preset.label }}</button>
              </div>
              <div v-if="activityTimeRange === 'custom'" class="vpn-filter-custom">
                <input type="datetime-local" v-model="activityCustomStart" class="form-input form-input--sm" @change="fetchActivity(1)" />
                <span style="color: var(--text-muted); font-size: 0.75rem;">to</span>
                <input type="datetime-local" v-model="activityCustomEnd" class="form-input form-input--sm" @change="fetchActivity(1)" />
              </div>
            </div>
            <div v-if="activityLoading" class="empty-state">Loading activity...</div>
            <div v-else-if="activityEvents.length === 0" class="empty-state">No activity events found.</div>
            <div v-else>
              <div class="table-container">
                <table class="data-table data-table--compact">
                  <thead>
                    <tr>
                      <th scope="col">Time</th>
                      <th scope="col">Event</th>
                      <th scope="col">User</th>
                      <th scope="col">Target</th>
                      <th scope="col">Details</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="event in activityEvents" :key="event.id" :class="{ 'activity-row--diagnostic': isDiagnosticEvent(event) }">
                      <td class="cell-muted" style="white-space: nowrap;">{{ formatDate(event.created_at) }}</td>
                      <td>
                        <span class="event-badge" :class="isDiagnosticEvent(event) ? 'event-badge--diagnostic' : 'event-badge--' + event.event_type">{{ event.label }}</span>
                        <span v-if="isDiagnosticEvent(event)" class="diagnostic-tag">Diagnostics</span>
                      </td>
                      <td>{{ event.actor_name || '—' }}</td>
                      <td>{{ event.target_label || '—' }}</td>
                      <td class="cell-muted" style="max-width: 260px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">{{ formatActivityDetail(event.detail) }}</td>
                    </tr>
                  </tbody>
                </table>
              </div>
              <div v-if="activityPages > 1" class="pagination" style="display: flex; gap: 0.5rem; margin-top: 1rem; justify-content: center;">
                <button @click="fetchActivity(activityPage - 1)" :disabled="activityPage <= 1" class="btn btn--secondary btn--sm">Prev</button>
                <span style="padding: 0.4rem 0.75rem; color: var(--text-secondary);">Page {{ activityPage }} of {{ activityPages }}</span>
                <button @click="fetchActivity(activityPage + 1)" :disabled="activityPage >= activityPages" class="btn btn--secondary btn--sm">Next</button>
              </div>
            </div>
          </div>

        </div>

        <!-- Courses Tab -->
        <div v-if="activeTab === 'courses'" class="panel">
          <div class="panel-header">
            <h2 class="panel-title">Course Management</h2>
            <button v-if="!showAdminCreateCourse" @click="showAdminCreateCourse = true" class="btn btn--success btn--sm">+ Create Course</button>
          </div>

          <!-- Create Course Form -->
          <div v-if="showAdminCreateCourse" class="create-course-form" style="margin-bottom: 1.5rem;">
            <h3 style="color: var(--text-primary); margin-bottom: 1rem;">Create New Course</h3>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.75rem;">
              <div class="form-group">
                <label>Course Name</label>
                <input aria-label="Course Name" v-model="newCourseForm.name" type="text" placeholder="e.g. Network Security Exercise" class="form-input" />
              </div>
              <div class="form-group">
                <label>Course Code</label>
                <input aria-label="Course Code" v-model="newCourseForm.code" type="text" placeholder="e.g. CYB301" class="form-input" />
              </div>
              <div class="form-group">
                <label>Semester</label>
                <input aria-label="Semester" v-model="newCourseForm.semester" type="text" placeholder="e.g. Spring 2026" class="form-input" />
              </div>
              <div class="form-group">
                <label>Description (optional)</label>
                <input aria-label="Description (optional)" v-model="newCourseForm.description" type="text" placeholder="Brief description" class="form-input" />
              </div>
              <div class="form-group">
                <label>Start Date</label>
                <input aria-label="Start Date" v-model="newCourseForm.start_date" type="date" class="form-input" />
              </div>
              <div class="form-group">
                <label>End Date</label>
                <input aria-label="End Date" v-model="newCourseForm.end_date" type="date" class="form-input" />
              </div>
              <div class="form-group" style="grid-column: 1 / -1;">
                <label>Assign Instructor</label>
                <select aria-label="Assign Instructor" v-model="newCourseForm.instructor_id" class="form-input">
                  <option value="">Me (current admin)</option>
                  <option v-for="u in instructorUsers" :key="u.id" :value="u.id">
                    <PrivacyText :value="u.username" /> ({{ u.role }})
                  </option>
                </select>
              </div>
            </div>
            <div style="margin-top: 1rem; display: flex; gap: 0.75rem;">
              <button @click="createAdminCourse" :disabled="creatingAdminCourse" class="btn btn--success btn--sm">
                {{ creatingAdminCourse ? 'Creating...' : 'Create Course' }}
              </button>
              <button @click="showAdminCreateCourse = false" class="btn btn--secondary btn--sm">Cancel</button>
            </div>
          </div>

          <!-- Course Filter & Sort Controls -->
          <div v-if="adminCourses.length > 0" class="course-controls">
            <div class="course-filters">
              <button @click="courseFilter = 'all'" :class="['filter-btn', { 'filter-btn--active': courseFilter === 'all' }]">All</button>
              <button @click="courseFilter = 'active'" :class="['filter-btn', { 'filter-btn--active': courseFilter === 'active' }]">Active</button>
              <button @click="courseFilter = 'pending'" :class="['filter-btn', { 'filter-btn--active': courseFilter === 'pending' }]">Pending Review</button>
              <button @click="courseFilter = 'archived'" :class="['filter-btn', { 'filter-btn--active': courseFilter === 'archived' }]">Archived</button>
            </div>
            <div class="course-sort">
              <select v-model="courseSortKey" class="form-input form-input--sm">
                <option value="created_at">Date Created</option>
                <option value="name">Name</option>
                <option value="code">Code</option>
                <option value="semester">Semester</option>
                <option value="status">Status</option>
              </select>
              <button @click="courseSortDir = courseSortDir === 'asc' ? 'desc' : 'asc'" class="sort-dir-btn" :title="courseSortDir === 'asc' ? 'Ascending' : 'Descending'">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16">
                  <path v-if="courseSortDir === 'asc'" d="M12 5v14M5 12l7-7 7 7"/>
                  <path v-else d="M12 19V5M5 12l7 7 7-7"/>
                </svg>
              </button>
            </div>
          </div>

          <!-- Course List -->
          <div v-if="adminCourses.length === 0 && !showAdminCreateCourse" class="empty-state">
            No courses yet. Click "+ Create Course" above to get started.
          </div>

          <div class="table-container" v-if="sortedFilteredCourses.length > 0">
            <table class="data-table">
              <thead>
                <tr>
                  <th scope="col">Name</th>
                  <th scope="col">Code</th>
                  <th scope="col">Semester</th>
                  <th scope="col">Instructor</th>
                  <th scope="col">Students</th>
                  <th scope="col">Exercises</th>
                  <th scope="col">Invite Code</th>
                  <th scope="col">Status</th>
                  <th scope="col">Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="course in sortedFilteredCourses" :key="course.id">
                  <td class="cell-primary">{{ course.name }}</td>
                  <td>{{ course.code }}</td>
                  <td>{{ course.semester }}</td>
                  <td>{{ course.instructor_name || '—' }}</td>
                  <td>{{ course.student_count }}</td>
                  <td>{{ course.lab_count }}</td>
                  <td>
                    <CopyCode
                      class="invite-code-admin"
                      :value="course.invite_code"
                      label="invite code"
                    />
                  </td>
                  <td>
                    <span :class="['status-badge', adminCourseStatus(course).class]">
                      {{ adminCourseStatus(course).text }}
                    </span>
                  </td>
                  <td class="cell-actions">
                    <button @click="openCourseManager(course)" class="action-btn action-btn--view" title="Manage">
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>
                      </svg>
                    </button>
                    <button v-if="!course.is_archived && !course.is_active" @click="toggleCourseActive(course)" class="action-btn action-btn--approve" title="Approve & Activate">
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <circle cx="12" cy="12" r="10"/><polyline points="9 12 12 15 16 9"/>
                      </svg>
                    </button>
                    <button v-if="!course.is_archived && course.is_active" @click="toggleCourseActive(course)" class="action-btn action-btn--reset" title="Deactivate">
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <circle cx="12" cy="12" r="10"/><line x1="10" y1="15" x2="10" y2="9"/><line x1="14" y1="15" x2="14" y2="9"/>
                      </svg>
                    </button>
                    <button v-if="!course.is_archived" @click="archiveCourse(course)" class="action-btn action-btn--archive" title="Archive">
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <polyline points="21 8 21 21 3 21 3 8"/><rect x="1" y="3" width="22" height="5"/><line x1="10" y1="12" x2="14" y2="12"/>
                      </svg>
                    </button>
                    <button v-if="course.is_archived" @click="unarchiveCourse(course)" class="action-btn action-btn--unlock" title="Unarchive">
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <polyline points="21 8 21 21 3 21 3 8"/><rect x="1" y="3" width="22" height="5"/><polyline points="12 12 12 8 16 12 12 16 12 12"/>
                      </svg>
                    </button>
                    <button @click="deleteCourse(course)" class="action-btn action-btn--delete" title="Delete">
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <polyline points="3 6 5 6 21 6"/><path d="M19 6V20C19 21.1 18.1 22 17 22H7C5.9 22 5 21.1 5 20V6M8 6V4C8 2.9 8.9 2 10 2H14C15.1 2 16 2.9 16 4V6"/>
                      </svg>
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          <div v-else-if="adminCourses.length > 0 && sortedFilteredCourses.length === 0" class="empty-state">
            No courses match the current filter.
          </div>

          <!-- Manage Course Panel (slim - platform oversight only) -->
          <div v-if="managingCourse" class="course-manage-section">
            <div class="panel-header">
              <h3 class="panel-title">{{ managingCourse.name }} ({{ managingCourse.code }})</h3>
              <div style="display: flex; gap: 0.5rem;">
                <button @click="openCourseManagement" class="btn btn--primary btn--sm">
                  Manage students &rarr;
                </button>
                <router-link :to="`/courses/${managingCourse.id}`" class="btn btn--secondary btn--sm">
                  View course page
                </router-link>
                <button @click="managingCourse = null" class="btn btn--secondary btn--sm">Close</button>
              </div>
            </div>
            <div class="assign-instructor-row">
              <label class="assign-instructor-label">Assigned instructor:</label>
              <select aria-label="Assigned instructor:" class="form-input assign-instructor-select" :value="managingCourse.instructor_id" @change="updateCourseInstructor($event.target.value)">
                <option v-for="u in instructorUsers" :key="u.id" :value="u.id">
                  <PrivacyText :value="u.username" /> ({{ u.role }})
                </option>
              </select>
            </div>
            <div class="course-overview-stats" style="display: flex; gap: 1.5rem; padding: 0.75rem 0; color: var(--text-secondary); font-size: 0.875rem;">
              <span><strong style="color: var(--text-primary);">{{ managingCourse.student_count }}</strong> students</span>
              <span><strong style="color: var(--text-primary);">{{ managingCourse.lab_count }}</strong> exercises</span>
              <span>Invite: <CopyCode class="invite-code-admin" :value="managingCourse.invite_code" label="invite code" /></span>
            </div>
            <p style="color: var(--text-muted); font-size: 0.8125rem; margin: 0;">
              Use <strong>Manage students</strong> to add or remove learners, assign exercises,
              and review progress. <strong>View course page</strong> opens the learner-facing view.
            </p>
            <div class="retention-panel">
              <h4 class="retention-panel__title">Records retention</h4>
              <p class="retention-panel__lead">
                Set the date this cohort's records are due for retention review. The
                platform previews counts and records a completion reference; deleting
                records remains a documented operator step after a backup.
              </p>
              <div class="retention-panel__row">
                <label class="retention-panel__field">
                  <span>Retention date</span>
                  <input v-model="retentionForm.retention_until" type="datetime-local" class="form-input" />
                </label>
                <label class="retention-panel__field retention-panel__field--grow">
                  <span>Note</span>
                  <input v-model="retentionForm.note" maxlength="500" class="form-input" placeholder="Policy or term reference" />
                </label>
              </div>
              <div class="retention-panel__actions">
                <button class="btn btn--primary btn--sm" :disabled="retentionBusy" @click="saveRetention">Save policy</button>
                <button class="btn btn--secondary btn--sm" :disabled="retentionBusy" @click="previewRetention">Preview counts</button>
                <button class="btn btn--secondary btn--sm" :disabled="retentionBusy" @click="completeRetention">Record completed purge</button>
              </div>
              <p v-if="retentionMessage" class="retention-panel__message">{{ retentionMessage }}</p>
              <pre v-if="retentionPreview" class="retention-panel__counts">{{ JSON.stringify(retentionPreview.counts, null, 2) }}</pre>
              <ul v-if="retentionRuns.length" class="retention-panel__runs">
                <li v-for="run in retentionRuns" :key="run.id">
                  <strong>{{ run.action }}</strong>
                  · {{ new Date(run.created_at).toLocaleString() }}
                  <span v-if="run.reference">· {{ run.reference }}</span>
                </li>
              </ul>
            </div>
            <div class="course-staff-panel">
              <h4 class="retention-panel__title">Course staff</h4>
              <p class="retention-panel__lead">
                Assign mentors, teaching assistants, or co-instructors. Staff can
                use the course report library within their role policy.
              </p>
              <div class="course-staff-panel__row">
                <select v-model="staffForm.staff_role" class="form-input" aria-label="Staff role">
                  <option value="mentor">Mentor</option>
                  <option value="teaching_assistant">Teaching assistant</option>
                  <option value="co_instructor">Co-instructor</option>
                </select>
                <select v-model="staffForm.user_id" class="form-input" aria-label="Staff member">
                  <option value="">Select a person</option>
                  <option v-for="candidate in staffCandidateOptions" :key="candidate.id" :value="candidate.id">
                    {{ candidate.display_name || candidate.username }} ({{ candidate.role }})
                  </option>
                </select>
                <button class="btn btn--primary btn--sm" :disabled="staffBusy || !staffForm.user_id" @click="assignCourseStaff">
                  {{ staffBusy ? 'Saving...' : 'Assign' }}
                </button>
              </div>
              <p v-if="staffError" class="retention-panel__message" role="alert">{{ staffError }}</p>
              <p v-if="!staffCandidates.length" class="retention-panel__lead">
                No other active accounts are available in this institution yet.
              </p>
              <ul v-if="courseStaff.length" class="retention-panel__runs">
                <li v-for="member in courseStaff" :key="member.id">
                  <strong>{{ member.display_name || member.username }}</strong>
                  · {{ member.staff_role.replaceAll('_', ' ') }}
                  <button class="btn btn--secondary btn--sm" :disabled="staffBusy" @click="removeCourseStaff(member.id)">
                    Remove
                  </button>
                </li>
              </ul>
            </div>
          </div>
        </div>

        <!-- Settings Tab -->
        <div v-if="activeTab === 'settings'" class="panel">
          <h2 class="panel-title">Platform Settings</h2>
          <section
            ref="changeControlPanel"
            class="change-control"
            :class="{ 'change-control--attention': ticketHintVisible }"
            aria-labelledby="change-control-title"
          >
            <div class="change-control__header">
              <div>
                <h3 id="change-control-title">Production change control</h3>
                <p class="change-control__sub">
                  Settings changes are recorded with their ticket, reason, actor, and
                  before/after values. Secret values are redacted from the change set.
                </p>
              </div>
              <span
                class="change-mode"
                :class="isProduction ? 'change-mode--prod' : 'change-mode--dev'"
              >
                {{ isProduction ? 'Production locked' : 'Development / sample data' }}
              </span>
            </div>

            <p v-if="changeControlError" class="change-control__error" role="alert">
              {{ changeControlError }}
            </p>

            <div class="change-warning" role="alert">
              <strong>
                <span aria-hidden="true">⚠</span>
                {{ isProduction ? 'Production data protection' : 'Sample data only' }}
              </strong>
              <p v-if="isProduction">
                This deployment is production-locked. Settings changes require a ticket,
                are saved as a revertible change set, and are written to the security
                event store and audit log. Review the privacy and integrity impact before
                saving.
              </p>
              <p v-else>
                This deployment is still in development. The records here are sample
                data and are not production assessment evidence. Going to production is a
                one-way action that removes sample/test accounts and locks the deployment.
              </p>
              <ul v-if="changeControlWarnings.length">
                <li v-for="warning in changeControlWarnings" :key="warning">{{ warning }}</li>
              </ul>
            </div>

            <div class="change-fields">
              <label>
                <span>Ticket number <small>{{ ticketRequirementLabel }}</small></span>
                <input
                  ref="changeTicketInput"
                  v-model.trim="changeTicket"
                  type="text"
                  maxlength="80"
                  placeholder="e.g. CHG-2026-0042"
                  autocomplete="off"
                />
              </label>
              <label>
                <span>Ticket details / reason</span>
                <textarea
                  ref="changeReasonInput"
                  v-model.trim="changeReason"
                  rows="2"
                  maxlength="2000"
                  placeholder="Summarise the approved change, affected settings, and expected impact."
                ></textarea>
              </label>
            </div>

            <div v-if="changeSummary.length" class="change-summary">
              <h4>Changes in this save ({{ changeSummary.length }})</h4>
              <ul>
                <li v-for="change in changeSummary" :key="change.key">
                  <code>{{ change.key }}</code>
                  <span>{{ change.label }}</span>
                  <span class="change-summary__arrow" aria-hidden="true">→</span>
                  <strong>{{ change.after }}</strong>
                  <span class="change-summary__before">was {{ change.before }}</span>
                </li>
              </ul>
            </div>

            <details v-if="changeHistory.length" class="change-history">
              <summary>Recent change history ({{ changeHistory.length }})</summary>
              <div class="table-container">
                <table class="data-table">
                  <caption class="visually-hidden">Recent settings change sets</caption>
                  <thead>
                    <tr>
                      <th scope="col">Applied</th>
                      <th scope="col">Ticket</th>
                      <th scope="col">Actor</th>
                      <th scope="col">Status</th>
                      <th scope="col">Keys</th>
                      <th scope="col">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="change in changeHistory" :key="change.id">
                      <td>{{ formatChangeTime(change.applied_at) }}</td>
                      <td><code>{{ change.ticket_number || '—' }}</code></td>
                      <td>{{ change.actor_username }}</td>
                      <td>
                        <span class="change-status" :class="`change-status--${change.status}`">
                          {{ change.status }}
                        </span>
                      </td>
                      <td>{{ Object.keys(change.after || {}).join(', ') }}</td>
                      <td>
                        <button
                          v-if="change.status === 'applied'"
                          type="button"
                          class="btn btn--outline btn--xs"
                          :disabled="revertingChange === change.id"
                          @click="revertChange(change)"
                        >
                          {{ revertingChange === change.id ? 'Reverting...' : 'Revert' }}
                        </button>
                        <span v-else class="change-history__note">
                          {{ change.reverted_by_username ? `by ${change.reverted_by_username}` : 'closed' }}
                        </span>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </details>

            <section v-if="!isProduction" class="cutover" aria-labelledby="cutover-title">
              <h3 id="cutover-title">Transition to production</h3>
              <div class="cutover__warning" role="alert">
                <strong>One-way action. Read before continuing.</strong>
                <ul>
                  <li>
                    This permanently deletes
                    <strong>{{ changeControl?.sample_users || 0 }}</strong>
                    sample/test account(s) and their learner records.
                  </li>
                  <li>It cannot be reversed from the application; recovery requires a database restore and operator approval.</li>
                  <li>Security, audit, and consent evidence is retained or anonymised, not silently destroyed.</li>
                  <li>The ticket, your identity, the time, the deletion counts, and an evidence hash are recorded.</li>
                </ul>
              </div>
              <div class="cutover__fields">
                <label>
                  <span>Cutover ticket</span>
                  <input v-model.trim="cutoverForm.ticket_number" type="text" maxlength="80" autocomplete="off" />
                </label>
                <label>
                  <span>Approval details</span>
                  <textarea v-model.trim="cutoverForm.reason" rows="2" maxlength="2000"></textarea>
                </label>
                <label>
                  <span>Current password</span>
                  <input v-model="cutoverForm.password" type="password" maxlength="128" autocomplete="current-password" />
                </label>
                <label>
                  <span>Type {{ changeControl?.confirmation_phrase || 'GO PRODUCTION' }} exactly</span>
                  <input v-model="cutoverForm.confirmation" type="text" autocomplete="off" />
                </label>
              </div>
              <label class="cutover__check">
                <input v-model="cutoverForm.acknowledge_data_loss" type="checkbox" />
                <span>I understand that sample/test accounts and their learner records will be permanently deleted.</span>
              </label>
              <label class="cutover__check">
                <input v-model="cutoverForm.acknowledge_one_way" type="checkbox" />
                <span>I understand that production is one-way and cannot be reversed from this interface.</span>
              </label>
              <button
                type="button"
                class="btn btn--danger"
                :disabled="cutoverBusy || !canCutover"
                @click="runCutover"
              >
                {{ cutoverBusy ? 'Completing cutover...' : 'Complete one-way production cutover' }}
              </button>
              <p v-if="!canCutover" class="cutover__hint">
                Enter the ticket, approval details, password, exact confirmation phrase,
                and both acknowledgements to enable this action.
              </p>
            </section>
            <div v-else class="cutover cutover--locked">
              <strong>Production is locked.</strong>
              <p>
                The one-way cutover is complete. Settings changes still require a ticket
                and remain revertible as change sets.
              </p>
            </div>
          </section>

          <div class="settings-categories" role="tablist" aria-label="Platform settings categories">
            <button
              v-for="(cat, index) in settingsCategories"
              :key="cat"
              :id="`settings-tab-${cat}`"
              @click="activeSettingsCategory = cat"
              @keydown="onSettingsTabKeydown($event, index)"
              class="lab-tab"
              :class="{ 'lab-tab--active': activeSettingsCategory === cat }"
              role="tab"
              :aria-selected="activeSettingsCategory === cat"
              :aria-controls="`settings-panel-${cat}`"
              :tabindex="activeSettingsCategory === cat ? 0 : -1"
            >
              {{ categoryLabel(cat) }}
              <span
                v-if="settingsDirtyByCategory[cat]"
                class="lab-tab__dirty"
                aria-hidden="true"
              ></span>
              <span v-if="settingsDirtyByCategory[cat]" class="visually-hidden"> (unsaved changes)</span>
            </button>
          </div>
          <p class="settings-scope">
            These settings apply to this entire deployment. Categories with unsaved edits show an unsaved-changes marker; the footer keeps Save and Discard visible.
          </p>
          <div
            :id="`settings-panel-${activeSettingsCategory}`"
            role="tabpanel"
            :aria-labelledby="`settings-tab-${activeSettingsCategory}`"
            class="settings-panel"
          >
          <!-- Custom Modules panel with save buttons -->
          <div v-if="activeSettingsCategory === 'modules'" class="settings-form">
            <div v-if="settingsLoading" class="empty-state">Loading settings...</div>
            <template v-else>
              <div v-for="mod in moduleCards" :key="mod.key" class="module-card" :class="{ 'module-card--enabled': mod.staged }">
                <div class="module-card__header">
                  <div class="module-card__icon">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>
                  </div>
                  <div class="module-card__info">
                    <span class="module-card__name">{{ mod.label }}</span>
                    <span class="module-card__desc">{{ mod.description }}</span>
                  </div>
                  <div class="module-card__actions">
                    <button
                      class="module-card__toggle"
                      :class="mod.staged ? 'module-card__toggle--on' : 'module-card__toggle--off'"
                      :disabled="moduleToggling === mod.key"
                      @click="stageModuleToggle(mod.key)"
                    >
                      {{ mod.staged ? 'Enabled' : 'Disabled' }}
                    </button>
                    <button
                      v-if="mod.dirty"
                      class="module-card__save"
                      :disabled="moduleToggling === mod.key"
                      @click="saveModule(mod.key)"
                    >
                      <span v-if="moduleToggling === mod.key" class="module-toggle-spinner"></span>
                      {{ moduleToggling === mod.key ? 'Saving...' : (mod.staged ? 'Enable Module' : 'Disable Module') }}
                    </button>
                  </div>
                </div>
                <!-- Live status log -->
                <div class="module-card__log" v-if="moduleLog[mod.key] && moduleLog[mod.key].length">
                  <div class="module-log-header">
                    <span class="module-log-dot" :class="{ 'module-log-dot--active': moduleToggling === mod.key }"></span>
                    <span class="module-log-label">module-status</span>
                  </div>
                  <div class="module-log-body">
                    <div v-for="(entry, i) in moduleLog[mod.key]" :key="i" class="module-log-line" :class="'module-log-line--' + entry.level">
                      <span class="module-log-time">{{ entry.time }}</span>
                      <span class="module-log-msg">{{ entry.message }}</span>
                    </div>
                  </div>
                </div>
              </div>
            </template>
          </div>

          <!-- Achievement studio -->
          <div v-else-if="activeSettingsCategory === 'achievements'" class="settings-form">
            <AchievementStudio />
          </div>

          <!-- Admin-only certification question banks -->
          <div v-else-if="activeSettingsCategory === 'question-banks'" class="settings-form">
            <QuestionBankAdmin />
          </div>

          <!-- Journey tickets: learner help requests -->
          <div v-else-if="activeSettingsCategory === 'support'" class="settings-form">
            <SupportQueue />
          </div>

          <!-- V3 identity providers -->
          <div v-else-if="activeSettingsCategory === 'identity'" class="settings-form">
            <IdentityProvidersPanel />
          </div>

          <!-- Open Badges issuer -->
          <div v-else-if="activeSettingsCategory === 'open-badges'" class="settings-form">
            <OpenBadgesPanel />
          </div>

          <!-- LTI 1.3 platform registrations -->
          <div v-else-if="activeSettingsCategory === 'lti'" class="settings-form">
            <LtiPlatformsPanel />
          </div>

          <!-- Generic settings form for other categories -->
          <div v-else class="settings-form">
            <div v-if="settingsLoading" class="empty-state">Loading settings...</div>
            <template v-else>
              <p v-if="activeSettingsCategory === 'email'" class="section-desc">
                Configure the SMTP relay used for registration and test email.
                Save the settings before sending a test.
              </p>
              <p v-if="activeSettingsCategory === 'notifications'" class="section-desc">
                Choose which account emails the platform sends. These are
                transactional service messages, not marketing. Turning one off
                does not change the account or approval state.
              </p>
              <p v-if="activeSettingsCategory === 'email-templates'" class="section-desc">
                Customize the subject and body for each account email. Leave a
                field blank to use the built-in default. Placeholders:
                <code>{platform_name}</code>, <code>{display_name}</code>,
                <code>{username}</code>, <code>{email}</code>,
                <code>{login_url}</code>, <code>{support_email}</code>, and
                <code>{usernames}</code>.
              </p>
              <p v-if="activeSettingsCategory === 'security'" class="section-desc">
                Configure sign-in and session policy, authorization and tenant
                boundaries, privacy defaults, security-event handling, and the
                API surface. Changes are saved as a tracked change set.
              </p>
              <p v-if="activeSettingsCategory === 'wiki'" class="section-desc">
                Serve workbooks from a separate origin to isolate their scripts
                from the application's session. The hostname must point at this
                same deployment and have a valid certificate. Leave the origin
                empty to keep the wiki same-origin. Changes apply without a
                rebuild.
              </p>
              <p v-if="activeSettingsCategory === 'exports'" class="section-desc">
                Add a data-classification label and handling note to exported
                PDFs, CSV files, and download responses. The label is written to
                PDF document properties and to <code>X-Data-*</code> response
                headers so recipients can see how the file should be handled.
              </p>
              <div v-if="activeSettingsCategory === 'exports'" class="export-label-preview">
                <span class="export-label-preview__eyebrow">Preview</span>
                <strong>{{ exportClassificationLabel }}</strong>
                <span>{{ settingsEdits.export_organisation || 'SWOCTS Cyber Range' }}</span>
                <p>{{ exportHandlingPreview }}</p>
              </div>
              <div v-if="activeSettingsCategory === 'labs'" class="capacity-card">
                <div class="capacity-card__header">
                  <div>
                    <h3 class="capacity-card__title">RangeBox capacity</h3>
                    <p class="capacity-card__desc">
                      The live cap is a percentage of the host's computed memory-and-CPU
                      maximum. The rest is headroom for the backend, database, SIEM, and
                      interactive VNC. An explicit <code>MAX_CONCURRENT_RANGEBOXES</code>
                      environment variable overrides this policy.
                    </p>
                  </div>
                  <button
                    class="btn btn--secondary btn--sm"
                    @click="fetchRangeboxCapacity"
                    :disabled="rangeboxCapacityLoading"
                  >
                    {{ rangeboxCapacityLoading ? 'Checking...' : 'Refresh' }}
                  </button>
                </div>
                <div class="capacity-grid">
                  <div class="capacity-stat">
                    <span>Computed maximum</span>
                    <strong>{{ rangeboxCapacity?.computed_max ?? '—' }}</strong>
                    <small>memory and CPU ceiling</small>
                  </div>
                  <div class="capacity-stat">
                    <span>Measured ceiling</span>
                    <strong>{{ rangeboxCapacity?.stress_max || '—' }}</strong>
                    <small>{{ rangeboxCapacity?.measured_at ? 'from the last test' : 'run a test to measure' }}</small>
                  </div>
                  <div class="capacity-stat">
                    <span>Live cap</span>
                    <strong>{{ rangeboxCapacity?.effective_max ?? '—' }}</strong>
                    <small>{{ rangeboxCapacity?.percent ?? settingsEdits.rangebox_capacity_percent }}% policy</small>
                  </div>
                  <div class="capacity-stat">
                    <span>Running now</span>
                    <strong>{{ rangeboxCapacity?.running ?? '—' }}</strong>
                    <small>{{ rangeboxCapacity?.available ? 'capacity available' : 'at or near capacity' }}</small>
                  </div>
                </div>
                <p v-if="rangeboxCapacity?.override" class="capacity-note">
                  The deployment pins the cap at <strong>{{ rangeboxCapacity.override }}</strong>
                  through <code>MAX_CONCURRENT_RANGEBOXES</code>, so the percentage is not
                  currently applied.
                </p>
                <p v-else class="capacity-note">
                  At <strong>{{ settingsEdits.rangebox_capacity_percent }}%</strong> the live cap
                  would be <strong>{{ capacityPreviewMax ?? '—' }}</strong> RangeBoxes. The
                  percentage applies to the measured ceiling when one exists, otherwise to
                  the computed maximum. Save the setting to apply it.
                </p>
                <p
                  v-if="ticketRequired && !changeTicketReady"
                  class="capacity-ticket-hint"
                  role="alert"
                >
                  <span>
                    A ticket number and approval reason are required before this test can
                    run. Enter them in Production change control at the top of this page.
                  </span>
                  <button
                    type="button"
                    class="capacity-ticket-hint__action"
                    @click="focusChangeControl(changeTicketMissing ? 'ticket' : 'reason')"
                  >
                    Enter ticket details
                  </button>
                </p>
                <div class="capacity-actions">
                  <button
                    v-if="stressTester"
                    class="btn btn--primary btn--sm"
                    @click="runCapacityTest"
                    :disabled="rangeboxCapacityStarting || savingSettings"
                  >
                    {{ rangeboxCapacityStarting ? 'Starting...' : 'Run ceiling test' }}
                  </button>
                  <button class="btn btn--outline btn--sm" @click="goToStressTester">
                    Open Stress Tester
                  </button>
                  <span v-if="rangeboxCapacity?.last_test" class="capacity-last">
                    Last ceiling test:
                    {{ rangeboxCapacity.last_test.spawned ?? rangeboxCapacity.last_test.users }}
                    RangeBoxes,
                    {{ rangeboxCapacity.last_test.passed ? 'passed' : 'needs review' }}
                  </span>
                </div>
              </div>
              <template v-for="row in visibleSettingRows" :key="row.id">
                <div v-if="row.type === 'header'" class="settings-group__header">
                  <h3 class="settings-group__title">{{ row.title }}</h3>
                  <p class="settings-group__desc">{{ row.description }}</p>
                </div>
                <div v-else-if="row.type === 'privacy-browser'" class="setting-row setting-row--browser">
                  <div class="setting-info">
                    <span class="setting-key">
                      Privacy Mode (this browser)
                      <span class="setting-info-icon" tabindex="0">
                        i
                        <span class="setting-tooltip">Masks usernames, emails, display names, and student IDs in admin and instructor views. Hover or focus a masked value to reveal it. This toggle affects only the current browser.</span>
                      </span>
                    </span>
                  </div>
                  <div class="setting-control">
                    <button
                      class="visibility-toggle"
                      :class="privacyMode ? 'visibility-toggle--public' : 'visibility-toggle--exclusive'"
                      @click="togglePrivacy"
                    >
                      {{ privacyMode ? 'Enabled' : 'Disabled' }}
                    </button>
                  </div>
                </div>
                <div v-else class="setting-row">
                  <div class="setting-info">
                    <span class="setting-key">
                      {{ friendlyLabel(row.key) }}
                      <span v-if="settingDescription(row.key)" class="setting-info-icon" tabindex="0">
                        i
                        <span class="setting-tooltip">{{ settingDescription(row.key) }}</span>
                      </span>
                    </span>
                  </div>
                  <div class="setting-control">
                    <template v-if="row.value === 'true' || row.value === 'false'">
                      <button
                        class="visibility-toggle"
                        :class="settingsEdits[row.key] === 'true' ? 'visibility-toggle--public' : 'visibility-toggle--exclusive'"
                        :disabled="togglesSaving[row.key]"
                        @click="toggleSetting(row.key)"
                      >
                        {{ togglesSaving[row.key] ? 'Saving...' : (settingsEdits[row.key] === 'true' ? 'Enabled' : 'Disabled') }}
                      </button>
                    </template>
                    <template v-else-if="row.key === 'certificate_design'">
                      <select v-model="settingsEdits[row.key]" class="form-input form-input--sm">
                        <option v-for="design in certificateDesigns" :key="design.value" :value="design.value">
                          {{ design.label }}
                        </option>
                      </select>
                    </template>
                    <template v-else-if="row.key === 'export_classification'">
                      <select v-model="settingsEdits[row.key]" class="form-input form-input--sm">
                        <option value="public">Public</option>
                        <option value="internal">Internal</option>
                        <option value="confidential">Confidential</option>
                        <option value="restricted">Restricted</option>
                      </select>
                    </template>
                    <template v-else-if="row.key === 'mail_security'">
                      <select v-model="settingsEdits[row.key]" class="form-input form-input--sm">
                        <option value="starttls">STARTTLS (usually port 587)</option>
                        <option value="ssl">SSL/TLS (usually port 465)</option>
                        <option value="none">None (usually port 25, not recommended)</option>
                      </select>
                    </template>
                    <template v-else-if="row.key === 'mail_password'">
                      <div class="setting-input-group">
                        <input
                          v-model="settingsEdits[row.key]"
                          type="password"
                          :placeholder="settingPlaceholder(row.key)"
                          :aria-label="friendlyLabel(row.key)"
                          class="form-input form-input--sm"
                        />
                      </div>
                    </template>
                    <template v-else-if="row.key.endsWith('_body')">
                      <textarea
                        v-model="settingsEdits[row.key]"
                        rows="8"
                        :aria-label="friendlyLabel(row.key)"
                        class="form-input settings-textarea"
                        spellcheck="false"
                      ></textarea>
                    </template>
                    <template v-else-if="row.key === 'rangebox_capacity_percent'">
                      <div class="setting-input-group">
                        <input
                          v-model.number="settingsEdits[row.key]"
                          type="number"
                          min="10"
                          max="100"
                          step="5"
                          class="form-input form-input--sm"
                          :aria-label="friendlyLabel(row.key)"
                        />
                        <span class="setting-unit">%</span>
                      </div>
                    </template>
                    <template v-else-if="row.key === 'data_collection_mode'">
                      <span class="settings-readonly" title="Changed only by the one-way production cutover.">
                        {{ row.value }}
                      </span>
                    </template>
                    <template v-else-if="row.key === 'settings_change_ticket_mode'">
                      <select v-model="settingsEdits[row.key]" class="form-input form-input--sm">
                        <option value="off">Off</option>
                        <option value="optional">Optional</option>
                        <option value="required">Required</option>
                      </select>
                    </template>
                    <template v-else-if="row.key.includes('color')">
                      <input type="color" v-model="settingsEdits[row.key]" class="color-input" />
                    </template>
                    <template v-else>
                      <div class="setting-input-group">
                        <input
                          v-model="settingsEdits[row.key]"
                          :type="row.value === '••••••••' ? 'password' : 'text'"
                          :placeholder="settingPlaceholder(row.key)"
                          :aria-label="friendlyLabel(row.key)"
                          class="form-input form-input--sm"
                        />
                        <span v-if="settingUnit(row.key)" class="setting-unit">{{ settingUnit(row.key) }}</span>
                      </div>
                    </template>
                  </div>
                </div>
              </template>
              <div v-if="visibleSettingRows.length === 0" class="empty-state">
                No settings in this category.
              </div>
            </template>
            <div class="form-actions form-actions--sticky">
              <button
                v-if="activeSettingsCategory === 'email'"
                type="button"
                @click="sendTestMail"
                class="btn btn--outline"
                :disabled="sendingTestMail"
              >
                {{ sendingTestMail ? 'Sending...' : 'Send test email' }}
              </button>
              <span class="settings-dirty-label" aria-live="polite">
                {{ settingsDirty ? 'Unsaved changes' : 'No unsaved changes' }}
              </span>
              <button
                type="button"
                class="btn btn--outline"
                :disabled="savingSettings || !settingsDirty"
                @click="discardSettings"
              >
                Discard
              </button>
              <button
                @click="saveSettings"
                class="btn btn--success"
                :disabled="savingSettings || !settingsDirty"
              >
                {{ savingSettings ? 'Saving...' : 'Save changes' }}
              </button>
            </div>
          </div>
          </div>
        </div>

        <!-- System Tab -->
        <div v-if="activeTab === 'system'" class="panel">
          <h2 class="panel-title" style="margin-bottom: 1rem;">System</h2>
          <div class="sub-tabs">
            <button @click="systemSubTab = 'health'" :class="['sub-tab', { active: systemSubTab === 'health' }]">Health</button>
            <button @click="openMetricsTab" :class="['sub-tab', { active: systemSubTab === 'metrics' }]">Metrics</button>
            <button @click="systemSubTab = 'integrity'; fetchDataIntegrity()" :class="['sub-tab', { active: systemSubTab === 'integrity' }]">Integrity</button>
            <button @click="systemSubTab = 'backups'" :class="['sub-tab', { active: systemSubTab === 'backups' }]">Backups</button>
            <button @click="systemSubTab = 'software'; fetchSoftwareIntegrity()" :class="['sub-tab', { active: systemSubTab === 'software' }]">Software</button>
            <button v-if="exerciseTester" @click="systemSubTab = 'tester'" :class="['sub-tab', { active: systemSubTab === 'tester' }]">Exercise Tester</button>
            <button v-if="stressTester" @click="systemSubTab = 'stress'; checkActiveStressTest()" :class="['sub-tab', { active: systemSubTab === 'stress' }]">Stress Tester</button>
          </div>

          <!-- Health Sub-tab -->
          <div v-if="systemSubTab === 'health'">
            <section
              v-if="releaseCheck"
              class="release-panel"
              :class="`release-panel--${releaseCheck.status}`"
              aria-labelledby="release-panel-title"
            >
              <div class="release-panel__head">
                <div>
                  <h3 id="release-panel-title" class="section-title">Release status</h3>
                  <p class="release-panel__message">{{ releaseCheck.message }}</p>
                </div>
                <div class="release-panel__actions">
                  <a
                    v-if="releaseCheck.release_url"
                    :href="safeHttpUrl(releaseCheck.release_url)"
                    target="_blank"
                    rel="noopener noreferrer"
                    class="btn btn--secondary btn--sm"
                  >
                    Release notes
                  </a>
                  <button
                    type="button"
                    class="btn btn--secondary btn--sm"
                    :disabled="releaseCheckLoading"
                    @click="fetchReleaseCheck(true)"
                  >
                    {{ releaseCheckLoading ? 'Checking...' : 'Check again' }}
                  </button>
                </div>
              </div>

              <div class="release-panel__meta">
                <span class="security-badge">Installed {{ releaseCheck.installed_normalised || releaseCheck.installed }}</span>
                <span v-if="releaseCheck.latest" class="security-badge">Latest {{ releaseCheck.latest_normalised || releaseCheck.latest }}</span>
                <span class="release-panel__pill" :class="`release-panel__pill--${releaseCheck.status}`">
                  {{ releaseStatusLabel }}
                </span>
                <span v-if="releaseCheck.stale" class="release-panel__stale">Last successful check</span>
              </div>

              <div v-if="releaseCheck.status === 'behind'" class="release-panel__upgrade">
                <button
                  type="button"
                  class="expand-btn"
                  :aria-expanded="releasePanelOpen"
                  @click="releasePanelOpen = !releasePanelOpen"
                >
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="expand-icon" :class="{ 'expand-icon--open': releasePanelOpen }">
                    <polyline points="9 18 15 12 9 6" />
                  </svg>
                  Upgrade path
                </button>
                <div v-if="releasePanelOpen" class="release-panel__path">
                  <p>{{ releaseCheck.upgrade?.summary }}</p>
                  <ol>
                    <li v-for="command in releaseCheck.upgrade?.commands || []" :key="command">
                      <code>{{ command }}</code>
                    </li>
                  </ol>
                  <p class="release-panel__note">{{ releaseCheck.upgrade?.note }}</p>
                  <div class="release-panel__links">
                    <a :href="releaseDocUrl(releaseCheck.upgrade?.runbook)" target="_blank" rel="noopener noreferrer">Deployment runbook</a>
                    <a :href="releaseDocUrl(releaseCheck.upgrade?.readiness)" target="_blank" rel="noopener noreferrer">Production readiness</a>
                    <a :href="releaseDocUrl(releaseCheck.upgrade?.releases)" target="_blank" rel="noopener noreferrer">Release history</a>
                  </div>
                  <p class="release-panel__note">{{ releaseCheck.upgrade?.rollback }}</p>
                </div>
              </div>
              <p v-if="releaseCheckError" class="release-panel__error" role="alert">{{ releaseCheckError }}</p>
            </section>

            <!-- This instance (always local; does not require the HA collector) -->
            <InstanceStatusCard
              :identity="instanceIdentity"
              :ha-available="Boolean(haStatus?.available)"
              :loading="instanceIdentityLoading"
              @refresh="fetchInstanceIdentity"
            />
            <!-- Minimal status (default; plain-language, install-aware, this-install only) -->
            <HaStatusCard
              :status="haStatus"
              :loading="haStatusLoading"
              @refresh="fetchHaStatus"
            />
            <p v-if="haStatusError" class="release-panel__error" role="alert">
              {{ haStatusError }}
            </p>
            <div class="panel-header">
              <h3 class="section-title">Status</h3>
              <button @click="fetchSystemStatus" :disabled="systemStatusLoading" class="btn btn--secondary btn--sm">
                {{ systemStatusLoading ? 'Checking...' : 'Refresh' }}
              </button>
            </div>
            <div v-if="systemStatusLoading && !systemStatus.items" class="empty-state">Checking status...</div>
            <div v-else-if="systemStatus.items">
              <div v-if="systemStatus.overall === 'ok'" class="health-inline">
                <span class="health-dot health-dot--green"></span>
                <span class="health-inline__text">All good</span>
              </div>
              <div v-else class="security-overall" :class="`security-overall--${systemStatus.overall}`">
                {{ systemStatus.overall === 'warning' ? 'Some items need attention' : 'Action needed' }}
              </div>
              <div class="security-checks-grid">
                <div v-for="item in systemStatus.items" :key="item.name" class="security-check-card" :class="`security-check-card--${item.status}`">
                  <div class="security-check-header">
                    <span class="security-check-icon">
                      <template v-if="item.status === 'ok'">&#10003;</template>
                      <template v-else-if="item.status === 'warning'">&#9888;</template>
                      <template v-else>&#10007;</template>
                    </span>
                    <span class="security-check-name">{{ item.name }}</span>
                  </div>
                  <div class="security-check-detail">{{ item.detail }}</div>
                  <div v-if="item.commands && item.commands.length" class="security-check-commands">
                    <code v-for="cmd in item.commands" :key="cmd">{{ cmd }}</code>
                  </div>
                  <button
                    v-if="item.name === 'Data integrity'"
                    type="button"
                    class="btn btn--secondary btn--xs security-check-action"
                    @click="openIntegrity"
                  >
                    Open Integrity
                  </button>
                </div>
              </div>
            </div>
          </div>

          <!-- Metrics Sub-tab -->
          <div v-if="systemSubTab === 'metrics'">
            <div class="panel-header">
              <h3 class="section-title">System metrics</h3>
              <div class="metrics-actions">
                <select v-model.number="metricsHours" class="form-input form-input--sm" @change="fetchSystemMetrics">
                  <option :value="1">1 hour</option>
                  <option :value="6">6 hours</option>
                  <option :value="24">24 hours</option>
                  <option :value="168">7 days</option>
                </select>
                <button class="btn btn--outline btn--sm" :disabled="metricsSampling" @click="sampleMetrics">
                  {{ metricsSampling ? 'Sampling...' : 'Sample now' }}
                </button>
                <button class="btn btn--secondary btn--sm" :disabled="metricsLoading" @click="fetchSystemMetrics">
                  {{ metricsLoading ? 'Loading...' : 'Refresh' }}
                </button>
              </div>
            </div>
            <p v-if="metricsError" class="form-error" role="alert">{{ metricsError }}</p>
            <div v-if="metricsLoading && !systemMetrics" class="empty-state">Loading metrics...</div>
            <template v-else-if="systemMetrics">
              <div class="metrics-grid">
                <article v-for="card in metricCards" :key="card.key" class="metric-card">
                  <div class="metric-card__head">
                    <span class="metric-card__label">{{ card.label }}</span>
                    <strong class="metric-card__value">{{ card.value }}</strong>
                  </div>
                  <svg class="metric-card__chart" viewBox="0 0 240 56" preserveAspectRatio="none" role="img" :aria-label="card.label">
                    <polyline :points="card.points" fill="none" stroke="currentColor" stroke-width="2" />
                  </svg>
                  <p class="metric-card__sub">{{ card.sub }}</p>
                </article>
              </div>
              <p class="section-desc">
                Sampled every minute from host load/memory/disk, the database, and
                the container runtime. Samples are kept for 30 days; the graph shows
                the selected window. This is the platform host, not the tools inside
                lab containers.
              </p>
              <p class="section-desc">
                {{ systemMetrics.sample_count }} sample(s) in this window ·
                latest {{ systemMetrics.latest ? new Date(systemMetrics.latest.created_at).toLocaleString() : '—' }}
              </p>
            </template>
          </div>

          <!-- Integrity Sub-tab -->
          <div v-if="systemSubTab === 'integrity'">
            <div class="panel-header">
              <h3 class="section-title">Data integrity</h3>
              <button @click="fetchDataIntegrity" :disabled="dataIntegrityLoading" class="btn btn--secondary btn--sm">
                {{ dataIntegrityLoading ? 'Checking...' : 'Refresh' }}
              </button>
            </div>
            <p class="section-desc">
              The append-only ledger records application writes to
              {{ dataIntegrity?.coverage_tables || 16 }} critical tables. Daily
              quality and chain checks run from the host schedule; weekly
              signed checksum manifests are kept outside the database.
            </p>
            <p class="section-desc">
              An <strong>unattributed</strong> write means the database recorded
              a change without an authenticated application actor. It can come
              from a manual <code>psql</code> session, a maintenance or migration
              script, a backup restore, or a host-side tool. It is not
              automatically a security incident, but it should be traced before
              it is accepted.
            </p>
            <div class="integrity-authority">
              <strong>Review authority</strong>
              <p>
                Only administrators can record a review. The review stores the
                reviewer, decision, and note in the admin audit log and the
                append-only ledger. It never edits or deletes the original
                evidence; the write stays visible until it ages out of the
                seven-day window.
              </p>
            </div>

            <div v-if="dataIntegrityLoading && !dataIntegrity" class="empty-state">
              Checking the integrity ledger...
            </div>
            <div v-else-if="dataIntegrityError" class="empty-state empty-state--error" role="alert">
              {{ dataIntegrityError }}
            </div>
            <template v-else-if="dataIntegrity">
              <div
                class="integrity-summary"
                :class="`integrity-summary--${dataIntegrity.status}`"
                role="status"
                aria-live="polite"
              >
                <span class="integrity-summary__icon" aria-hidden="true">
                  <template v-if="dataIntegrity.status === 'ok'">&#10003;</template>
                  <template v-else-if="dataIntegrity.status === 'warning'">&#9888;</template>
                  <template v-else>&#10007;</template>
                </span>
                <div>
                  <strong class="integrity-summary__title">{{ dataIntegrity.label }}</strong>
                  <p class="integrity-summary__text">{{ dataIntegrity.message }}</p>
                </div>
              </div>

              <div class="integrity-metrics">
                <div class="integrity-metric">
                  <span class="integrity-metric__label">Ledger entries</span>
                  <span class="integrity-metric__value">{{ Number(dataIntegrity.entries || 0).toLocaleString() }}</span>
                  <span class="integrity-metric__hint">Append-only change records</span>
                </div>
                <div class="integrity-metric">
                  <span class="integrity-metric__label">Last recorded write</span>
                  <span class="integrity-metric__value">
                    {{ dataIntegrity.last_entry_at ? formatDate(dataIntegrity.last_entry_at) : 'No writes yet' }}
                  </span>
                  <span class="integrity-metric__hint">Most recent ledger entry</span>
                </div>
                <div class="integrity-metric">
                  <span class="integrity-metric__label">Unattributed writes</span>
                  <span class="integrity-metric__value">{{ Number(dataIntegrity.unattributed_7d || 0).toLocaleString() }}</span>
                  <span class="integrity-metric__hint">Last 7 days</span>
                </div>
                <div class="integrity-metric">
                  <span class="integrity-metric__label">Open reviews</span>
                  <span class="integrity-metric__value">{{ Number(dataIntegrity.unreviewed_7d || 0).toLocaleString() }}</span>
                  <span class="integrity-metric__hint">No administrator review recorded</span>
                </div>
                <div class="integrity-metric">
                  <span class="integrity-metric__label">Covered tables</span>
                  <span class="integrity-metric__value">{{ dataIntegrity.coverage_tables }}</span>
                  <span class="integrity-metric__hint">Critical data tables</span>
                </div>
              </div>

              <div v-if="dataIntegrity.unattributed?.length" class="integrity-unattributed">
                <h4 class="integrity-subtitle">Unattributed writes in the last 7 days</h4>
                <p class="section-desc">
                  Trace the write before recording a decision. Match its time to
                  a deployment, migration, restore, or maintenance window; check
                  database access and host logs; and confirm the table and
                  operation are expected. If they are not, choose
                  <strong>Escalated</strong> and follow your security incident
                  process.
                </p>
                <div class="integrity-table-wrap">
                  <table class="integrity-table">
                    <thead>
                      <tr>
                        <th scope="col">Table</th>
                        <th scope="col">Operation</th>
                        <th scope="col">Count</th>
                        <th scope="col">Review</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-for="row in dataIntegrity.unattributed" :key="`${row.table}-${row.operation}`">
                        <td class="integrity-table__mono">{{ row.table }}</td>
                        <td>{{ row.operation }}</td>
                        <td>{{ row.count }}</td>
                        <td class="integrity-review-cell">
                          <template v-if="row.review">
                            <span
                              class="integrity-badge"
                              :class="`integrity-badge--${row.review.decision}`"
                            >
                              {{ integrityDecisionLabel(row.review.decision) }}
                            </span>
                            <div class="integrity-review-meta">
                              Reviewed by <strong>{{ row.review.reviewed_by }}</strong>
                              on {{ formatDate(row.review.reviewed_at) }}
                            </div>
                            <p class="integrity-review-note">{{ row.review.note }}</p>
                          </template>
                          <form v-else-if="reviewForm(row)" class="integrity-review-form" @submit.prevent="submitIntegrityReview(row)">
                            <label :for="`integrity-decision-${row.table}-${row.operation}`">
                              Decision
                            </label>
                            <select
                              :id="`integrity-decision-${row.table}-${row.operation}`"
                              v-model="reviewForm(row).decision"
                              class="form-input form-input--sm"
                            >
                              <option
                                v-for="option in integrityDecisions"
                                :key="option.value"
                                :value="option.value"
                              >
                                {{ option.label }}
                              </option>
                            </select>
                            <label :for="`integrity-note-${row.table}-${row.operation}`">
                              Review note
                            </label>
                            <textarea
                              :id="`integrity-note-${row.table}-${row.operation}`"
                              v-model="reviewForm(row).note"
                              class="form-input form-input--sm"
                              rows="2"
                              maxlength="2000"
                              placeholder="What did you check, and why is this expected or escalated?"
                            ></textarea>
                            <label class="integrity-confirm">
                              <input
                                v-model="reviewForm(row).confirmed"
                                type="checkbox"
                              />
                              <span>I confirm this review is accurate and within my authority.</span>
                            </label>
                            <button
                              type="submit"
                              class="btn btn--secondary btn--xs"
                              :disabled="reviewSaving === reviewKey(row)"
                            >
                              {{ reviewSaving === reviewKey(row) ? 'Recording...' : 'Record review' }}
                            </button>
                          </form>
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
                <p v-if="reviewMessage" class="success-message" role="status">{{ reviewMessage }}</p>
                <p v-if="reviewError" class="error-message" role="alert">{{ reviewError }}</p>
              </div>

              <div class="integrity-schedule">
                <h4 class="integrity-subtitle">How this is verified</h4>
                <ul class="integrity-schedule__list">
                  <li><strong>Daily:</strong> data-quality and ledger-chain checks.</li>
                  <li><strong>Weekly:</strong> a signed SHA-256 checksum manifest.</li>
                  <li><strong>Quarterly:</strong> a restore drill against the latest backup.</li>
                </ul>
                <p class="integrity-note">
                  This view reports live ledger activity. Full chain, checksum,
                  and quality verification runs on the host schedule, not in
                  this request. Keep the signed manifests and check output on a
                  separate host or backup target.
                </p>
              </div>

              <p class="integrity-note">
                Status checked {{ formatDate(dataIntegrity.checked_at) }}.
              </p>
            </template>
          </div>

          <!-- Backups Sub-tab -->
          <div v-if="systemSubTab === 'backups'">
            <div class="panel-header">
              <h3 class="section-title">Database Snapshots</h3>
              <button @click="createBackup" :disabled="creatingBackup" class="btn btn--success btn--sm">
                {{ creatingBackup ? 'Creating...' : 'Create Snapshot' }}
              </button>
            </div>
            <p class="section-desc">Snapshots capture all users, courses, enrollments, exercise assignments, scores, achievements, and activity logs. Use restore to roll back to a previous point in time.</p>

            <!-- Restore from another system -->
            <div class="panel-section">
              <button @click="showRestoreUpload = !showRestoreUpload" class="expand-btn">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
                     class="expand-icon" :class="{ 'expand-icon--open': showRestoreUpload }">
                  <polyline points="9 18 15 12 9 6"/>
                </svg>
                Restore from another system
              </button>

              <transition name="slide">
                <div v-if="showRestoreUpload" class="create-form">
                  <p class="section-desc">
                    Upload a plain SQL snapshot (<code>.sql</code>) created by another
                    SWOCTS Cyber Range installation. A full restore replaces every account,
                    course, and record in this installation — including the administrator
                    account you are signed in with — so take a snapshot here first. To
                    merge users without replacing the existing administrators, use
                    <strong>Users → Import / Export Users</strong> instead.
                  </p>
                  <input
                    type="file"
                    accept=".sql,application/sql"
                    class="form-input"
                    @change="onRestoreUploadFile"
                  >
                  <p v-if="restoreUploadFileName" class="cell-muted file-name">
                    Selected: {{ restoreUploadFileName }}
                  </p>
                  <label class="checkbox-label">
                    <input type="checkbox" v-model="restoreUploadImmediately">
                    <span>Restore immediately after upload</span>
                  </label>
                  <div class="form-actions">
                    <button
                      class="btn btn--warning"
                      :disabled="!restoreUploadFile || restoreUploadBusy"
                      @click="uploadRestoreBackup"
                    >
                      {{ restoreUploadBusy
                        ? 'Working...'
                        : (restoreUploadImmediately ? 'Upload and restore' : 'Upload snapshot') }}
                    </button>
                  </div>
                  <p v-if="restoreUploadMessage" class="cell-muted">{{ restoreUploadMessage }}</p>
                </div>
              </transition>
            </div>

            <!-- Backup Activity Heatmap -->
            <div class="backup-heatmap-card">
              <div class="backup-heatmap-header">
                <span class="backup-heatmap-title">{{ backupHeatmapData.totalBackups }} snapshot{{ backupHeatmapData.totalBackups === 1 ? '' : 's' }} in the last year</span>
                <div class="backup-heatmap-legend">
                  <span class="heatmap-swatch heatmap-swatch--green"></span>
                  <span class="cell-muted" style="margin-right:8px;">Backed up</span>
                  <span class="heatmap-swatch heatmap-swatch--split"></span>
                  <span class="cell-muted" style="margin-right:8px;">Changes after backup</span>
                  <span class="heatmap-swatch heatmap-swatch--yellow"></span>
                  <span class="cell-muted">Unbacked changes</span>
                </div>
              </div>
              <div class="backup-heatmap-scroll">
                <div class="backup-heatmap-grid">
                  <div class="heatmap-day-labels">
                    <span></span>
                    <span>Mon</span>
                    <span></span>
                    <span>Wed</span>
                    <span></span>
                    <span>Fri</span>
                    <span></span>
                  </div>
                  <div class="heatmap-columns">
                    <div class="heatmap-month-labels">
                      <span v-for="m in backupHeatmapData.monthLabels" :key="m.key" :style="{ gridColumn: m.col + ' / span ' + m.span }">{{ m.label }}</span>
                    </div>
                    <div class="heatmap-cells">
                      <div v-for="(week, wi) in backupHeatmapData.weeks" :key="wi" class="heatmap-week">
                        <template v-for="(day, di) in week" :key="di">
                          <span v-if="day === null" class="heatmap-cell heatmap-cell--empty"></span>
                          <span v-else class="heatmap-cell" :class="`heatmap-cell--${day.color}`" :title="day.tooltip"></span>
                        </template>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div v-if="restoringBackup" class="restore-overlay">
              <div class="restore-overlay-content">
                <div class="spinner"></div>
                <p>Restoring database from snapshot...</p>
                <p class="cell-muted">Do not close this page.</p>
              </div>
            </div>

            <div v-if="backupsLoading" class="empty-state">Loading snapshots...</div>
            <div v-else-if="backups.length === 0" class="empty-state">No snapshots available. Click "Create Snapshot" to create your first backup.</div>
            <div v-else class="table-container">
              <table class="data-table data-table--compact">
                <thead>
                  <tr>
                    <th scope="col">Filename</th>
                    <th scope="col">Size</th>
                    <th scope="col">Created</th>
                    <th style="text-align:right;">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="backup in backups" :key="backup.filename">
                    <td class="cell-mono">{{ backup.filename }}</td>
                    <td>{{ formatBackupSize(backup.size_bytes) }}</td>
                    <td class="cell-muted">{{ formatDate(backup.created) }}</td>
                    <td style="text-align:right;">
                      <div class="backup-actions">
                        <button @click="downloadBackup(backup.filename)" class="btn btn--secondary btn--xs" title="Download">
                          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:14px;height:14px;">
                            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                            <polyline points="7 10 12 15 17 10"/>
                            <line x1="12" y1="15" x2="12" y2="3"/>
                          </svg>
                          Download
                        </button>
                        <button @click="confirmRestore(backup)" class="btn btn--warning btn--xs" :disabled="restoringBackup" title="Restore">
                          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:14px;height:14px;">
                            <polyline points="1 4 1 10 7 10"/>
                            <path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10"/>
                          </svg>
                          Restore
                        </button>
                        <button @click="confirmDeleteBackup(backup)" class="btn btn--danger btn--xs" :disabled="deletingBackup === backup.filename" title="Delete">
                          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:14px;height:14px;">
                            <polyline points="3 6 5 6 21 6"/>
                            <path d="M19 6l-2 14H7L5 6"/>
                            <path d="M10 11v6M14 11v6M9 6V4h6v2"/>
                          </svg>
                          {{ deletingBackup === backup.filename ? 'Deleting...' : 'Delete' }}
                        </button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- ===================== SOFTWARE INTEGRITY SUB-TAB ===================== -->
          <div v-if="systemSubTab === 'software'">
            <div class="panel-header">
              <h3 class="section-title">Software integrity</h3>
              <button
                @click="fetchSoftwareIntegrity"
                :disabled="softwareIntegrityLoading"
                class="btn btn--secondary btn--sm"
              >
                {{ softwareIntegrityLoading ? 'Verifying...' : 'Verify now' }}
              </button>
            </div>
            <p class="section-desc">
              Compares the lab content mounted on this server with the hashes
              recorded in the supply-chain lock at build time. A mismatch means
              the deployed exercises are not the reviewed release.
            </p>
            <p v-if="softwareIntegrityLoading && !softwareIntegrity" class="empty-state">
              Verifying the deployed lab content...
            </p>
            <p v-else-if="softwareIntegrityError" class="error-message">{{ softwareIntegrityError }}</p>
            <div v-else-if="softwareIntegrity">
              <div
                class="integrity-banner"
                :class="softwareIntegrity.ok ? 'integrity-banner--ok' : 'integrity-banner--bad'"
              >
                <strong>{{ softwareIntegrity.ok ? 'Verified' : 'Mismatch found' }}</strong>
                <span>
                  {{ softwareIntegrity.checked }} of {{ softwareIntegrity.expected }} labs
                  checked against release {{ softwareIntegrity.release }}.
                </span>
              </div>

              <dl class="integrity-meta">
                <div>
                  <dt>Build revision</dt>
                  <dd><code>{{ softwareIntegrity.build?.revision || 'unknown' }}</code></dd>
                </div>
                <div>
                  <dt>Running image</dt>
                  <dd><code>{{ softwareIntegrity.build?.image_id || 'unknown' }}</code></dd>
                </div>
                <div>
                  <dt>Image digest</dt>
                  <dd><code>{{ integrityDigest }}</code></dd>
                </div>
                <div>
                  <dt>Checked</dt>
                  <dd>{{ softwareIntegrity.checked_at }}</dd>
                </div>
              </dl>

              <table v-if="integrityIssues.length" class="integrity-table">
                <thead>
                  <tr><th scope="col">Lab</th><th scope="col">Problem</th></tr>
                </thead>
                <tbody>
                  <tr v-for="row in integrityIssues" :key="`${row.slug}-${row.reason}`">
                    <td><code>{{ row.slug }}</code></td>
                    <td>{{ row.reason }}</td>
                  </tr>
                </tbody>
              </table>
              <p v-else class="section-desc">
                Every mounted lab matches the release manifest. Dependency
                packages are covered by the build-time supply-chain check.
              </p>
            </div>
            <p v-else class="empty-state">
              Run a verification to compare this deployment with the release manifest.
            </p>
          </div>

          <!-- ===================== TESTER SUB-TAB ===================== -->
          <div v-if="systemSubTab === 'tester'">
            <div class="panel-header">
              <h3 class="section-title">Exercise Tester</h3>
            </div>

          <!-- Controls row: filters + actions -->
          <div class="tester-controls">
            <div class="tester-filters">
              <div class="tester-filter-row">
                <select v-model="testerTrackFilter" class="form-select tester-track-select">
                  <option value="">All Tracks</option>
                  <option v-for="track in testerTracks" :key="track" :value="track">{{ track }}</option>
                </select>
                <select v-model="testerCategoryFilter" class="form-select tester-category-select">
                  <option value="">All Categories</option>
                  <option v-for="cat in testerCategories" :key="cat" :value="cat">{{ cat }}</option>
                </select>
                <select v-model="testerCourseFilter" class="form-select tester-course-select">
                  <option value="">All Courses</option>
                  <option v-for="course in testerCourses" :key="course.id" :value="course.id">{{ course.code }} - {{ course.name }}</option>
                </select>
                <select v-model="testerStatusFilter" class="form-select tester-status-select">
                  <option value="">All Results</option>
                  <option value="ok">Passed</option>
                  <option value="warning">Warning</option>
                  <option value="failed">Failed</option>
                  <option value="untested">Untested</option>
                </select>
                <input
                  v-model="testerSearchQuery"
                  type="text"
                  class="form-input tester-search"
                  placeholder="Search labs..."
                />
                <span class="tester-selection-count">{{ testerLabSelection.filter(s => searchedTesterLabs.some(l => l.slug === s)).length }} selected</span>
              </div>

              <!-- Results summary bar -->
              <div v-if="Object.keys(testerResults).length" class="tester-results-summary">
                <span class="tester-summary-item tester-summary-item--ok" :title="testerSummaryPassed + ' passed'">
                  <span class="tester-status-dot tester-status-dot--ok"></span> {{ testerSummaryPassed }} passed
                </span>
                <span v-if="testerSummaryWarned" class="tester-summary-item tester-summary-item--warning" :title="testerSummaryWarned + ' warnings'">
                  <span class="tester-status-dot tester-status-dot--warning"></span> {{ testerSummaryWarned }} warning{{ testerSummaryWarned !== 1 ? 's' : '' }}
                </span>
                <span v-if="testerSummaryFailed" class="tester-summary-item tester-summary-item--error" :title="testerSummaryFailed + ' failed'">
                  <span class="tester-status-dot tester-status-dot--error"></span> {{ testerSummaryFailed }} failed
                </span>
                <span class="tester-summary-item tester-summary-item--total">{{ Object.keys(testerResults).length }}/{{ testerLabList.length }} tested</span>
              </div>

              <!-- Checkbox lab picker -->
              <div class="tester-lab-picker">
                <template v-for="(lab, idx) in searchedTesterLabs" :key="lab.slug">
                  <div
                    v-if="testerCourseFilter && lab.week != null && (idx === 0 || searchedTesterLabs[idx - 1].week !== lab.week)"
                    class="tester-week-divider"
                  >Week {{ lab.week }}</div>
                  <label
                    class="tester-lab-item"
                    :class="[
                      testerLabSelection.includes(lab.slug) ? 'tester-lab-item--selected' : '',
                      testerResults[lab.slug] ? 'tester-lab-item--' + testerResults[lab.slug].status : ''
                    ]"
                  >
                    <input
                      type="checkbox"
                      :value="lab.slug"
                      v-model="testerLabSelection"
                      class="tester-lab-checkbox"
                    />
                    <span
                      v-if="testerResults[lab.slug]"
                      class="tester-status-dot"
                      :class="'tester-status-dot--' + testerResults[lab.slug].status"
                      :title="testerResults[lab.slug].status.toUpperCase() + ' - ' + (testerResults[lab.slug].date || '')"
                    ></span>
                    <span class="tester-lab-name">{{ lab.name }}</span>
                    <button
                      v-if="testerResults[lab.slug]"
                      type="button"
                      class="tester-badge tester-badge--report"
                      :class="'tester-badge--report-' + testerResults[lab.slug].status"
                      :title="'View report (' + testerResults[lab.slug].status + ')'"
                      :aria-label="'View test report for ' + lab.name + ' (' + testerResults[lab.slug].status + ')'"
                      @click.stop="generateTestReport(lab.slug)"
                    >Report</button>
                    <span v-if="lab.has_test_steps" class="tester-badge tester-badge--test" title="Has test steps">T</span>
                    <span v-if="lab.has_flag" class="tester-badge tester-badge--flag" title="Has flag hash">F</span>
                    <span class="tester-lab-track">{{ lab.track }}</span>
                  </label>
                </template>
                <div v-if="!searchedTesterLabs.length" class="tester-lab-empty">
                  No labs match your filters
                </div>
              </div>
            </div>

            <div class="tester-actions">
              <button @click="runExerciseTest" class="btn btn--primary btn--sm" :disabled="testerRunning || testerLabSelection.length === 0">
                {{ testerRunning ? 'Testing...' : 'Run Selected' }}
              </button>
              <button v-if="testerRunning" @click="cancelExerciseTest" class="btn btn--danger btn--sm" :disabled="testerCancelling">
                {{ testerCancelling ? 'Cancelling...' : 'Cancel' }}
              </button>
              <button @click="testerLabSelection = searchedTesterLabs.map(l => l.slug)" class="btn btn--secondary btn--sm" :disabled="testerRunning">
                Select All
              </button>
              <button @click="testerLabSelection = []" class="btn btn--secondary btn--sm" :disabled="testerRunning">
                Deselect
              </button>
              <button @click="clearTesterResults" class="btn btn--secondary btn--sm" :disabled="testerRunning">
                Clear Output
              </button>
            </div>
          </div>

          <!-- Terminal -->
          <div class="diagnostics-terminal">
            <div class="diagnostics-terminal-header">
              <span class="diagnostics-terminal-dot" :class="{ 'diagnostics-terminal-dot--active': testerRunning }"></span>
              <span class="diagnostics-terminal-label">ocr-exercise-tester</span>
              <template v-if="testerRunning && testerProgress.total > 0">
                <span class="tester-progress-text">{{ testerProgress.current }}/{{ testerProgress.total }}</span>
                <div class="tester-progress-bar">
                  <div class="tester-progress-fill" :style="{ width: testerProgress.pct + '%' }"></div>
                </div>
                <span class="tester-progress-pct">{{ testerProgress.pct }}%</span>
              </template>
            </div>
            <div class="diagnostics-terminal-body" ref="testerTerminalRef" style="max-height: 600px;">
              <div v-if="!testerSections.length && !testerRunning" class="diagnostics-empty">
                <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                  <path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>
                </svg>
                <p>Select labs and click <strong>Run Tests</strong> to validate exercises end-to-end.</p>
              </div>

              <template v-for="(section, sIdx) in testerSections" :key="section.test_key">
                <div class="diagnostics-section-header">-- {{ section.name }} --</div>
                <div v-for="(line, lIdx) in section.lines" :key="sIdx + '-' + lIdx" class="diagnostics-line">
                  <span class="diagnostics-line-time">{{ line.timestamp }}</span>
                  <span class="diagnostics-line-level" :class="'diagnostics-level--' + line.level">
                    [{{ line.level === 'ok' ? 'PASS' : line.level === 'error' ? 'FAIL' : line.level === 'warning' ? 'WARN' : 'INFO' }}]
                  </span>
                  <span class="diagnostics-line-msg">{{ line.message }}</span>
                </div>
              </template>

              <div v-if="testerRunning" class="diagnostics-cursor">_</div>
            </div>
          </div>
          </div>

          <!-- ===================== STRESS TESTER SUB-TAB ===================== -->
          <div v-if="systemSubTab === 'stress'">
            <div class="panel-header">
              <h3 class="section-title">Stress Tester</h3>
            </div>

            <!-- Controls -->
            <div style="display: flex; gap: 1rem; align-items: flex-end; flex-wrap: wrap; margin-bottom: 1rem;">
              <div class="form-group" style="margin-bottom: 0;">
                <label style="font-size: 0.75rem; color: var(--text-secondary); display: block; margin-bottom: 0.25rem;">Level</label>
                <select aria-label="Level" v-model.number="stressLevel" class="form-input form-input--sm" style="width: 180px;" :disabled="stressRunning">
                  <option :value="1">1 - API Only</option>
                  <option :value="2">2 - Auth + API</option>
                  <option :value="3">3 - Full Load (Docker)</option>
                  <option :value="4">4 - RangeBox VNC Load</option>
                </select>
              </div>
              <div class="form-group" style="margin-bottom: 0;">
                <label style="font-size: 0.75rem; color: var(--text-secondary); display: block; margin-bottom: 0.25rem;">Users</label>
                <input aria-label="Users" v-model.number="stressUsers" type="number" min="1" max="200" class="form-input form-input--sm" style="width: 80px;" :disabled="stressRunning" />
              </div>
              <div v-if="stressLevel === 3 || stressLevel === 4" class="form-group" style="margin-bottom: 0;">
                <label style="font-size: 0.75rem; color: var(--text-secondary); display: block; margin-bottom: 0.25rem;">Concurrent Spawns</label>
                <input aria-label="Concurrent Spawns" v-model.number="stressConcurrentSpawns" type="number" min="1" max="20" class="form-input form-input--sm" style="width: 80px;" :disabled="stressRunning" />
              </div>
              <div style="display: flex; gap: 0.5rem;">
                <button @click="runStressTest" class="btn btn--primary btn--sm" :disabled="stressRunning">
                  {{ stressRunning ? 'Running...' : 'Run Test' }}
                </button>
                <button v-if="stressRunning" @click="cancelStressTest" class="btn btn--danger btn--sm">
                  Cancel
                </button>
                <button @click="downloadStressReport" class="btn btn--secondary btn--sm" :disabled="stressRunning || !stressResults" title="Download PDF report">
                  PDF Report
                </button>
                <button @click="stressCleanup" class="btn btn--secondary btn--sm" :disabled="stressRunning" title="Remove leftover test users from the database">
                  Cleanup
                </button>
              </div>
            </div>

            <div style="font-size: 0.75rem; color: var(--text-secondary); margin-bottom: 1rem;">
              Test accounts are created for the run and removed automatically when it finishes. Cleanup removes accounts left behind by an interrupted or older run.
            </div>

            <div v-if="stressLevel === 3" style="background: rgba(234, 179, 8, 0.1); border: 1px solid rgba(234, 179, 8, 0.3); border-radius: 0.5rem; padding: 0.5rem 0.75rem; margin-bottom: 1rem; font-size: 0.8rem; color: var(--warning);">
              <strong>Warning:</strong> Level 3 pre-spawns Docker containers for all users before the timed test. Only run on an idle system. The pre-spawn and cleanup phases are not timed.
            </div>
            <div v-if="stressLevel === 4" style="background: rgba(234, 179, 8, 0.1); border: 1px solid rgba(234, 179, 8, 0.3); border-radius: 0.5rem; padding: 0.5rem 0.75rem; margin-bottom: 1rem; font-size: 0.8rem; color: var(--warning);">
              <strong>Warning:</strong> Level 4 spawns standalone RangeBoxes and opens VNC WebSocket connections to each one. Measures VNC frame latency, throughput, and host resource usage. Only run on an idle system.
            </div>

            <!-- Results Table -->
            <div v-if="stressResults && stressResults.endpoints && stressResults.endpoints.length" style="margin-bottom: 1rem;">
              <div style="overflow-x: auto;">
                <table class="data-table">
                  <thead>
                    <tr>
                      <th scope="col">Endpoint</th>
                      <th style="text-align: right;">Calls</th>
                      <th style="text-align: right;">Typical</th>
                      <th style="text-align: right;">Slow</th>
                      <th style="text-align: right;">Worst</th>
                      <th style="text-align: right;">Errors</th>
                      <th style="text-align: center;">Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="ep in stressResults.endpoints" :key="ep.endpoint">
                      <td style="font-family: monospace; font-size: 0.8rem;">{{ ep.endpoint }}</td>
                      <td style="text-align: right;">{{ ep.calls }}</td>
                      <td style="text-align: right; font-family: monospace;">{{ ep.p50.toFixed(3) }}s</td>
                      <td style="text-align: right; font-family: monospace;" :style="ep.p95 > 2 ? 'color: var(--danger)' : ''">{{ ep.p95.toFixed(3) }}s</td>
                      <td style="text-align: right; font-family: monospace;" :style="ep.p99 > 2 ? 'color: var(--danger)' : ''">{{ ep.p99.toFixed(3) }}s</td>
                      <td style="text-align: right;" :style="ep.errors > 0 ? 'color: var(--danger)' : ''">{{ ep.errors }}</td>
                      <td style="text-align: center;">
                        <span :style="{ color: ep.passed ? '#22c55e' : '#ef4444', fontWeight: 600 }">{{ ep.passed ? 'PASS' : 'FAIL' }}</span>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>

              <!-- Summary -->
              <div style="margin-top: 0.75rem; display: flex; gap: 1rem; flex-wrap: wrap;">
                <div style="background: rgba(30,41,59,0.5); border-radius: 0.5rem; padding: 0.5rem 0.75rem; font-size: 0.8rem;">
                  Total: <strong>{{ stressResults.total_calls }}</strong> calls in <strong>{{ stressResults.duration_seconds }}s</strong>
                </div>
                <div :style="{ background: stressResults.error_rate_passed ? 'rgba(34,197,94,0.1)' : 'rgba(239,68,68,0.1)', border: '1px solid ' + (stressResults.error_rate_passed ? 'rgba(34,197,94,0.3)' : 'rgba(239,68,68,0.3)'), borderRadius: '0.5rem', padding: '0.5rem 0.75rem', fontSize: '0.8rem' }">
                  {{ stressResults.error_rate_passed ? 'PASS' : 'FAIL' }} — Error rate: <strong>{{ stressResults.error_rate }}%</strong> (threshold: 5%)
                </div>
                <div :style="{ background: stressResults.all_thresholds_passed ? 'rgba(34,197,94,0.1)' : 'rgba(239,68,68,0.1)', border: '1px solid ' + (stressResults.all_thresholds_passed ? 'rgba(34,197,94,0.3)' : 'rgba(239,68,68,0.3)'), borderRadius: '0.5rem', padding: '0.5rem 0.75rem', fontSize: '0.8rem' }">
                  {{ stressResults.all_thresholds_passed ? 'PASS' : 'FAIL' }} — {{ stressResults.all_thresholds_passed ? 'All endpoints within thresholds' : 'Some endpoints exceeded thresholds' }}
                </div>
                <div v-if="stressResults.prespawn_total" :style="{ background: stressResults.prespawn_pass ? 'rgba(34,197,94,0.1)' : 'rgba(239,68,68,0.1)', border: '1px solid ' + (stressResults.prespawn_pass ? 'rgba(34,197,94,0.3)' : 'rgba(239,68,68,0.3)'), borderRadius: '0.5rem', padding: '0.5rem 0.75rem', fontSize: '0.8rem' }">
                  {{ stressResults.prespawn_pass ? 'PASS' : 'FAIL' }} — Pre-spawn: <strong>{{ stressResults.prespawn_succeeded }}/{{ stressResults.prespawn_total }}</strong> {{ stressResults.level === 4 ? 'RangeBoxes' : 'labs' }}
                  <span v-if="stressResults.prespawn_failed > 0" style="color: var(--warning);"> ({{ stressResults.prespawn_failed }} failed)</span>
                </div>
                <div v-if="stressResults.host_cpu_pct != null" style="background: rgba(30,41,59,0.5); border-radius: 0.5rem; padding: 0.5rem 0.75rem; font-size: 0.8rem;">
                  Host CPU: <strong :style="stressResults.host_cpu_pct > 85 ? 'color: var(--danger)' : ''">{{ stressResults.host_cpu_pct }}%</strong> &nbsp; Memory: <strong>{{ stressResults.host_mem_pct }}%</strong>
                </div>
              </div>
            </div>

            <!-- Terminal -->
            <div class="diagnostics-terminal">
              <div class="diagnostics-terminal-header">
                <span class="diagnostics-terminal-dot" :class="{ 'diagnostics-terminal-dot--active': stressRunning }"></span>
                <span class="diagnostics-terminal-label">ocr-stress-tester</span>
                <template v-if="stressRunning">
                  <span v-if="stressPhase" class="tester-phase-label" style="margin-left: 0.5rem; font-size: 0.7rem; color: var(--accent-text); font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em;">
                    {{ stressPhase === 'prespawn' ? 'Pre-spawning' : stressPhase === 'timed' ? 'Testing' : stressPhase === 'cleanup' ? 'Cleaning up' : '' }}
                  </span>
                  <template v-if="stressProgressTotal > 0">
                    <span class="tester-progress-text">{{ stressProgressCompleted }}/{{ stressProgressTotal }}</span>
                    <div class="tester-progress-bar">
                      <div class="tester-progress-fill" :style="{ width: Math.round(stressProgressCompleted / stressProgressTotal * 100) + '%' }"></div>
                    </div>
                    <span class="tester-progress-pct">{{ Math.round(stressProgressCompleted / stressProgressTotal * 100) }}%</span>
                  </template>
                </template>
              </div>
              <div class="diagnostics-terminal-body" ref="stressTerminalRef" style="max-height: 400px;">
                <div v-if="!stressSections.length && !stressRunning" class="diagnostics-empty">
                  <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                    <path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/>
                  </svg>
                  <p>Configure options and click <strong>Run Test</strong> to stress test the platform.</p>
                </div>

                <div v-for="(line, idx) in stressSections" :key="idx" class="diagnostics-line">
                  <span class="diagnostics-line-time">{{ line.timestamp }}</span>
                  <span class="diagnostics-line-level" :class="'diagnostics-level--' + line.level">
                    [{{ line.level === 'ok' ? 'PASS' : line.level === 'error' ? 'FAIL' : line.level === 'warning' ? 'WARN' : 'INFO' }}]
                  </span>
                  <span class="diagnostics-line-msg">{{ line.message }}</span>
                </div>

                <div v-if="stressRunning" class="diagnostics-cursor">_</div>
              </div>
            </div>
          </div>

        </div>

      </div>

      <!-- Create Track Modal -->
      <transition name="fade">
        <div v-if="showCreateTrackModal" class="modal-overlay" v-modal-dialog="showCreateTrackModal = false" @click.self="showCreateTrackModal = false">
          <div class="modal">
            <h3 class="modal-title">Create Track</h3>
            <div class="form-group">
              <label>Name</label>
              <input aria-label="Name" v-model="trackForm.name" type="text" class="form-input" placeholder="e.g. Network Security" />
            </div>
            <div class="form-group">
              <label>Slug</label>
              <input aria-label="Slug" v-model="trackForm.slug" type="text" class="form-input" placeholder="e.g. network-security" />
            </div>
            <div class="form-group">
              <label>Description</label>
              <input aria-label="Description" v-model="trackForm.description" type="text" class="form-input" placeholder="Optional description" />
            </div>
            <div class="form-group">
              <label>Icon (emoji or class)</label>
              <input aria-label="Icon (emoji or class)" v-model="trackForm.icon" type="text" class="form-input" placeholder="e.g. shield" />
            </div>
            <div class="form-group">
              <label>Color</label>
              <input aria-label="Color" v-model="trackForm.color" type="color" class="color-input" />
            </div>
            <div class="modal-actions">
              <button @click="showCreateTrackModal = false" class="btn btn--secondary">Cancel</button>
              <button @click="createTrack" class="btn btn--success">Create</button>
            </div>
          </div>
        </div>
      </transition>

      <!-- Edit Track Modal -->
      <transition name="fade">
        <div v-if="showEditTrackModal" class="modal-overlay" v-modal-dialog="showEditTrackModal = false" @click.self="showEditTrackModal = false">
          <div class="modal">
            <h3 class="modal-title">Edit Track</h3>
            <div class="form-group">
              <label>Name</label>
              <input aria-label="Name" v-model="trackForm.name" type="text" class="form-input" />
            </div>
            <div class="form-group">
              <label>Description</label>
              <input aria-label="Description" v-model="trackForm.description" type="text" class="form-input" />
            </div>
            <div class="form-group">
              <label>Icon</label>
              <input aria-label="Icon" v-model="trackForm.icon" type="text" class="form-input" />
            </div>
            <div class="form-group">
              <label>Color</label>
              <input aria-label="Color" v-model="trackForm.color" type="color" class="color-input" />
            </div>
            <label class="checkbox-label">
              <input type="checkbox" v-model="trackForm.is_active" />
              <span>Active</span>
            </label>
            <div class="modal-actions">
              <button @click="showEditTrackModal = false" class="btn btn--secondary">Cancel</button>
              <button @click="updateTrack" class="btn btn--success">Save</button>
            </div>
          </div>
        </div>
      </transition>

      <!-- Create Level Modal -->
      <transition name="fade">
        <div v-if="showCreateLevelModal" class="modal-overlay" v-modal-dialog="showCreateLevelModal = false" @click.self="showCreateLevelModal = false">
          <div class="modal">
            <h3 class="modal-title">Add Level to {{ levelFormTrack?.name }}</h3>
            <div class="form-group">
              <label>Name</label>
              <input aria-label="Name" v-model="levelForm.name" type="text" class="form-input" placeholder="e.g. Getting Started" />
            </div>
            <div class="form-group">
              <label>Description</label>
              <input aria-label="Description" v-model="levelForm.description" type="text" class="form-input" placeholder="Optional description" />
            </div>
            <div class="modal-actions">
              <button @click="showCreateLevelModal = false" class="btn btn--secondary">Cancel</button>
              <button @click="createLevel" class="btn btn--success">Create</button>
            </div>
          </div>
        </div>
      </transition>

      <!-- Edit Level Modal -->
      <transition name="fade">
        <div v-if="showEditLevelModal" class="modal-overlay" v-modal-dialog="showEditLevelModal = false" @click.self="showEditLevelModal = false">
          <div class="modal">
            <h3 class="modal-title">Edit Level</h3>
            <div class="form-group">
              <label>Name</label>
              <input aria-label="Name" v-model="levelForm.name" type="text" class="form-input" />
            </div>
            <div class="form-group">
              <label>Description</label>
              <input aria-label="Description" v-model="levelForm.description" type="text" class="form-input" />
            </div>
            <div class="modal-actions">
              <button @click="showEditLevelModal = false" class="btn btn--secondary">Cancel</button>
              <button @click="updateLevel" class="btn btn--success">Save</button>
            </div>
          </div>
        </div>
      </transition>

      <!-- Disk Management Modal -->
      <transition name="fade">
        <div v-if="showDiskModal" class="modal-overlay" v-modal-dialog="showDiskModal = false" @click.self="showDiskModal = false">
          <div class="modal modal--large">
            <h3 class="modal-title">Disk Management</h3>
            <p class="modal-subtitle">Docker images, build cache, and disk usage</p>

            <div v-if="diskUsageLoading" class="disk-loading">
              Loading disk usage...
            </div>
            <div v-else-if="diskUsage" class="disk-usage-grid">
              <div class="disk-card">
                <div class="disk-card__label">Images</div>
                <div class="disk-card__value">{{ formatBytes(diskUsage.images.total_bytes) }}</div>
                <div class="disk-card__detail">{{ diskUsage.images.count }} images &middot; {{ formatBytes(diskUsage.images.reclaimable_bytes) }} reclaimable</div>
              </div>
              <div class="disk-card">
                <div class="disk-card__label">Build Cache</div>
                <div class="disk-card__value">{{ formatBytes(diskUsage.build_cache.total_bytes) }}</div>
                <div class="disk-card__detail">{{ diskUsage.build_cache.count }} entries &middot; {{ formatBytes(diskUsage.build_cache.reclaimable_bytes) }} reclaimable</div>
              </div>
              <div class="disk-card">
                <div class="disk-card__label">Containers</div>
                <div class="disk-card__value">{{ formatBytes(diskUsage.containers.total_bytes) }}</div>
                <div class="disk-card__detail">{{ diskUsage.containers.count }} containers</div>
              </div>
              <div class="disk-card">
                <div class="disk-card__label">Volumes</div>
                <div class="disk-card__value">{{ formatBytes(diskUsage.volumes.total_bytes) }}</div>
                <div class="disk-card__detail">{{ diskUsage.volumes.count }} volumes &middot; {{ formatBytes(diskUsage.volumes.reclaimable_bytes) }} reclaimable</div>
              </div>
            </div>

            <div style="margin-top: 1.25rem; display: flex; flex-direction: column; gap: 0.75rem;">
              <div class="disk-action-row">
                <div>
                  <strong>Prune Unused Images</strong>
                  <div class="disk-action-desc">Remove all images not used by running containers. Exercises rebuild on next launch.</div>
                </div>
                <button @click="pruneImages" :disabled="pruningImages" class="btn btn--danger btn--sm">
                  {{ pruningImages ? 'Pruning...' : 'Prune Images' }}
                </button>
              </div>
              <div class="disk-action-row">
                <div>
                  <strong>Prune Build Cache</strong>
                  <div class="disk-action-desc">Remove cached build layers. Future builds will take longer as layers rebuild from scratch.</div>
                </div>
                <button @click="pruneBuildCache" :disabled="pruningBuildCache" class="btn btn--danger btn--sm">
                  {{ pruningBuildCache ? 'Pruning...' : 'Prune Cache' }}
                </button>
              </div>
            </div>

            <div class="modal-actions">
              <button @click="showDiskModal = false" class="btn btn--secondary">Close</button>
              <button @click="fetchDiskUsage" class="btn btn--primary" :disabled="diskUsageLoading">Refresh</button>
            </div>
          </div>
        </div>
      </transition>

      <!-- Import Exercise Modal -->
      <transition name="fade">
        <div
          v-if="showImportExerciseModal"
          class="modal-overlay" v-modal-dialog="closeImportExercise"
          @click.self="closeImportExercise"
        >
          <div class="modal modal--large">
            <h3 class="modal-title">Import exercise</h3>
            <p class="modal-subtitle">
              Upload an exercise export ZIP. It is created as a draft so you can
              review it before students see it.
            </p>

            <div class="form-stack">
              <div class="form-group">
                <label for="import-exercise-file">Exercise ZIP</label>
                <input
                  id="import-exercise-file"
                  type="file"
                  accept=".zip,application/zip"
                  class="form-input"
                  :disabled="importingExercise"
                  @change="handleImportFile"
                />
              </div>
              <div v-if="importFile" class="upload-preview">
                Selected: {{ importFile.name }} ({{ formatBytes(importFile.size) }})
              </div>

              <div class="form-row-inline">
                <div class="form-group" style="flex: 1">
                  <label for="import-exercise-track">Track</label>
                  <select
                    id="import-exercise-track"
                    v-model="importTrack"
                    class="form-input"
                    :disabled="importingExercise"
                  >
                    <option value="">Choose a track...</option>
                    <option
                      v-for="track in curriculumTracks"
                      :key="track.id"
                      :value="track.slug"
                    >
                      {{ track.name }}
                    </option>
                  </select>
                </div>
                <div class="form-group" style="flex: 1">
                  <label for="import-exercise-level">Level</label>
                  <select
                    id="import-exercise-level"
                    v-model="importLevelId"
                    class="form-input"
                    :disabled="importingExercise || !importTrack"
                  >
                    <option value="">Choose a level...</option>
                    <option
                      v-for="level in importLevelOptions"
                      :key="level.id"
                      :value="level.id"
                    >
                      Level {{ level.level_number }} — {{ level.name }}
                    </option>
                  </select>
                </div>
              </div>

              <div class="form-group">
                <label for="import-exercise-name">New exercise name (optional)</label>
                <input
                  id="import-exercise-name"
                  v-model="importName"
                  class="form-input"
                  maxlength="100"
                  placeholder="Defaults to the title in lab.yaml"
                  :disabled="importingExercise"
                />
              </div>

              <div class="form-group">
                <label for="import-exercise-flag">Flag (optional)</label>
                <input
                  id="import-exercise-flag"
                  v-model="importFlag"
                  class="form-input"
                  maxlength="200"
                  placeholder="Leave blank to generate a new flag"
                  :disabled="importingExercise || importReuseFlag"
                />
              </div>

              <label class="import-toggle">
                <input
                  v-model="importReuseFlag"
                  type="checkbox"
                  :disabled="importingExercise || !!importFlag"
                />
                <span>Reuse the flag from the ZIP if it contains one</span>
              </label>

              <p class="form-hint">
                Exports replace the flag with a placeholder unless an administrator
                explicitly includes it. Leaving this blank generates a new flag and
                shows it once after import.
              </p>

              <p v-if="importError" class="error-message" role="alert">
                {{ importError }}
              </p>

              <div v-if="importResult" class="import-result">
                <p class="success-message">{{ importResult.message }}</p>
                <p v-if="importResult.generated_flag" class="import-result__flag">
                  New flag:
                  <code>{{ importResult.generated_flag }}</code>
                  <span class="import-result__hint">Store it now; it is shown once.</span>
                </p>
                <div v-if="importResult.warnings?.length" class="import-result__warnings">
                  <strong>Review notes</strong>
                  <ul>
                    <li v-for="warning in importResult.warnings" :key="warning">
                      {{ warning }}
                    </li>
                  </ul>
                </div>
                <p class="import-result__files">
                  {{ importResult.file_count }} file(s) imported as
                  <strong>{{ importResult.visibility }}</strong>.
                </p>
              </div>
            </div>

            <div class="modal-actions">
              <button
                type="button"
                class="btn btn--secondary"
                :disabled="importingExercise"
                @click="closeImportExercise"
              >
                {{ importResult ? 'Done' : 'Cancel' }}
              </button>
              <button
                type="button"
                class="btn btn--primary"
                :disabled="!importFile || !importTrack || !importLevelId || importingExercise"
                @click="submitImportExercise"
              >
                {{ importingExercise ? 'Importing...' : 'Import draft' }}
              </button>
            </div>
          </div>
        </div>
      </transition>

      <!-- Create Lab Modal -->
      <transition name="fade">
        <div v-if="showCreateLabModal" class="modal-overlay" v-modal-dialog="showCreateLabModal = false" @click.self="showCreateLabModal = false">
          <div class="modal modal--xlarge">
            <h3 class="modal-title">Create Exercise</h3>

            <!-- Mode tabs -->
            <div class="create-lab-tabs">
              <button @click="createLabMode = 'yaml'" :class="['create-lab-tab', { active: createLabMode === 'yaml' }]">Import from YAML</button>
              <button @click="createLabMode = 'manual'" :class="['create-lab-tab', { active: createLabMode === 'manual' }]">Manual Entry</button>
            </div>

            <!-- YAML Import Mode -->
            <div v-if="createLabMode === 'yaml'" class="create-lab-yaml-mode">
              <div class="create-lab-yaml-grid">
                <div class="create-lab-yaml-col">
                  <div class="form-group">
                    <label>Lab YAML <span class="label-hint">Paste your complete lab.yaml</span></label>
                    <textarea v-model="createLabForm.lab_yaml" @blur="parseLabYaml" class="form-input compose-textarea" rows="16" placeholder="title: Exercise Name
category: enumeration
difficulty: beginner
estimated_time: 60
prerequisites: []
# By completion students will be able to:
learning_outcomes:
  - Configure a Linux firewall
  - Analyze web server logs
  - Detect brute-force authentication attempts
mapped_skills:
  - network_systems
assessment_criteria:
  - Submit the correct flag.
  - Pass every automated test step in the lab manifest.
mitre_attack:
  - tactic: Discovery
    technique: T1046
    technique_name: Network Service Discovery
    detection: Monitor IDS/flow logs for service and port scanning.
description: ...
flag: &quot;OCR{...}&quot;
scenario: |
  Your scenario text...
hints:
  - text: |
      First hint
    unlock_after_minutes: 10
test:
  steps:
    - name: Step 1
      command: curl ...
      expect: OCR{"></textarea>
                    <div v-if="yamlParseError" class="yaml-parse-error">{{ yamlParseError }}</div>
                  </div>
                </div>
                <div class="create-lab-yaml-col">
                  <div class="form-group">
                    <label>Docker Compose YAML <span class="label-hint">Paste your docker-compose.yml</span></label>
                    <textarea v-model="createLabForm.compose_file" class="form-input compose-textarea" rows="16" placeholder="services:
  target:
    build:
      context: ./containers/target
      dockerfile: Dockerfile
    hostname: target-host
    labels:
      ip_offset: &quot;10&quot;
    restart: unless-stopped"></textarea>
                  </div>
                </div>
              </div>

              <!-- Parsed YAML preview -->
              <div v-if="yamlParsed" class="yaml-preview">
                <div class="yaml-preview__title">Parsed from YAML</div>
                <div class="yaml-preview__grid">
                  <span v-if="yamlParsed.title || yamlParsed.name" class="yaml-preview__tag">{{ yamlParsed.title || yamlParsed.name }}</span>
                  <span v-if="yamlParsed.difficulty" class="yaml-preview__tag">{{ yamlParsed.difficulty }}</span>
                  <span v-if="yamlParsed.category" class="yaml-preview__tag">{{ yamlParsed.category }}</span>
                  <span v-if="yamlParsed.estimated_time || yamlParsed.duration_minutes" class="yaml-preview__tag">{{ yamlParsed.estimated_time || yamlParsed.duration_minutes }} min</span>
                  <span v-if="yamlParsed.flag" class="yaml-preview__tag yaml-preview__tag--flag">Flag detected</span>
                  <span v-if="yamlParsed.visibility" class="yaml-preview__tag">{{ yamlParsed.visibility }}</span>
                  <span v-if="yamlParsed.outcomes_count" class="yaml-preview__tag">{{ yamlParsed.outcomes_count }} outcomes</span>
                  <span v-if="yamlParsed.skills_count" class="yaml-preview__tag">{{ yamlParsed.skills_count }} skills</span>
                  <span v-if="yamlParsed.prerequisites_count" class="yaml-preview__tag">{{ yamlParsed.prerequisites_count }} prerequisites</span>
                  <span v-if="yamlParsed.hints_count" class="yaml-preview__tag">{{ yamlParsed.hints_count }} hints</span>
                  <span v-if="yamlParsed.test_steps_count" class="yaml-preview__tag yaml-preview__tag--test">{{ yamlParsed.test_steps_count }} test steps</span>
                  <span v-if="yamlParsed.scenario" class="yaml-preview__tag">Scenario included</span>
                </div>
              </div>

              <!-- Required overrides for YAML mode -->
              <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.75rem; margin-top: 0.75rem;">
                <div class="form-group">
                  <label>Slug <span class="label-hint">Required</span></label>
                  <input v-model="createLabForm.slug" type="text" class="form-input" placeholder="track-level-num-name" />
                </div>
                <div class="form-group">
                  <label>Level <span class="label-hint">Optional</span></label>
                  <select v-model="createLabForm.level_id" class="form-input">
                    <option :value="null">-- No level --</option>
                    <template v-for="track in curriculumTracks" :key="track.id">
                      <option v-for="level in track.levels" :key="level.id" :value="level.id">
                        {{ track.name }} &rarr; Level {{ level.level_number }}: {{ level.name }}
                      </option>
                    </template>
                  </select>
                </div>
              </div>
            </div>

            <!-- Manual Entry Mode -->
            <div v-if="createLabMode === 'manual'">
              <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.75rem;">
                <div class="form-group">
                  <label>Name</label>
                  <input aria-label="Name" v-model="createLabForm.name" type="text" class="form-input" placeholder="Exercise name" />
                </div>
                <div class="form-group">
                  <label>Slug</label>
                  <input aria-label="Slug" v-model="createLabForm.slug" type="text" class="form-input" placeholder="track-level-num-name" />
                </div>
                <div class="form-group">
                  <label>Difficulty</label>
                  <select aria-label="Difficulty" v-model="createLabForm.difficulty" class="form-input">
                    <option value="beginner">Beginner</option>
                    <option value="intermediate">Intermediate</option>
                    <option value="advanced">Advanced</option>
                  </select>
                </div>
                <div class="form-group">
                  <label>Duration (min)</label>
                  <input aria-label="Duration (min)" v-model.number="createLabForm.duration_minutes" type="number" class="form-input" />
                </div>
                <div class="form-group">
                  <label>Category</label>
                  <input aria-label="Category" v-model="createLabForm.category" type="text" class="form-input" placeholder="enumeration, web, network..." />
                </div>
                <div class="form-group">
                  <label>Visibility</label>
                  <select aria-label="Visibility" v-model="createLabForm.visibility" class="form-input">
                    <option value="public">Public</option>
                    <option value="course">Course Only</option>
                    <option value="draft">Draft</option>
                  </select>
                </div>
                <div class="form-group">
                  <label>Flag</label>
                  <input aria-label="Flag" v-model="createLabForm.flag" type="text" class="form-input" placeholder="OCR{...}" />
                </div>
                <div class="form-group">
                  <label>Level</label>
                  <select aria-label="Level" v-model="createLabForm.level_id" class="form-input">
                    <option :value="null">-- No level --</option>
                    <template v-for="track in curriculumTracks" :key="track.id">
                      <option v-for="level in track.levels" :key="level.id" :value="level.id">
                        {{ track.name }} &rarr; Level {{ level.level_number }}: {{ level.name }}
                      </option>
                    </template>
                  </select>
                </div>
              </div>
              <div class="form-group">
                <label>Description</label>
                <textarea aria-label="Description" v-model="createLabForm.description" class="form-input" rows="2" placeholder="Brief exercise description"></textarea>
              </div>
              <div class="form-group">
                <label>Scenario <span class="label-hint">Immersive narrative shown to students</span></label>
                <textarea v-model="createLabForm.scenario" class="form-input" rows="4" placeholder="You've been hired by ACME Corp to assess..."></textarea>
              </div>
              <div class="form-group">
                <label>Docker Compose YAML</label>
                <textarea aria-label="Docker Compose YAML" v-model="createLabForm.compose_file" class="form-input compose-textarea" rows="8" placeholder="services:
  target:
    build: ..."></textarea>
              </div>
            </div>

            <NiceMappingPicker v-model="createLabForm.nice" />

            <div class="modal-actions">
              <button @click="showCreateLabModal = false" class="btn btn--secondary">Cancel</button>
              <button @click="createNewLab" class="btn btn--success">Create Exercise</button>
            </div>
          </div>
        </div>
      </transition>

      <!-- Edit Exercise Modal (Details + Compose tabs) -->
      <transition name="fade">
        <div v-if="showLabEditModal" class="modal-overlay" v-modal-dialog="showLabEditModal = false" @click.self="showLabEditModal = false">
          <div class="modal modal--large">
            <h3 class="modal-title">Edit Exercise</h3>
            <p class="modal-subtitle">{{ editLab?.name }}</p>
            <div class="lab-edit-tabs">
              <button :class="['lab-edit-tab', { 'lab-edit-tab--active': labEditTab === 'details' }]" @click="labEditTab = 'details'">Details</button>
              <button :class="['lab-edit-tab', { 'lab-edit-tab--active': labEditTab === 'compose' }]" @click="labEditTab = 'compose'">Compose</button>
            </div>
            <div v-if="labEditTab === 'details'" class="form-stack">
              <div class="form-group">
                <label class="form-label">Name</label>
                <input aria-label="Name" v-model="editLab.name" placeholder="Exercise name" class="form-input">
              </div>
              <div class="form-group">
                <label class="form-label">Duration (minutes)</label>
                <input aria-label="Duration (minutes)" v-model="editLab.duration_minutes" type="number" placeholder="60" class="form-input">
              </div>
              <div class="form-group">
                <label class="form-label">Difficulty</label>
                <select aria-label="Difficulty" v-model="editLab.difficulty" class="form-input">
                  <option value="beginner">Beginner</option>
                  <option value="intermediate">Intermediate</option>
                  <option value="advanced">Advanced</option>
                </select>
              </div>
              <div class="form-group">
                <label class="form-label">Track</label>
                <select aria-label="Track" v-model="editTrackId" @change="onEditTrackChange" class="form-input">
                  <option :value="null">Course Assessments (no track)</option>
                  <option v-for="t in trackCatalog" :key="t.id" :value="t.id">{{ t.name }}</option>
                </select>
              </div>
              <div v-if="editTrackId" class="form-group">
                <label class="form-label">Level</label>
                <select aria-label="Level" v-model="editLab.level_id" class="form-input">
                  <option :value="null">Select a level...</option>
                  <option v-for="lv in editLevelOptions" :key="lv.id" :value="lv.id">
                    Level {{ lv.level_number }} - {{ lv.name }}
                  </option>
                </select>
              </div>
              <!-- Answer key. Masked until asked for, so it is not on screen
                   when the admin panel is being projected to a room. -->
              <div class="form-group">
                <label class="form-label">Flag</label>
                <div class="flag-reveal">
                  <button
                    v-if="!revealedFlag"
                    @click="revealFlag(editLab.id)"
                    class="btn btn--secondary btn--sm"
                    :disabled="flagRevealLoading"
                  >{{ flagRevealLoading ? 'Loading...' : 'Reveal flag' }}</button>
                  <template v-else>
                    <code class="flag-reveal__value">{{ revealedFlag.flag || 'not set in lab.yaml' }}</code>
                    <button
                      v-if="revealedFlag.flag"
                      @click="copyFlag"
                      class="btn btn--secondary btn--sm"
                    >{{ flagCopied ? 'Copied' : 'Copy' }}</button>
                    <button @click="revealedFlag = null" class="btn btn--secondary btn--sm">Hide</button>
                  </template>
                </div>
                <p v-if="revealedFlag && revealedFlag.message" class="flag-reveal__note">
                  {{ revealedFlag.message }}
                </p>
                <p v-if="flagRevealError" class="flag-reveal__note flag-reveal__note--error">
                  {{ flagRevealError }}
                </p>
              </div>
              <NiceMappingPicker v-model="editNice" />
            </div>
            <div v-if="labEditTab === 'compose'" class="form-group">
              <label class="form-label">Docker Compose</label>
              <textarea aria-label="Docker Compose" v-model="editLab.compose_file" class="form-input compose-textarea" rows="20" placeholder="docker-compose.yml content"></textarea>
            </div>
            <div class="modal-actions">
              <button @click="showLabEditModal = false" class="btn btn--secondary">Cancel</button>
              <button @click="saveLabEdit" class="btn btn--primary">Save Changes</button>
            </div>
          </div>
        </div>
      </transition>

      <!-- Edit User Modal -->
      <transition name="fade">
        <div v-if="showEditUserModal" class="modal-overlay" v-modal-dialog="closeEditUserModal" @click.self="closeEditUserModal">
          <div
            class="modal modal--large user-modal user-modal--edit"
            role="dialog"
            aria-modal="true"
            aria-labelledby="edit-user-title"
          >
            <header class="user-modal__head user-modal__head--compact">
              <div class="user-modal__identity">
                <span class="user-avatar user-avatar--sm" aria-hidden="true" :title="privacyMode ? 'Privacy mode on' : ''">{{ privacyMode ? '•' : userInitials(editUser) }}</span>
                <div class="user-modal__identity-text">
                  <p class="user-modal__eyebrow">Edit account</p>
                  <h3 id="edit-user-title" class="user-modal__title"><PrivacyText :value="displayName(editUser)" /></h3>
                  <p class="user-modal__handle">
                    @<PrivacyText :value="editUser?.username || ''" fallback="user" />
                    <span v-if="editUser?.email"> · <PrivacyText :value="editUser.email" type="email" /></span>
                  </p>
                </div>
              </div>
              <button
                type="button"
                class="user-modal__close"
                aria-label="Close edit user"
                @click="closeEditUserModal"
              >
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                  <path d="M18 6 6 18M6 6l12 12"/>
                </svg>
              </button>
            </header>

            <form @submit.prevent="saveUserEdits" class="edit-user-form">
              <section class="user-form-section">
                <header class="user-form-section__head">
                  <div>
                    <h4>Identity</h4>
                    <p>How this account appears in courses, reports, and certificates.</p>
                  </div>
                </header>

                <div class="user-form-grid">
                  <div class="form-group">
                    <label for="edit-username">Username</label>
                    <input
                      id="edit-username"
                      v-model="editForm.username"
                      type="text"
                      placeholder="Username"
                      class="form-input"
                      :class="{ 'error': editErrors.username }"
                      autocomplete="username"
                      aria-describedby="edit-username-help"
                    />
                    <p id="edit-username-help" class="user-form-hint">
                      3–50 characters, starting with a letter.
                    </p>
                    <p v-if="editErrors.username" class="error-text">{{ editErrors.username }}</p>
                  </div>

                  <div class="form-group">
                    <label for="edit-email">Email</label>
                    <input
                      id="edit-email"
                      v-model="editForm.email"
                      type="email"
                      placeholder="Email"
                      class="form-input"
                      :class="{ 'error': editErrors.email }"
                      autocomplete="email"
                    />
                    <p v-if="editErrors.email" class="error-text">{{ editErrors.email }}</p>
                  </div>

                  <div class="form-group">
                    <label for="edit-first-name">First name</label>
                    <input
                      id="edit-first-name"
                      v-model="editForm.first_name"
                      type="text"
                      maxlength="80"
                      placeholder="First name"
                      class="form-input"
                      autocomplete="given-name"
                    />
                  </div>

                  <div class="form-group">
                    <label for="edit-last-name">Last name</label>
                    <input
                      id="edit-last-name"
                      v-model="editForm.last_name"
                      type="text"
                      maxlength="80"
                      placeholder="Last name"
                      class="form-input"
                      autocomplete="family-name"
                    />
                  </div>
                </div>
              </section>

              <section class="user-form-section">
                <header class="user-form-section__head">
                  <div>
                    <h4>Access</h4>
                    <p>Role and account state. Changes take effect on the next request.</p>
                  </div>
                </header>

                <div class="user-form-grid user-form-grid--access">
                  <div class="form-group">
                    <label for="edit-role">Role</label>
                    <select id="edit-role" v-model="editForm.role" class="form-select">
                      <option value="student">Student</option>
                      <option value="instructor">Instructor</option>
                      <option value="admin">Admin</option>
                    </select>
                    <p class="user-form-hint">Instructors can author courses and exercises. Admins can manage the platform.</p>
                  </div>
                  <div class="user-form-note">
                    <span class="user-form-note__label">Current state</span>
                    <strong>{{ userAccountStatusLabel(editUser) }}</strong>
                    <span>Approval and activity changes are audited.</span>
                  </div>
                </div>

                <div class="user-toggle-grid">
                  <label class="user-toggle">
                    <input v-model="editForm.is_approved" type="checkbox" class="checkbox-input" />
                    <span>
                      <strong>Approved</strong>
                      <small>Can sign in and join courses.</small>
                    </span>
                  </label>
                  <label class="user-toggle">
                    <input v-model="editForm.is_active" type="checkbox" class="checkbox-input" />
                    <span>
                      <strong>Active</strong>
                      <small>Disabling blocks sign-in without deleting data.</small>
                    </span>
                  </label>
                  <label class="user-toggle">
                    <input v-model="editForm.must_change_password" type="checkbox" class="checkbox-input" />
                    <span>
                      <strong>Force password change</strong>
                      <small>Require a new password at the next sign-in.</small>
                    </span>
                  </label>
                </div>
              </section>

              <section class="user-form-section">
                <header class="user-form-section__head">
                  <div>
                    <h4>Privacy and age</h4>
                    <p>
                      New accounts start private. Age groups control reporting
                      privacy and public visibility. Under-13 accounts require a
                      parental or guardian consent reference.
                    </p>
                  </div>
                </header>

                <div class="user-form-grid">
                  <div class="form-group">
                    <label for="edit-age-band">Age group</label>
                    <select id="edit-age-band" v-model="editForm.age_band" class="form-select">
                      <option :value="null">Not stated</option>
                      <option value="18_plus">18 or older</option>
                      <option value="16_17">16–17</option>
                      <option value="13_15">13–15</option>
                      <option value="under_13">Under 13 (institution-managed)</option>
                    </select>
                    <p class="user-form-hint">
                      Minors are excluded from reports and public leaderboards, and
                      their public certificate verification is forced off.
                    </p>
                  </div>
                  <div class="form-group">
                    <label for="edit-consent-reference">Parental/guardian consent reference</label>
                    <input
                      id="edit-consent-reference"
                      v-model="editForm.parental_consent_reference"
                      type="text"
                      maxlength="255"
                      class="form-input"
                      :class="{ 'error': editErrors.consent }"
                      placeholder="Reference only, never identity documents"
                    />
                    <p v-if="editErrors.consent" class="error-text">{{ editErrors.consent }}</p>
                    <p v-else class="user-form-hint">
                      Required for under-13 accounts. This is an institution
                      reference, not a scan or identity document.
                    </p>
                  </div>
                </div>
              </section>

              <section class="user-form-section user-form-section--danger">
                <header class="user-form-section__head">
                  <div>
                    <h4>Password reset</h4>
                    <p>Privileged recovery action. This is separate from profile edits.</p>
                  </div>
                  <span class="user-form-section__tag">Audited</span>
                </header>

                <div v-if="editingSelf" class="user-security-note">
                  Use <strong>Profile → Security</strong> to change your own password.
                </div>

                <template v-else>
                  <div class="user-reset-warning" role="note">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                      <path d="M12 9v4M12 17h.01"/><path d="M10.3 3.9 2.4 18a2 2 0 0 0 1.7 3h15.8a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"/>
                    </svg>
                    <div>
                      <strong>Resetting this password signs the user out everywhere.</strong>
                      <span>
                        You must re-enter your admin password. The user will be required to choose
                        a new password at the next sign-in.
                      </span>
                    </div>
                  </div>

                  <button
                    v-if="!showPasswordReset"
                    type="button"
                    class="btn btn--secondary user-reset-open"
                    @click="openPasswordReset"
                  >
                    Reset password
                  </button>

                  <div v-else class="user-reset-panel">
                    <div class="user-form-grid">
                      <div class="form-group">
                        <label for="reset-confirm-username">
                          Type <strong><PrivacyText :value="editUser?.username || ''" /></strong> to confirm
                        </label>
                        <input
                          id="reset-confirm-username"
                          v-model="passwordResetForm.confirmUsername"
                          type="text"
                          class="form-input"
                          :class="{ 'error': passwordResetErrors.confirmUsername }"
                          autocomplete="off"
                          spellcheck="false"
                        />
                        <p v-if="passwordResetErrors.confirmUsername" class="error-text">
                          {{ passwordResetErrors.confirmUsername }}
                        </p>
                      </div>

                      <div class="form-group">
                        <label for="reset-admin-password">Your admin password</label>
                        <div class="user-password">
                          <input
                            id="reset-admin-password"
                            v-model="passwordResetForm.adminPassword"
                            :type="showAdminPassword ? 'text' : 'password'"
                            maxlength="128"
                            class="form-input"
                            :class="{ 'error': passwordResetErrors.adminPassword }"
                            autocomplete="current-password"
                          />
                          <button
                            type="button"
                            class="user-password__toggle"
                            :aria-label="showAdminPassword ? 'Hide admin password' : 'Show admin password'"
                            @click="showAdminPassword = !showAdminPassword"
                          >
                            {{ showAdminPassword ? 'Hide' : 'Show' }}
                          </button>
                        </div>
                        <p class="user-form-hint">Re-authentication is required for this action.</p>
                        <p v-if="passwordResetErrors.adminPassword" class="error-text">
                          {{ passwordResetErrors.adminPassword }}
                        </p>
                      </div>
                    </div>

                    <div class="user-form-grid">
                      <div class="form-group">
                        <label for="reset-new-password">New password</label>
                        <div class="user-password">
                          <input
                            id="reset-new-password"
                            v-model="passwordResetForm.newPassword"
                            :type="showResetPassword ? 'text' : 'password'"
                            maxlength="128"
                            class="form-input"
                            :class="{ 'error': passwordResetErrors.newPassword }"
                            autocomplete="new-password"
                          />
                          <button
                            type="button"
                            class="user-password__toggle"
                            :aria-label="showResetPassword ? 'Hide new password' : 'Show new password'"
                            @click="showResetPassword = !showResetPassword"
                          >
                            {{ showResetPassword ? 'Hide' : 'Show' }}
                          </button>
                        </div>
                        <p class="user-form-hint">At least 8 characters with uppercase, lowercase, and a number.</p>
                        <p v-if="passwordResetErrors.newPassword" class="error-text">
                          {{ passwordResetErrors.newPassword }}
                        </p>
                      </div>

                      <div class="form-group">
                        <label for="reset-confirm-password">Confirm new password</label>
                        <div class="user-password">
                          <input
                            id="reset-confirm-password"
                            v-model="passwordResetForm.confirmPassword"
                            :type="showResetConfirmPassword ? 'text' : 'password'"
                            maxlength="128"
                            class="form-input"
                            :class="{ 'error': passwordResetErrors.confirmPassword }"
                            autocomplete="new-password"
                          />
                          <button
                            type="button"
                            class="user-password__toggle"
                            :aria-label="showResetConfirmPassword ? 'Hide password confirmation' : 'Show password confirmation'"
                            @click="showResetConfirmPassword = !showResetConfirmPassword"
                          >
                            {{ showResetConfirmPassword ? 'Hide' : 'Show' }}
                          </button>
                        </div>
                        <p v-if="passwordResetErrors.confirmPassword" class="error-text">
                          {{ passwordResetErrors.confirmPassword }}
                        </p>
                      </div>
                    </div>

                    <label class="user-toggle user-toggle--wide">
                      <input
                        v-model="passwordResetForm.mustChangePassword"
                        type="checkbox"
                        class="checkbox-input"
                      />
                      <span>
                        <strong>Require a password change at next sign-in</strong>
                        <small>Recommended. The temporary password is not shown again after this action.</small>
                      </span>
                    </label>

                    <p v-if="passwordResetMessage" class="success-message" role="status">
                      {{ passwordResetMessage }}
                    </p>

                    <div class="user-reset-actions">
                      <button type="button" class="btn btn--secondary" @click="cancelPasswordReset">
                        Cancel
                      </button>
                      <button
                        type="button"
                        class="btn btn--danger"
                        :disabled="passwordResetLoading"
                        @click="submitPasswordReset"
                      >
                        {{ passwordResetLoading ? 'Resetting...' : 'Reset password' }}
                      </button>
                    </div>
                  </div>

                  <p v-if="!showPasswordReset && passwordResetMessage" class="success-message" role="status">
                    {{ passwordResetMessage }}
                  </p>
                </template>
              </section>

              <p v-if="editErrorMessage" class="error-message" role="alert">{{ editErrorMessage }}</p>
              <p v-if="editSuccessMessage" class="success-message" role="status">{{ editSuccessMessage }}</p>

              <footer class="user-modal__foot user-modal__foot--sticky">
                <p>Changes are audited. The user is not notified automatically.</p>
                <div class="user-modal__foot-actions">
                  <button type="button" @click="closeEditUserModal" class="btn btn--secondary">Cancel</button>
                  <button type="submit" :disabled="editLoading" class="btn btn--primary">
                    <span v-if="editLoading">Saving...</span>
                    <span v-else>Save changes</span>
                  </button>
                </div>
              </footer>
            </form>
          </div>
        </div>
      </transition>


      <!-- User Details Modal -->
      <transition name="fade">
        <div v-if="showUserDetailsModal" class="modal-overlay" v-modal-dialog="showUserDetailsModal = false" @click.self="showUserDetailsModal = false">
          <div
            class="modal modal--xlarge user-modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="user-details-title"
          >
            <header class="user-modal__head">
              <div class="user-modal__identity">
                <span class="user-avatar" aria-hidden="true" :title="privacyMode ? 'Privacy mode on' : ''">{{ privacyMode ? '•' : userInitials(userDetails) }}</span>
                <div class="user-modal__identity-text">
                  <p class="user-modal__eyebrow">Account record</p>
                  <h3 id="user-details-title" class="user-modal__title"><PrivacyText :value="displayName(userDetails)" /></h3>
                  <p class="user-modal__handle">
                    @<PrivacyText :value="userDetails?.username || ''" fallback="loading" />
                    <span v-if="userDetails?.email"> · <PrivacyText :value="userDetails.email" type="email" /></span>
                  </p>
                  <div v-if="userDetails" class="user-modal__badges">
                    <span class="status-badge" :class="userRoleBadgeClass(userDetails)">
                      {{ userRoleLabel(userDetails) }}
                    </span>
                    <span class="status-badge" :class="userAccountBadgeClass(userDetails)">
                      {{ userAccountStatusLabel(userDetails) }}
                    </span>
                    <span
                      class="status-badge"
                      :class="userDetails.vpn_registered ? 'status-badge--approved' : 'status-badge--pending'"
                    >
                      {{ userDetails.vpn_registered ? 'VPN ready' : 'VPN not set up' }}
                    </span>
                    <span v-if="userDetails.must_change_password" class="status-badge status-badge--pending">
                      Password change required
                    </span>
                  </div>
                </div>
              </div>
              <div class="user-modal__head-actions">
                <button
                  v-if="userDetails"
                  type="button"
                  class="btn btn--secondary btn--sm"
                  @click="openEditUserFromDetails"
                >
                  Edit user
                </button>
                <button
                  type="button"
                  class="user-modal__close"
                  aria-label="Close user details"
                  @click="showUserDetailsModal = false"
                >
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                    <path d="M18 6 6 18M6 6l12 12"/>
                  </svg>
                </button>
              </div>
            </header>

            <div v-if="loadingUserDetails" class="user-modal__loading" aria-live="polite">
              <div class="user-skeleton user-skeleton--hero"></div>
              <div class="user-skeleton-row">
                <div class="user-skeleton"></div>
                <div class="user-skeleton"></div>
                <div class="user-skeleton"></div>
                <div class="user-skeleton"></div>
              </div>
              <div class="user-skeleton user-skeleton--table"></div>
            </div>

            <div v-else-if="!userDetails" class="user-empty">
              <p>Could not load this account record.</p>
              <button type="button" class="btn btn--secondary btn--sm" @click="openUserDetailsModal(userIdBeingViewed)">
                Try again
              </button>
            </div>

            <div v-else class="user-details-content">
              <section class="user-stat-row" aria-label="Learning summary">
                <article class="user-stat">
                  <span class="user-stat__icon user-stat__icon--accent" aria-hidden="true">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M4 5h16v14H4z"/><path d="M8 9h8M8 13h5"/>
                    </svg>
                  </span>
                  <div>
                    <span class="user-stat__label">Exercises completed</span>
                    <strong class="user-stat__value">{{ userDetails.total_labs_completed }}</strong>
                    <span class="user-stat__hint">{{ userTrackCount }} track{{ userTrackCount === 1 ? '' : 's' }} covered</span>
                  </div>
                </article>
                <article class="user-stat">
                  <span class="user-stat__icon user-stat__icon--warning" aria-hidden="true">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M12 3v4M12 17v4M3 12h4M17 12h4"/><circle cx="12" cy="12" r="4"/>
                    </svg>
                  </span>
                  <div>
                    <span class="user-stat__label">Flag attempts</span>
                    <strong class="user-stat__value">{{ userDetails.total_flag_attempts }}</strong>
                    <span class="user-stat__hint">Across this account</span>
                  </div>
                </article>
                <article class="user-stat">
                  <span class="user-stat__icon user-stat__icon--success" aria-hidden="true">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M9 18h6M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12c.5.5 1 1.2 1 2h6c0-.8.5-1.5 1-2A7 7 0 0 0 12 2Z"/>
                    </svg>
                  </span>
                  <div>
                    <span class="user-stat__label">Hints used</span>
                    <strong class="user-stat__value">{{ userDetails.total_hints_used }}</strong>
                    <span class="user-stat__hint">{{ userHintsPerCompletion }} per completion</span>
                  </div>
                </article>
                <article class="user-stat">
                  <span class="user-stat__icon user-stat__icon--purple" aria-hidden="true">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>
                    </svg>
                  </span>
                  <div>
                    <span class="user-stat__label">Avg. time</span>
                    <strong class="user-stat__value">
                      {{ userDetails.average_time_per_lab ? `${userDetails.average_time_per_lab} min` : '—' }}
                    </strong>
                    <span class="user-stat__hint">Per completed exercise</span>
                  </div>
                </article>
              </section>

              <div class="user-details-grid">
                <section class="user-panel">
                  <header class="user-panel__head">
                    <div>
                      <h4>Account</h4>
                      <p>Identity, access, and sign-in state.</p>
                    </div>
                  </header>
                  <dl class="user-facts">
                    <div class="user-fact">
                      <dt>Username</dt>
                      <dd><PrivacyText :value="userDetails.username" /></dd>
                    </div>
                    <div v-if="userDetails.first_name || userDetails.last_name" class="user-fact">
                      <dt>Name</dt>
                      <dd><PrivacyText :value="[userDetails.first_name, userDetails.last_name].filter(Boolean).join(' ')" /></dd>
                    </div>
                    <div class="user-fact">
                      <dt>Email</dt>
                      <dd class="user-fact__wrap"><PrivacyText :value="userDetails.email" type="email" /></dd>
                    </div>
                    <div v-if="userDetails.student_id" class="user-fact">
                      <dt>Student ID</dt>
                      <dd><PrivacyText :value="userDetails.student_id" /></dd>
                    </div>
                    <div class="user-fact">
                      <dt>Role</dt>
                      <dd>
                        <span class="status-badge" :class="userRoleBadgeClass(userDetails)">
                          {{ userRoleLabel(userDetails) }}
                        </span>
                      </dd>
                    </div>
                    <div class="user-fact">
                      <dt>Account created</dt>
                      <dd>{{ formatDate(userDetails.created_at) }}</dd>
                    </div>
                    <div class="user-fact">
                      <dt>Last sign-in</dt>
                      <dd>{{ userDetails.last_login_at ? formatDate(userDetails.last_login_at) : 'No sign-in recorded' }}</dd>
                    </div>
                    <div class="user-fact">
                      <dt>Password</dt>
                      <dd>{{ userDetails.must_change_password ? 'Change required at next sign-in' : 'Set by the user' }}</dd>
                    </div>
                    <div class="user-fact">
                      <dt>VPN</dt>
                      <dd>{{ userDetails.vpn_registered ? 'Registered' : 'Not registered' }}</dd>
                    </div>
                  </dl>
                </section>

                <section class="user-panel">
                  <header class="user-panel__head">
                    <div>
                      <h4>Active sessions</h4>
                      <p>Running lab environments for this account.</p>
                    </div>
                    <span class="user-panel__count">{{ userDetails.active_sessions?.length || 0 }}</span>
                  </header>
                  <div v-if="userDetails.active_sessions && userDetails.active_sessions.length" class="user-session-list">
                    <article v-for="session in userDetails.active_sessions" :key="session.id" class="user-session">
                      <div class="user-session__top">
                        <strong>{{ session.lab_name }}</strong>
                        <span class="session-status session-status--running">{{ session.status }}</span>
                      </div>
                      <div class="user-session__meta">
                        <span>Started {{ formatDate(session.started_at) }}</span>
                        <span v-if="session.expires_at">Expires {{ formatDate(session.expires_at) }}</span>
                        <span v-if="session.targets?.length">{{ session.targets.length }} target{{ session.targets.length === 1 ? '' : 's' }}</span>
                      </div>
                    </article>
                  </div>
                  <div v-else class="user-panel__empty">
                    <p>No active lab sessions.</p>
                    <span>The account is not consuming a lab slot right now.</span>
                  </div>
                </section>
              </div>

              <section class="user-panel">
                <header class="user-panel__head user-panel__head--stack">
                  <div>
                    <h4>Completed exercises</h4>
                    <p>
                      {{ filteredUserCompletions.length }} of {{ userDetails.completions?.length || 0 }} shown
                    </p>
                  </div>
                  <label class="user-search">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                      <circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>
                    </svg>
                    <input
                      v-model="userCompletionFilter"
                      type="search"
                      placeholder="Filter by exercise or track"
                      aria-label="Filter completed exercises"
                    />
                  </label>
                </header>

                <div v-if="!userDetails.completions || userDetails.completions.length === 0" class="user-empty user-empty--inline">
                  <p>No exercises completed yet.</p>
                  <span>Completion evidence appears here after the first successful flag.</span>
                </div>
                <div v-else-if="filteredUserCompletions.length === 0" class="user-empty user-empty--inline">
                  <p>No exercises match “{{ userCompletionFilter }}”.</p>
                  <button type="button" class="user-link-btn" @click="userCompletionFilter = ''">Clear filter</button>
                </div>
                <div v-else class="table-container">
                  <table class="data-table user-completions-table">
                    <thead>
                      <tr>
                        <th scope="col">Exercise</th>
                        <th scope="col">Track / level</th>
                        <th scope="col">Completed</th>
                        <th scope="col">Attempts</th>
                        <th scope="col">Hints</th>
                        <th scope="col">Time</th>
                        <th class="cell-actions">Action</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-for="completion in filteredUserCompletions" :key="completion.lab_id">
                        <td class="cell-primary">{{ completion.lab_name }}</td>
                        <td>
                          <span class="user-track">{{ completion.track_name || 'Uncategorised' }}</span>
                          <small v-if="completion.level_number" class="user-level">Level {{ completion.level_number }}</small>
                        </td>
                        <td>{{ formatDate(completion.completed_at) }}</td>
                        <td>{{ completion.attempts }}</td>
                        <td>{{ completion.hints_used }}</td>
                        <td>{{ completion.time_spent_minutes ? `${completion.time_spent_minutes} min` : '—' }}</td>
                        <td class="cell-actions">
                          <button
                            type="button"
                            @click="resetLabForUser(userDetails.id, completion.lab_id, completion.lab_name)"
                            class="btn btn--secondary btn--sm"
                            :disabled="resettingLab"
                            title="Reset this exercise for the user"
                          >
                            Reset
                          </button>
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </section>
            </div>

            <footer class="user-modal__foot">
              <p>Read-only account preview. Resetting an exercise requires confirmation.</p>
              <button type="button" @click="showUserDetailsModal = false" class="btn btn--secondary">Close</button>
            </footer>
          </div>
        </div>
      </transition>

      <!-- Launch As Student Modal -->
      <transition name="fade">
        <div v-if="showLaunchAsModal" class="modal-overlay" v-modal-dialog="showLaunchAsModal = false" @click.self="showLaunchAsModal = false">
          <div class="modal">
            <h3 class="modal-title">Launch Lab As Student</h3>
            <p class="modal-subtitle">Start a lab environment under a student's account. The session will be marked as admin-initiated and your RangeBox will be bridged to their network.</p>

            <div class="form-group">
              <label class="form-label">Student</label>
              <select aria-label="Student" v-model="launchAsForm.userId" class="form-input">
                <option value="">Select a student...</option>
                <option
                  v-for="u in launchAsStudentList"
                  :key="u.id"
                  :value="u.id"
                >{{ maskUsername(u.username) }} ({{ maskEmail(u.email) }})</option>
              </select>
            </div>

            <div class="form-group">
              <label class="form-label">Lab Exercise</label>
              <select aria-label="Lab Exercise" v-model="launchAsForm.labSlug" class="form-input">
                <option value="">Select a lab...</option>
                <option
                  v-for="l in launchAsLabList"
                  :key="l.slug"
                  :value="l.slug"
                >{{ l.name }}</option>
              </select>
            </div>

            <div v-if="launchAsError" class="alert alert--error" style="margin-bottom: 1rem;">
              {{ launchAsError }}
            </div>

            <div class="modal-actions">
              <button @click="showLaunchAsModal = false" class="btn btn--secondary">Cancel</button>
              <button
                @click="launchAsStudent"
                class="btn impersonate-btn"
                :disabled="!launchAsForm.userId || !launchAsForm.labSlug || launchAsLoading"
                style="background: rgba(139, 92, 246, 0.15); border: 1px solid var(--purple); color: var(--purple);"
              >
                {{ launchAsLoading ? 'Launching...' : 'Launch' }}
              </button>
            </div>
          </div>
        </div>
      </transition>
    </div>
  </div>
</template>

<script setup>
import InfoTip from '../components/InfoTip.vue'
import CopyCode from '../components/CopyCode.vue'
import Toast, { showToast } from '../components/Toast.vue'
import PrivacyText from '../components/PrivacyText.vue'
import MobileEfficiencyNotice from '../components/MobileEfficiencyNotice.vue'
import HaStatusCard from '../components/HaStatusCard.vue'
import InstanceStatusCard from '../components/InstanceStatusCard.vue'
import { getUserTimeZone } from '../utils/timezone'
import { safeHttpUrl } from '../utils/url'
import { requireExportReason } from '../utils/exportReason'
import { downloadBlob, filenameFromDisposition } from '../utils/download'
import { ref, reactive, onMounted, onUnmounted, computed, watch, nextTick, defineAsyncComponent } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from '../api/axios'
import { useModules } from '../composables/useModules'
import { usePrivacy } from '../composables/usePrivacy'

// Admin tabs and side panels load on demand. Keeping them out of the initial
// admin chunk is the difference between a usable console on a laptop and a
// several-hundred-kilobyte download before the first tab paints.
const AdminPendingTab = defineAsyncComponent(() => import('../components/AdminPendingTab.vue'))
const AdminAttentionPanel = defineAsyncComponent(() => import('../components/AdminAttentionPanel.vue'))
const AchievementStudio = defineAsyncComponent(() => import('../components/AchievementStudio.vue'))
const QuestionBankAdmin = defineAsyncComponent(() => import('../components/QuestionBankAdmin.vue'))
const SupportQueue = defineAsyncComponent(() => import('../components/SupportQueue.vue'))
const IdentityProvidersPanel = defineAsyncComponent(() => import('../components/IdentityProvidersPanel.vue'))
const OpenBadgesPanel = defineAsyncComponent(() => import('../components/OpenBadgesPanel.vue'))
const AuditHistory = defineAsyncComponent(() => import('../components/AuditHistory.vue'))
const LtiPlatformsPanel = defineAsyncComponent(() => import('../components/LtiPlatformsPanel.vue'))
const SecurityCenter = defineAsyncComponent(() => import('../components/SecurityCenter.vue'))
const NiceMappingPicker = defineAsyncComponent(() => import('../components/NiceMappingPicker.vue'))

const route = useRoute()
const router = useRouter()
const { privacyMode, maskUsername, maskEmail, togglePrivacy, setAdminPrivacyDefault } = usePrivacy()

const legacyTabMap = { sessions: 'monitoring', vpn: 'monitoring', activity: 'monitoring', labs: 'exercises', curriculum: 'exercises', tester: 'system' }
const legacySubTabMap = { sessions: 'sessions', vpn: 'vpn', activity: 'activity', labs: 'manage', curriculum: 'tracks' }
const validTabs = ['attention', 'users', 'pending', 'courses', 'exercises', 'quality', 'monitoring', 'security', 'settings', 'system']

const monitoringSubTab = ref('sessions')

// Stress Tester state
const stressLevel = ref(1)
const stressUsers = ref(45)
const stressConcurrentSpawns = ref(5)
const stressRunning = ref(false)
const stressRunId = ref(null)
const stressSections = ref([])
const stressResults = ref(null)
const stressTerminalRef = ref(null)
const stressProgressCompleted = ref(0)
const stressProgressTotal = ref(0)
const stressPhase = ref(null)

const serverResources = ref(null)
// CPU: actual load as percentage of total cores
const cpuUsagePct = computed(() => {
  if (!serverResources.value || !serverResources.value.host_cpu_cores) return 0
  return Math.min(100, Math.round(serverResources.value.host_load_1m / serverResources.value.host_cpu_cores * 100))
})
// RAM: actual used memory as percentage of total
const ramUsagePct = computed(() => {
  if (!serverResources.value || !serverResources.value.host_ram_gb) return 0
  const used = serverResources.value.host_ram_gb - serverResources.value.host_available_ram_gb
  return Math.min(100, Math.round(used / serverResources.value.host_ram_gb * 100))
})
const cpuBarClass = computed(() => cpuUsagePct.value > 80 ? 'resource-summary__bar--warn' : cpuUsagePct.value > 50 ? 'resource-summary__bar--mid' : 'resource-summary__bar--ok')
const ramBarClass = computed(() => ramUsagePct.value > 85 ? 'resource-summary__bar--warn' : ramUsagePct.value > 65 ? 'resource-summary__bar--mid' : 'resource-summary__bar--ok')
const provisionRunning = ref(false)
const provisionRunId = ref(null)
const setupRunningVms = ref(new Set())
const provisionVmName = ref('')
const provisionStep = ref(0)
const provisionStepLabel = ref('')
const provisionSections = ref([])
const provisionTerminalRef = ref(null)

// Multi-terminal state: each VM gets its own terminal panel
// Key = vm container name, value = { displayName, runId, status, step, totalSteps, stepLabel, lines, eventSource }
const vmTerminals = ref({})
const vmTerminalRefs = ref({})
const showVmLogsModal = ref(false)
const vmLogsName = ref('')
const vmLogsContent = ref('')

const soImport = ref({ building: false, running: false, iso_default: '' })
const soIso = ref('')
const soFlyoutOpen = ref(false)
const soBusy = ref(false)
const fetchSoStatus = async () => {
  try {
    const { data } = await axios.get('/admin/so-import/status')
    soImport.value = data
    if (!soIso.value) soIso.value = data.iso_default || ''
  } catch (e) { /* not a SOC edition */ }
}
const openSoSetup = () => {
  soFlyoutOpen.value = true
  // Auto-populate with the backend's default (a discovered ISO, an env override,
  // or a suggested path) so the operator can accept it as-is or pick another.
  fetchSoStatus().then(() => {
    if (!soIso.value) soIso.value = soImport.value.iso_default || ''
  })
}

const buildStartedAt = reactive({})
const nowTick = ref(Date.now())
let _buildTicker = null
function _buildPhase(name, phases) {
  const term = vmTerminals.value[name]
  const text = ((term && term.lines) ? term.lines : []).map(l => (l && l.message) ? l.message : '').join('\n')
  let idx = 0
  for (let i = phases.length - 1; i >= 0; i--) { if (phases[i].re.test(text)) { idx = i; break } }
  return { ...phases[idx], index: idx }
}
function buildElapsed(name) {
  const start = buildStartedAt[name]
  if (!start) return ''
  const s = Math.max(0, Math.floor((nowTick.value - start) / 1000))
  return `${Math.floor(s / 60)}m ${String(s % 60).padStart(2, '0')}s`
}
watch(() => soImport.value.building, (b) => {
  if (b && !buildStartedAt['so-import']) buildStartedAt['so-import'] = Date.now()
  if (!b) delete buildStartedAt['so-import']
  // Only tick while a build is actually running; an always-on 1s timer on the
  // already-large Admin chunk is wasted work when nothing is building.
  if (b && !_buildTicker) {
    _buildTicker = setInterval(() => { nowTick.value = Date.now() }, 1000)
  } else if (!b && _buildTicker) {
    clearInterval(_buildTicker)
    _buildTicker = null
  }
})
onUnmounted(() => {
  if (_buildTicker) {
    clearInterval(_buildTicker)
    _buildTicker = null
  }
})

// VM Definition CRUD state
const vmDefinitions = ref([])
const showVmDefPanel = ref(false)
const editingVmDefId = ref(null)
const editingVmIsActive = ref(false)
const vmDefSaving = ref(false)
const vmDefForm = reactive({
  container_name: '',
  display_name: '',
  description: '',
  vm_type: 'windows',
  os_version: '',
  image: '',
  ram: '4G',
  cpu_cores: '2',
  subnet: '',
  forward_ports: '',
  local_iso: '',
  setup_script: '',
  setup_script_container_path: '',
  shared_volume_host: '',
  shared_volume_container: '/storage/shared',
  two_phase: false,
  committed_tag: 'configured',
  winrm_user: '',
  winrm_pass: '',
  docker_command: '',
  environment_vars: '',
  extra_volumes: '',
  extra_cap_add: '',
  health_check_port: null,
  is_enabled: true,
})

const exercisesSubTab = ref('manage')
const systemSubTab = ref('health')

// Workbook management state
const workbookChapters = ref([])
const workbookChaptersLoading = ref(false)
const workbookUploading = ref(false)
const workbookBuilding = ref(false)
const workbookUploadDir = ref('')
const workbookUploadSection = ref('Course Weekly Challenges')
const workbookFile = ref(null)
const workbookFileInput = ref(null)
const workbookUploadResult = ref(null)
const workbookBuildResult = ref(null)
const expandedChapter = ref(null)

function handleWorkbookFileSelect(e) {
  workbookFile.value = e.target.files?.[0] || null
}

function toggleChapterExpand(dir) {
  expandedChapter.value = expandedChapter.value === dir ? null : dir
}

async function loadWorkbookChapters() {
  workbookChaptersLoading.value = true
  try {
    const res = await axios.get('/api/admin/workbook/chapters')
    workbookChapters.value = res.data
  } catch (e) {
    console.error('Failed to load workbook chapters:', e)
    workbookChapters.value = []
  } finally {
    workbookChaptersLoading.value = false
  }
}

async function uploadWorkbook() {
  if (!workbookFile.value || !workbookUploadDir.value) return
  workbookUploading.value = true
  workbookUploadResult.value = null
  workbookBuildResult.value = null
  try {
    const form = new FormData()
    form.append('file', workbookFile.value)
    form.append('chapter_dir', workbookUploadDir.value)
    form.append('section_name', workbookUploadSection.value)
    form.append('auto_build', 'true')
    const res = await axios.post('/api/admin/workbook/upload', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    workbookUploadResult.value = res.data
    // Reset file input
    workbookFile.value = null
    if (workbookFileInput.value) workbookFileInput.value.value = ''
    await loadWorkbookChapters()
  } catch (e) {
    workbookUploadResult.value = { warnings: [e.response?.data?.detail || e.message] }
  } finally {
    workbookUploading.value = false
  }
}

async function triggerWorkbookBuild() {
  workbookBuilding.value = true
  workbookBuildResult.value = null
  workbookUploadResult.value = null
  try {
    const res = await axios.post('/api/admin/workbook/build')
    workbookBuildResult.value = res.data
  } catch (e) {
    workbookBuildResult.value = { success: false, output: e.response?.data?.detail || e.message, duration_seconds: 0 }
  } finally {
    workbookBuilding.value = false
  }
}

async function deleteWorkbookChapter(dir) {
  if (!confirm(`Delete chapter "${dir}" and all its files? This cannot be undone.`)) return
  try {
    await axios.delete(`/api/admin/workbook/chapter/${encodeURIComponent(dir)}`)
    await loadWorkbookChapters()
  } catch (e) {
    // Was a bare alert(), which threw at runtime because the old local
    // `alert` reactive shadowed window.alert in this scope.
    showAlert('Delete failed: ' + (e.response?.data?.detail || e.message), 'error')
  }
}

function resolveTab(tab) {
  if (tab && legacyTabMap[tab]) {
    if (tab === 'sessions' || tab === 'vpn' || tab === 'activity') monitoringSubTab.value = legacySubTabMap[tab]
    if (tab === 'labs' || tab === 'curriculum') exercisesSubTab.value = legacySubTabMap[tab]
    if (tab === 'tester') systemSubTab.value = 'tester'
    return legacyTabMap[tab]
  }
  return tab
}

const initTab = resolveTab(route.query.tab)
const activeTab = ref(validTabs.includes(initTab) ? initTab : 'attention')

// Sync tab from route query param (e.g. /admin?tab=labs)
watch(() => route.query.tab, (newTab) => {
  const resolved = resolveTab(newTab)
  if (resolved && validTabs.includes(resolved)) {
    activeTab.value = resolved
  }
})
const stats = ref({ total_users: 0, pending_users: 0, locked_users: 0, active_labs: 0, vpn_registered: 0 })
const statsLoaded = ref(false)

// --- Release 6 competency coverage ---
const competencyCoverage = ref(null)
const competencyCoverageLoading = ref(false)
const competencyCoverageError = ref('')

const fetchCompetencyCoverage = async () => {
  competencyCoverageLoading.value = true
  competencyCoverageError.value = ''
  try {
    const { data } = await axios.get('/admin/competency-coverage')
    competencyCoverage.value = data
  } catch (error) {
    competencyCoverageError.value = error.response?.data?.detail || 'Could not load competency coverage.'
  } finally {
    competencyCoverageLoading.value = false
  }
}

watch(activeTab, (tab) => {
  if (tab === 'quality' && !competencyCoverage.value) fetchCompetencyCoverage()
}, { immediate: true })

const adminTabs = computed(() => [
  { key: 'attention', label: 'Needs attention' },
  { key: 'users', label: 'Users', count: stats.value.total_users || null },
  { key: 'pending', label: 'Pending', count: stats.value.pending_users || null },
  { key: 'courses', label: 'Course catalogue', count: adminCourses.value.length || null },
  { key: 'exercises', label: 'Exercise library' },
  { key: 'quality', label: 'Content quality' },
  { key: 'monitoring', label: 'Sessions & activity', count: stats.value.active_labs || null },
  { key: 'security', label: 'Security' },
  { key: 'system', label: 'System health' },
  { key: 'settings', label: 'Platform settings' },
])

const adminTabGroups = computed(() => {
  const byKey = Object.fromEntries(adminTabs.value.map((tab) => [tab.key, tab]))
  return [
    { label: 'Overview', tabs: [byKey.attention].filter(Boolean) },
    { label: 'People', tabs: [byKey.users, byKey.pending].filter(Boolean) },
    { label: 'Learning', tabs: [byKey.courses, byKey.exercises, byKey.quality].filter(Boolean) },
    { label: 'Operations', tabs: [byKey.monitoring, byKey.security, byKey.system].filter(Boolean) },
    { label: 'Configuration', tabs: [byKey.settings].filter(Boolean) },
  ]
})

function selectAdminTab(tab) {
  activeTab.value = tab
  if (route.query.tab !== tab) {
    router.replace({ query: { ...route.query, tab } })
  }
}

function openHealth() {
  selectAdminTab('system')
  systemSubTab.value = 'health'
  fetchInstanceIdentity()
  fetchHaStatus()
}

function openIntegrity() {
  selectAdminTab('system')
  systemSubTab.value = 'integrity'
  fetchDataIntegrity()
}

function openPending() {
  selectAdminTab('pending')
}

function openLockedUsers() {
  userStatusFilter.value = 'locked'
  selectAdminTab('users')
}

function openActiveLabs() {
  selectAdminTab('monitoring')
  monitoringSubTab.value = 'sessions'
}

function openVpnPeers() {
  selectAdminTab('monitoring')
  monitoringSubTab.value = 'vpn'
}
const users = ref([])
const pendingUsers = ref([])
const userSearch = ref('')
const userStatusFilter = ref('')
const userRoleFilter = ref('')
const userLoginFilter = ref('')
const userVpnFilter = ref('')
const userSort = ref('attention')
const userPage = ref(1)
const usersPerPage = 25
const showUserTransfer = ref(false)
const userExportIncludeAvatars = ref(false)
const userExportReason = ref('')
const userExporting = ref(false)
const userImportFile = ref(null)
const userImportFileName = ref('')
const userImportUpdate = ref(false)
const userImportBusy = ref(false)
const userImportDryRun = ref(true)
const userImportResult = ref(null)
const newRegistrations = ref([])
const registrationPollReady = ref(false)
let registrationPollTimer = null
let registrationPollInFlight = false
const REGISTRATION_POLL_MS = 30000

const sortPendingUsers = (list) => [...list].sort((a, b) =>
  (a.username || '').toLocaleLowerCase().localeCompare((b.username || '').toLocaleLowerCase())
)

const newRegistrationHasPending = computed(() =>
  newRegistrations.value.some(u => !u.is_approved)
)

const newRegistrationSummary = computed(() => {
  const names = newRegistrations.value.slice(0, 3).map(u => maskUsername(u.username))
  const extra = newRegistrations.value.length - names.length
  return names.join(', ') + (extra > 0 ? ` and ${extra} more` : '')
})

const syncNewRegistrationsFromUsers = () => {
  if (!newRegistrations.value.length) return
  const byId = new Map(users.value.map(u => [u.id, u]))
  newRegistrations.value = newRegistrations.value
    .map(u => byId.get(u.id))
    .filter(Boolean)
}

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
  let list = users.value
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
const labs = ref([])
const activeSessions = ref([])
const sessionHistory = ref([])
const sessionsHealth = ref({ total_sessions: 0, sessions: [] })
const loadingHealth = ref(false)
const vpnPeers = ref([])
const vpnStatus = ref({ registered_count: 0, unregistered_count: 0, registered: [], unregistered: [] })
const vpnTimeRange = ref('24h')
const vpnCustomStart = ref('')
const vpnCustomEnd = ref('')

const sessionsTimeRange = ref('24h')
const sessionsCustomStart = ref('')
const sessionsCustomEnd = ref('')
const sessionHistoryPage = ref(1)
const sessionHistoryTotal = ref(0)
const sessionHistoryPages = ref(0)
const sessionHistoryLoading = ref(false)

const activityTimeRange = ref('')
const activityCustomStart = ref('')
const activityCustomEnd = ref('')

const sortByHandshakeDesc = (peers) => {
  return [...peers].sort((a, b) => {
    const tsA = a.last_handshake_raw ? new Date(a.last_handshake_raw).getTime() : 0
    const tsB = b.last_handshake_raw ? new Date(b.last_handshake_raw).getTime() : 0
    return tsB - tsA
  })
}

const filteredVpnPeers = computed(() => {
  if (!vpnPeers.value.length) return vpnPeers.value
  if (vpnTimeRange.value === '') return sortByHandshakeDesc(vpnPeers.value)
  const now = new Date()
  let cutoff = null
  switch (vpnTimeRange.value) {
    case '1h': cutoff = new Date(now.getTime() - 60 * 60 * 1000); break
    case '6h': cutoff = new Date(now.getTime() - 6 * 60 * 60 * 1000); break
    case '24h': cutoff = new Date(now.getTime() - 24 * 60 * 60 * 1000); break
    case '7d': cutoff = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000); break
    case 'custom': {
      const s = vpnCustomStart.value ? new Date(vpnCustomStart.value) : null
      const e = vpnCustomEnd.value ? new Date(vpnCustomEnd.value) : now
      return sortByHandshakeDesc(vpnPeers.value.filter(p => {
        if (!p.last_handshake_raw) return false
        const hs = new Date(p.last_handshake_raw)
        return (!s || hs >= s) && hs <= e
      }))
    }
    default: return sortByHandshakeDesc(vpnPeers.value)
  }
  return sortByHandshakeDesc(vpnPeers.value.filter(p => {
    if (!p.last_handshake_raw) return false
    return new Date(p.last_handshake_raw) >= cutoff
  }))
})

// Client-side pagination for the VPN peers table (mirrors the users table), so
// a large fleet does not render every row into the DOM at once.
const vpnPage = ref(1)
const vpnPerPage = 25
const vpnTotalPages = computed(() => Math.ceil(filteredVpnPeers.value.length / vpnPerPage))
const paginatedVpnPeers = computed(() => {
  const start = (vpnPage.value - 1) * vpnPerPage
  return filteredVpnPeers.value.slice(start, start + vpnPerPage)
})
watch([vpnTimeRange], () => { vpnPage.value = 1 })

// Same for the admin exercise list.
const labPage = ref(1)
const labsPerPage = 25
const labTotalPages = computed(() => Math.ceil(adminFilteredLabs.value.length / labsPerPage))
const paginatedAdminLabs = computed(() => {
  const start = (labPage.value - 1) * labsPerPage
  return adminFilteredLabs.value.slice(start, start + labsPerPage)
})
// The reset watcher lives with the filter refs further down, because watch()
// evaluates its source array immediately and those refs are declared later.

const filteredSessionHistory = computed(() => {
  if (sessionsTimeRange.value === '' || !sessionHistory.value.length) return sessionHistory.value
  const now = new Date()
  let cutoff = null
  switch (sessionsTimeRange.value) {
    case '1h': cutoff = new Date(now.getTime() - 60 * 60 * 1000); break
    case '6h': cutoff = new Date(now.getTime() - 6 * 60 * 60 * 1000); break
    case '24h': cutoff = new Date(now.getTime() - 24 * 60 * 60 * 1000); break
    case '7d': cutoff = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000); break
    case 'custom': {
      const s = sessionsCustomStart.value ? new Date(sessionsCustomStart.value) : null
      const e = sessionsCustomEnd.value ? new Date(sessionsCustomEnd.value) : now
      return sessionHistory.value.filter(sess => {
        if (!sess.started_at) return false
        const dt = new Date(sess.started_at)
        return (!s || dt >= s) && dt <= e
      })
    }
    default: return sessionHistory.value
  }
  return sessionHistory.value.filter(sess => {
    if (!sess.started_at) return false
    return new Date(sess.started_at) >= cutoff
  })
})

function getTimeRangeDates(rangeVal, customStart, customEnd) {
  const now = new Date()
  let start = null, end = null
  switch (rangeVal) {
    case '1h': start = new Date(now.getTime() - 60 * 60 * 1000).toISOString(); break
    case '6h': start = new Date(now.getTime() - 6 * 60 * 60 * 1000).toISOString(); break
    case '24h': start = new Date(now.getTime() - 24 * 60 * 60 * 1000).toISOString(); break
    case '7d': start = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000).toISOString(); break
    case 'custom':
      if (customStart) start = new Date(customStart).toISOString()
      if (customEnd) end = new Date(customEnd).toISOString()
      break
  }
  return { start, end }
}

const showCreateForm = ref(false)
const newUser = reactive({
  username: '',
  email: '',
  first_name: '',
  last_name: '',
  password: '',
  is_approved: false,
  role: 'student',
  age_band: '18_plus',
  parental_consent_reference: ''
})

const showEditUserModal = ref(false)
const editUser = ref(null)
const editForm = reactive({
  username: '',
  email: '',
  first_name: '',
  last_name: '',
  is_approved: false,
  role: 'student',
  is_active: true,
  must_change_password: false,
  age_band: null,
  parental_consent_reference: ''
})
const editErrors = reactive({
  username: '',
  email: '',
  consent: ''
})
const editLoading = ref(false)
const editErrorMessage = ref('')
const editSuccessMessage = ref('')

const showPasswordReset = ref(false)
const showAdminPassword = ref(false)
const showResetPassword = ref(false)
const showResetConfirmPassword = ref(false)
const passwordResetLoading = ref(false)
const passwordResetMessage = ref('')
const passwordResetForm = reactive({
  confirmUsername: '',
  adminPassword: '',
  newPassword: '',
  confirmPassword: '',
  mustChangePassword: true
})
const passwordResetErrors = reactive({
  confirmUsername: '',
  adminPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const editingSelf = computed(() => {
  if (!editUser.value) return false
  try {
    const me = JSON.parse(localStorage.getItem('user') || '{}')
    return Boolean(me.id) && editUser.value.id === me.id
  } catch {
    return false
  }
})

const editLab = ref(null)
const editNice = ref({ work_role: [], task: [], knowledge: [], skill: [] })
const editNiceLoaded = ref(false)
const trackCatalog = ref([])  // [{id, name, slug, levels: [{id,name,level_number}]}]
const editTrackId = ref(null)  // selected track in edit modal (null = uncategorized)
const editLevelOptions = computed(() => {
  if (!editTrackId.value) return []
  const t = trackCatalog.value.find(t => t.id === editTrackId.value)
  return t ? t.levels : []
})

const showUserDetailsModal = ref(false)
const userDetails = ref(null)
const loadingUserDetails = ref(false)
const userIdBeingViewed = ref(null)
const userCompletionFilter = ref('')

const filteredUserCompletions = computed(() => {
  const rows = userDetails.value?.completions || []
  const query = userCompletionFilter.value.trim().toLowerCase()
  if (!query) return rows
  return rows.filter((row) =>
    [row.lab_name, row.track_name]
      .filter(Boolean)
      .some((value) => String(value).toLowerCase().includes(query))
  )
})

const userTrackCount = computed(() => {
  const tracks = (userDetails.value?.completions || [])
    .map((row) => row.track_name)
    .filter(Boolean)
  return new Set(tracks).size
})

const userHintsPerCompletion = computed(() => {
  const total = userDetails.value?.total_labs_completed || 0
  if (!total) return '—'
  return ((userDetails.value?.total_hints_used || 0) / total).toFixed(1)
})


const resettingLab = ref(false)

const syncing = ref(false)
const activeLabTab = ref('enabled')
const expandedCategories = ref({})
const labInstructorFilter = ref('')
const labVisibilityFilter = ref('')

// Sidebar-based exercise filtering
const exercisesView = ref('manage')
const selectedTrack = ref(null)
const labSearch = ref('')
const difficultyFilter = ref('')
const activeLabStatus = ref('all')

// Any filter change sends the exercise list back to page 1. Declared here, after
// the refs it watches: watch() reads its source array during setup, so placing
// this above these declarations throws a temporal dead zone ReferenceError and
// the whole Admin view fails to mount.
watch([activeLabStatus, selectedTrack, labSearch, difficultyFilter, labInstructorFilter, labVisibilityFilter], () => { labPage.value = 1 })

// Settings state
// 'modules' is a dev-only runtime toggle: shown only when developer tools are
// enabled (OCR_DEV_TOOLS) AND the build actually ships an optional module.
// Editions determine modules by build+entitlement, so the tab stays hidden
// there even when a module is present.
const settingsCategories = computed(() => {
  // Only show a category tab if it has at least one visible setting (so an
  // emptied category -- e.g. General after platform_name/deployment_mode were
  // removed -- doesn't render as a blank tab).
  const order = ['general', 'exports', 'security', 'wiki', 'labs', 'vpn', 'email', 'notifications', 'email-templates', 'features']
  const populated = new Set(
    Object.entries(allSettings.value)
      .filter(([key]) => !hiddenSettingKeys.value.has(key))
      .map(([, val]) => val.category)
  )
  const base = order.filter(c => populated.has(c))
  // Custom achievements are managed by their own CRUD endpoints rather than
  // platform_settings rows, so the tab is always available.
  base.push('achievements')
  // Certification question banks are admin-only data, not a platform setting.
  base.push('question-banks')
  // Learner help requests from the Stuck? control.
  base.push('support')
  // Identity provider settings: LDAP/OIDC/SAML configuration.
  base.push('identity')
  // Hosted Open Badges 3.0 issuer and credentials.
  base.push('open-badges')
  // LTI 1.3 platform registrations.
  base.push('lti')
  // The Modules tab (optional-module enable/disable) is a real admin control,
  // not a dev tool: show it whenever the edition ships optional modules, so an
  // operator can turn SOC on/off on a production install.
  if (Object.keys(modules.value || {}).length > 0) base.push('modules')
  return base
})
const categoryLabels = { general: 'General', exports: 'Data labels', security: 'Security', wiki: 'Wiki', labs: 'Exercises', vpn: 'VPN', email: 'Email', notifications: 'Notifications', 'email-templates': 'Email templates', features: 'Features', modules: 'Modules', achievements: 'Achievements', 'question-banks': 'Question banks', support: 'Support', identity: 'Identity providers', 'open-badges': 'Open Badges', lti: 'LTI platforms' }
const categoryLabel = (cat) => categoryLabels[cat] || cat.charAt(0).toUpperCase() + cat.slice(1)

function onSettingsTabKeydown(event, index) {
  if (!['ArrowRight', 'ArrowLeft', 'Home', 'End'].includes(event.key)) return
  event.preventDefault()
  const categories = settingsCategories.value
  let next = index
  if (event.key === 'ArrowRight') next = (index + 1) % categories.length
  if (event.key === 'ArrowLeft') next = (index - 1 + categories.length) % categories.length
  if (event.key === 'Home') next = 0
  if (event.key === 'End') next = categories.length - 1
  activeSettingsCategory.value = categories[next]
  const buttons = event.currentTarget.parentElement.querySelectorAll('[role="tab"]')
  buttons[next]?.focus()
}
const activeSettingsCategory = ref('security')
const allSettings = ref({})
const settingsEdits = reactive({})
const exportClassificationLabel = computed(() => {
  const value = settingsEdits.export_classification || 'internal'
  return {
    public: 'Public',
    internal: 'Internal',
    confidential: 'Confidential',
    restricted: 'Restricted',
  }[value] || 'Internal'
})
const exportHandlingPreview = computed(() => {
  if (settingsEdits.export_handling_note) return settingsEdits.export_handling_note
  return {
    public: 'Approved for public release.',
    internal: 'Internal use. Share only within the institution.',
    confidential: 'Confidential. Share only with authorised recipients.',
    restricted: "Restricted. Handle under the institution's data policy.",
  }[settingsEdits.export_classification || 'internal']
})
const certificateDesigns = [
  { value: 'classic', label: 'Classic' },
  { value: 'executive', label: 'Executive' },
  { value: 'modern', label: 'Modern' },
  { value: 'minimal', label: 'Minimal' },
]
const togglesSaving = reactive({})
const settingsLoading = ref(false)
const savingSettings = ref(false)
const sendingTestMail = ref(false)
const changeControl = ref(null)
const changeHistory = ref([])
const changeControlError = ref('')
const changeTicket = ref('')
const changeReason = ref('')
const changeTicketInput = ref(null)
const changeReasonInput = ref(null)
const changeControlPanel = ref(null)
const ticketHintVisible = ref(false)
const revertingChange = ref(null)
const cutoverBusy = ref(false)
const cutoverForm = reactive({
  ticket_number: '',
  reason: '',
  password: '',
  confirmation: '',
  acknowledge_data_loss: false,
  acknowledge_one_way: false,
})

const isProduction = computed(
  () =>
    changeControl.value?.is_production === true ||
    changeControl.value?.deployment_mode === 'production'
)
const ticketRequirementLabel = computed(() => {
  const mode = changeControl.value?.ticket_mode || 'optional'
  if (isProduction.value || mode === 'required') return '(required)'
  if (mode === 'optional') return '(optional)'
  return '(not required)'
})
const changeControlWarnings = computed(
  () => changeControl.value?.warnings || []
)
const changeSummary = computed(() => {
  const rows = []
  for (const [key, value] of Object.entries(allSettings.value)) {
    if (hiddenSettingKeys.value.has(key)) continue
    const before = String(value?.value ?? '')
    const after = String(settingsEdits[key] ?? '')
    if (before === after) continue
    const secret = Boolean(value?.is_secret)
    rows.push({
      key,
      label: friendlyLabel(key),
      before: secret ? '[secret]' : before || '(empty)',
      after: secret ? '[secret]' : after || '(empty)',
    })
  }
  return rows
})
const canCutover = computed(() => {
  const form = cutoverForm
  return Boolean(
    changeControl.value &&
      !isProduction.value &&
      form.ticket_number.trim() &&
      form.reason.trim().length >= 5 &&
      form.password &&
      form.confirmation === (changeControl.value.confirmation_phrase || 'GO PRODUCTION') &&
      form.acknowledge_data_loss &&
      form.acknowledge_one_way
  )
})

function formatChangeTime(value) {
  if (!value) return '—'
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString()
}

async function fetchChangeControl() {
  changeControlError.value = ''
  try {
    const [preview, history] = await Promise.all([
      axios.get('/settings/production/preview'),
      axios.get('/settings/change-requests', { params: { limit: 25 } }),
    ])
    changeControl.value = preview.data
    changeHistory.value = history.data.changes || []
  } catch (e) {
    changeControlError.value =
      e.response?.data?.detail?.message ||
      e.response?.data?.detail ||
      'Could not load production change control.'
  }
}

async function revertChange(change) {
  const reason = window.prompt(
    `Why revert ticket ${change.ticket_number || change.id}? (required, minimum 5 characters)`
  )
  if (!reason || reason.trim().length < 5) return
  if (!window.confirm(`Revert the settings change set for ticket ${change.ticket_number || change.id}?`)) {
    return
  }
  revertingChange.value = change.id
  try {
    await axios.post(`/settings/change-requests/${change.id}/revert`, {
      reason: reason.trim(),
    })
    await Promise.all([fetchSettings(), fetchChangeControl()])
    showAlert('Change set reverted. The previous values are restored.', 'success')
  } catch (e) {
    const detail = e.response?.data?.detail
    showAlert(
      detail?.message || detail || 'Could not revert the change set.',
      'error'
    )
  } finally {
    revertingChange.value = null
  }
}

async function runCutover() {
  if (!canCutover.value) return
  const summary = changeControl.value
  const message =
    `Complete the one-way production cutover?\n\n` +
    `Ticket: ${cutoverForm.ticket_number}\n` +
    `Sample/test accounts: ${summary?.sample_users || 0}\n` +
    `This permanently deletes those accounts and their learner records, ` +
    `locks the deployment, and cannot be reversed from the application.`
  if (!window.confirm(message)) return
  cutoverBusy.value = true
  try {
    const { data } = await axios.post('/settings/production/cutover', {
      ticket_number: cutoverForm.ticket_number.trim(),
      reason: cutoverForm.reason.trim(),
      password: cutoverForm.password,
      confirmation: cutoverForm.confirmation,
      acknowledge_data_loss: cutoverForm.acknowledge_data_loss,
      acknowledge_one_way: cutoverForm.acknowledge_one_way,
    })
    cutoverForm.password = ''
    cutoverForm.confirmation = ''
    cutoverForm.ticket_number = ''
    cutoverForm.reason = ''
    cutoverForm.acknowledge_data_loss = false
    cutoverForm.acknowledge_one_way = false
    await Promise.all([fetchSettings(), fetchChangeControl()])
    showAlert(
      `Production cutover complete. Evidence hash ${data.evidence_hash}.`,
      'success'
    )
  } catch (e) {
    const detail = e.response?.data?.detail
    showAlert(
      detail?.message || detail || 'The production cutover failed.',
      'error'
    )
  } finally {
    cutoverBusy.value = false
  }
}

// --- RangeBox capacity policy ---
const rangeboxCapacity = ref(null)
const rangeboxCapacityLoading = ref(false)
const rangeboxCapacityStarting = ref(false)

const capacityPreviewMax = computed(() => {
  const computedMax = Number(rangeboxCapacity.value?.computed_max || 0)
  const measured = Number(rangeboxCapacity.value?.stress_max || 0)
  const ceiling = measured > 0 ? Math.min(computedMax, measured) : computedMax
  const raw = Number(settingsEdits.rangebox_capacity_percent)
  if (!ceiling || !Number.isFinite(raw)) return null
  const percent = Math.max(10, Math.min(100, raw))
  return Math.max(1, Math.floor(ceiling * percent / 100))
})

watch(activeSettingsCategory, (category) => {
  if (category === 'labs') fetchRangeboxCapacity()
})

const settingMeta = {
  setup_complete:            { label: 'Setup Complete',          desc: 'Indicates whether the first-run setup wizard has been completed.' },
  export_label_enabled:     { label: 'Export Data Labels',      desc: 'Add a data-classification label and handling note to exported PDFs, CSVs, and download responses.' },
  export_classification:    { label: 'Default Classification',  desc: 'Classification applied to exports: public, internal, confidential, or restricted.' },
  export_organisation:      { label: 'Export Owner',            desc: 'Organisation name written as the author/owner of exported files. Empty uses SWOCTS Cyber Range.' },
  export_handling_note:     { label: 'Handling Note',           desc: 'Instruction added to export metadata, for example "Contains learner records. Share only with authorised staff."' },
  export_include_timestamp: { label: 'Include Generation Time', desc: 'Record when the export was generated in the document metadata and response headers.' },
  jwt_expiration_hours:      { label: 'Session Lifetime',       desc: 'How long a user stays logged in before they must re-authenticate.', unit: 'hours' },
  max_failed_attempts:       { label: 'Max Failed Logins',      desc: 'Number of consecutive wrong-password attempts before the account is temporarily locked.', unit: 'attempts' },
  lockout_duration_minutes:  { label: 'Lockout Duration',       desc: 'How long a locked-out account remains inaccessible after exceeding the failed login limit.', unit: 'minutes' },
  require_approval:          { label: 'Require Approval',       desc: 'When enabled, new user registrations must be approved by an admin before the account can log in.' },
  sso_enabled:               { label: 'Institution SSO',        desc: 'Allow LDAP, OIDC, and SAML sign-in. Turning this off hides the institution sign-in panel and rejects new SSO logins; local password login and the break-glass administrator remain available. Existing SSO sessions are not revoked.' },
  wiki_origin:               { label: 'Wiki Origin',            desc: 'Optional separate origin for workbook wikis, for example https://wiki.example.edu. It must point at this same deployment and have a valid TLS certificate. Empty keeps the wiki same-origin.', ph: 'https://wiki.example.edu' },
  wiki_cookie_domain:        { label: 'Wiki Cookie Domain',     desc: 'Parent-domain scope for the HttpOnly wiki cookie, for example .example.edu. Set this when the wiki runs on a different hostname. Empty keeps the cookie host-only.', ph: '.example.edu' },
  wiki_frame_ancestor:       { label: 'Wiki Frame Ancestor',    desc: 'Optional space-separated origins allowed to frame the wiki. Empty derives the app origin from FRONTEND_BASE_URL, PUBLIC_BASE_URL, or SERVER_PUBLIC_HOST.', ph: 'https://range.example.edu' },
  enable_api_docs:           { label: 'API Documentation',      desc: 'Exposes the Swagger UI (/docs) and ReDoc (/redoc) endpoints for the backend API. Disable in production.' },
  privacy_default_on:        { label: 'Default Privacy Mode',   desc: 'Start administrators with privacy mode on when they have no saved preference. Privacy mode masks usernames, emails, display names, and student IDs in admin views.' },
  analytics_min_cohort_size: { label: 'Analytics Minimum Cohort', desc: 'Minimum learner cohort for course, exercise, and report analytics. Smaller groups are suppressed to reduce re-identification risk. Set to 0 to disable suppression in a trusted test environment.' },
  default_session_hours:     { label: 'Default Exercise Duration',   desc: 'The default time limit for an exercise session before it is automatically stopped.', unit: 'hours' },
  max_session_hours:         { label: 'Max Exercise Duration',       desc: 'The maximum time a student can extend a single exercise session.', unit: 'hours' },
  session_accommodation_percent: { label: 'Timed Exercise Accommodation', desc: 'Extra time for timed exercises as a percentage of the normal session length. 100 = no change; 150 = 50% extra time. Allowed 100-300.', unit: '%' },
  container_cpu_limit:       { label: 'CPU Limit per Container', desc: 'Docker CPU allocation per exercise container (e.g. 0.5 = half a core, 1 = one full core).', unit: 'cores' },
  container_memory_limit:    { label: 'Memory Limit per Container', desc: 'Docker memory limit per exercise container (e.g. 512M, 1G).' },
  rangebox_capacity_percent: { label: 'RangeBox Capacity Percentage', desc: 'Percentage of the host\'s computed RangeBox maximum used as the live concurrency cap. The remaining headroom protects the backend, database, SIEM, and interactive VNC. An explicit MAX_CONCURRENT_RANGEBOXES environment variable overrides this setting.', unit: '%' },
  vpn_enabled:               { label: 'VPN Enabled',            desc: 'Enables WireGuard VPN connectivity for students to access lab environments.' },
  vpn_endpoint:              { label: 'VPN Endpoint',           desc: 'The public host:port of the WireGuard server that students connect to.', ph: 'vpn.yourdomain.com:51820' },
  vpn_public_key:            { label: 'VPN Server Public Key',  desc: 'The WireGuard server public key included in student config files.', ph: 'xTIBA5rboUvnH4htodjb6e697QjLERt1NAB4mZqp8Dg=' },
  vpn_wstunnel_enabled:      { label: 'WebSocket Tunnel',       desc: 'Wraps WireGuard traffic in a WebSocket tunnel, useful for Cloudflare Tunnel deployments.' },
  vpn_wstunnel_url:          { label: 'WebSocket Tunnel URL',   desc: 'The WSS URL for the WebSocket tunnel (e.g. wss://vpn.yourdomain.com).', ph: 'wss://vpn.yourdomain.com' },
}

// --- Module panel state ---
const { fetchModules, modules, devTools, exerciseTester, stressTester } = useModules()
const moduleToggling = ref('')
const moduleLog = reactive({})
const moduleStagedEdits = reactive({})  // tracks unsaved toggle state per key

// Optional modules are a paid-tier concept; this edition ships none.
const MODULE_DEFS = []

const moduleCards = computed(() => {
  return MODULE_DEFS.map(m => {
    const saved = (settingsEdits[m.key] || 'false').toLowerCase() === 'true'
    const staged = moduleStagedEdits[m.key] !== undefined ? moduleStagedEdits[m.key] : saved
    return {
      ...m,
      enabled: saved,
      staged,
      dirty: staged !== saved,
    }
  })
})

function stageModuleToggle(key) {
  const saved = (settingsEdits[key] || 'false').toLowerCase() === 'true'
  const current = moduleStagedEdits[key] !== undefined ? moduleStagedEdits[key] : saved
  moduleStagedEdits[key] = !current
}

function moduleLogPush(key, level, message) {
  if (!moduleLog[key]) moduleLog[key] = []
  const now = new Date()
  const time = now.toLocaleTimeString('en-US', { hour12: false })
  moduleLog[key].push({ time, level, message })
}

async function saveModule(key) {
  const newValue = moduleStagedEdits[key]
  if (newValue === undefined) return

  const ticketError = changeTicketError()
  if (ticketError) {
    showAlert(ticketError, 'error')
    return
  }
  moduleToggling.value = key
  moduleLog[key] = []
  const label = MODULE_DEFS.find(m => m.key === key)?.label || key
  const action = newValue ? 'Enabling' : 'Disabling'

  moduleLogPush(key, 'info', `${action} ${label}...`)

  try {
    // Save the setting
    moduleLogPush(key, 'info', 'Saving setting...')
    await axios.put('/settings/', {
      settings: { [key]: String(newValue) },
      ticket_number: changeTicket.value.trim() || null,
      reason: changeReason.value.trim() || null,
    })
    settingsEdits[key] = String(newValue)
    delete moduleStagedEdits[key]
    moduleLogPush(key, 'success', 'Setting saved.')

    // Refresh module status cache so sidebar updates
    moduleLogPush(key, 'info', 'Refreshing module status...')
    await fetchModules()
    moduleLogPush(key, 'success', 'Module status refreshed.')

    // Verify against the modules registry, which is always mounted and reflects
    // the true enabled state. (The old check pinged /<id>/status, which many
    // modules do not expose, so it 404'd even when the module was live.)
    moduleLogPush(key, 'info', 'Verifying module status...')
    const modId = MODULE_DEFS.find(m => m.key === key)?.id
    try {
      const { data } = await axios.get('/modules/')
      const live = !!data?.modules?.[modId]?.enabled
      if (live === !!newValue) {
        moduleLogPush(key, 'success', `Module ${live ? 'active' : 'gated'} and verified.`)
      } else {
        moduleLogPush(key, 'warn', `Module status did not match (expected ${newValue ? 'enabled' : 'disabled'}).`)
      }
    } catch (verifyErr) {
      moduleLogPush(key, 'warn', `Could not verify module status (${verifyErr.response?.status || 'error'}).`)
    }

    moduleLogPush(key, 'success', `${label} ${newValue ? 'enabled' : 'disabled'} successfully.`)
  } catch (e) {
    moduleLogPush(key, 'error', e.response?.data?.detail || 'Failed to save setting.')
  } finally {
    moduleToggling.value = ''
  }
}

function friendlyLabel(key) {
  return settingMeta[key]?.label || key.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())
}

function settingDescription(key) {
  return settingMeta[key]?.desc || allSettings.value[key]?.description || ''
}

function settingUnit(key) {
  return settingMeta[key]?.unit || ''
}

function settingPlaceholder(key) {
  return settingMeta[key]?.ph || ''
}

// Activity log state
const activityEvents = ref([])
const activityLoading = ref(false)
const activityPage = ref(1)
const activityTotal = ref(0)
const activityPages = ref(0)
const activityFilter = ref('')
const activityEventTypes = ref([])
const activityExporting = ref('')
const activityExportReason = ref('')
const activityMessage = ref('')
const activityClearOpen = ref(false)
const activityClearScope = ref('90')
const activityClearConfirm = ref('')
const activityClearing = ref(false)
const activityClearError = ref('')
const auditUsername = ref('')
const auditEndpoint = ref('')
const auditTitle = ref('')
const auditError = ref('')
const liveImpersonations = ref([])

const openAdminHistory = () => {
  const username = auditUsername.value.trim()
  if (!username) return
  auditError.value = ''
  auditTitle.value = `History: ${username}`
  auditEndpoint.value = `/admin/audit/users/by-username/${encodeURIComponent(username)}/history`
}

const loadLiveImpersonations = async () => {
  try {
    const { data } = await axios.get('/admin/audit/impersonations?live_only=true')
    liveImpersonations.value = data.sessions || []
  } catch (e) {
    auditError.value = e.response?.data?.detail || 'Could not load live impersonation sessions.'
  }
}

onMounted(loadLiveImpersonations)

const eventTypeLabelMap = {
  lab_started: 'Lab Started',
  lab_stopped: 'Lab Stopped',
  lab_completed: 'Lab Completed',
  flag_correct: 'Flag Correct',
  flag_incorrect: 'Flag Incorrect',
  hint_used: 'Hint Used',
  user_registered: 'User Registered',
  user_approved: 'User Approved',
  session_expired: 'Session Expired',
  vpn_downloaded: 'VPN Downloaded',
  course_enrolled: 'Course Enrolled',
  achievement_awarded: 'Achievement Awarded',
}

const eventTypeLabel = (et) => {
  if (eventTypeLabelMap[et]) return eventTypeLabelMap[et]
  return et.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())
}

// System status state
const systemStatus = ref({})
const systemStatusLoading = ref(false)
const haStatus = ref(null)
const haStatusLoading = ref(false)
const haStatusError = ref('')
const instanceIdentity = ref(null)
const instanceIdentityLoading = ref(false)
const releaseCheck = ref(null)
const releaseCheckLoading = ref(false)
const releaseCheckError = ref('')
const releasePanelOpen = ref(false)
let releasePollTimer = null
const systemMetrics = ref(null)
const metricsLoading = ref(false)
const metricsSampling = ref(false)
const metricsError = ref('')
const metricsHours = ref(24)
let metricsTimer = null
const softwareIntegrity = ref(null)
const softwareIntegrityLoading = ref(false)
const softwareIntegrityError = ref('')
const dataIntegrity = ref(null)
const dataIntegrityLoading = ref(false)
const dataIntegrityError = ref('')
const reviewForms = reactive({})
const reviewSaving = ref('')
const reviewMessage = ref('')
const reviewError = ref('')

const integrityDigest = computed(() => {
  const digests = softwareIntegrity.value?.build?.digests
  return Array.isArray(digests) && digests.length ? digests[0] : 'not reported'
})

const integrityIssues = computed(() => {
  const data = softwareIntegrity.value
  if (!data) return []
  return [
    ...(data.mismatched || []).map((row) => ({
      slug: row.slug,
      reason: 'content hash does not match the release manifest',
    })),
    ...(data.missing || []).map((slug) => ({
      slug,
      reason: 'lab is in the release manifest but missing from this server',
    })),
    ...(data.extra || []).map((slug) => ({
      slug,
      reason: 'lab is on this server but not in the release manifest',
    })),
    ...(data.unreadable || []).map((row) => ({
      slug: row.slug,
      reason: `file could not be read by the backend user: ${row.reason}`,
    })),
  ]
})

async function fetchSoftwareIntegrity() {
  softwareIntegrityLoading.value = true
  softwareIntegrityError.value = ''
  try {
    const { data } = await axios.get('/admin/system/software-integrity')
    softwareIntegrity.value = data
  } catch (e) {
    softwareIntegrityError.value =
      e.response?.data?.detail || 'Could not verify the deployed software.'
  } finally {
    softwareIntegrityLoading.value = false
  }
}
const integrityDecisions = [
  { value: 'expected', label: 'Expected — traced to an approved change', short: 'Expected' },
  { value: 'investigated', label: 'Investigated — no further action', short: 'Investigated' },
  { value: 'escalated', label: 'Escalated — security review requested', short: 'Escalated' },
]

const reviewKey = (row) => `${row.table}-${row.operation}`

const reviewForm = (row) => reviewForms[reviewKey(row)]

const syncReviewForms = () => {
  const next = {}
  for (const row of dataIntegrity.value?.unattributed || []) {
    if (row.review) continue
    const key = reviewKey(row)
    next[key] = reviewForms[key] || {
      decision: 'expected',
      note: '',
      confirmed: false,
    }
  }
  for (const key of Object.keys(reviewForms)) {
    if (!next[key]) delete reviewForms[key]
  }
  Object.assign(reviewForms, next)
}

const integrityDecisionLabel = (value) =>
  integrityDecisions.find((item) => item.value === value)?.short || value

async function submitIntegrityReview(row) {
  const form = reviewForm(row)
  const key = reviewKey(row)
  reviewMessage.value = ''
  reviewError.value = ''
  if (!form) return
  if (!form.confirmed) {
    reviewError.value = 'Confirm that you are authorized to record this review.'
    return
  }
  if (form.note.trim().length < 10) {
    reviewError.value = 'Add a review note of at least 10 characters.'
    return
  }
  reviewSaving.value = key
  try {
    const { data } = await axios.post('/admin/system/data-integrity/review', {
      table: row.table,
      operation: row.operation,
      decision: form.decision,
      note: form.note.trim(),
    })
    reviewMessage.value = data?.message || 'Review recorded.'
    delete reviewForms[key]
    await fetchDataIntegrity()
  } catch (e) {
    reviewError.value =
      e.response?.data?.detail || 'Could not record the review. Refresh and try again.'
  } finally {
    reviewSaving.value = ''
  }
}
const backups = ref([])
const backupsLoading = ref(false)
const creatingBackup = ref(false)
const restoringBackup = ref(false)
const calendarDays = ref({})
const deletingBackup = ref(null)
const showRestoreUpload = ref(false)
const restoreUploadFile = ref(null)
const restoreUploadFileName = ref('')
const restoreUploadImmediately = ref(true)
const restoreUploadBusy = ref(false)
const restoreUploadMessage = ref('')

// Header system-health dot state (proactive, runs on mount)
const dashboardHealthStatus = ref('')
const dashboardHealthItems = ref([])
const dashboardHealthLoaded = ref(false)
let healthPollTimer = null


// Lab scanning state
const scanningLabs = ref(false)
const scanWarnings = ref([])

// Disk management state
const showDiskModal = ref(false)
const diskUsage = ref(null)
const diskUsageLoading = ref(false)
const pruningImages = ref(false)
const pruningBuildCache = ref(false)
const deletingLabImages = ref({})

// Exercise export/import state
const showImportExerciseModal = ref(false)
const importFile = ref(null)
const importTrack = ref('')
const importLevelId = ref('')
const importName = ref('')
const importFlag = ref('')
const importReuseFlag = ref(false)
const importingExercise = ref(false)
const importError = ref('')
const importResult = ref(null)

const importLevelOptions = computed(() => {
  const track = curriculumTracks.value.find(
    (candidate) => candidate.slug === importTrack.value
  )
  return track ? track.levels : []
})

// â”€â”€ Exercise Tester state â”€â”€
const testerLabList = ref([])
const testerTracks = ref([])
const testerCategories = ref([])
const testerLabSelection = ref([])
const testerTrackFilter = ref('')
const testerCategoryFilter = ref('')
const testerCourseFilter = ref('')
const testerCourses = ref([])
const testerSearchQuery = ref('')
const testerStatusFilter = ref('')
const testerRunning = ref(false)
const testerCancelling = ref(false)
const testerSections = ref([])
const testerComplete = ref(null)
const testerTerminalRef = ref(null)
const testerResults = ref({})  // slug â†’ { status, date, labName, category, duration, sections }
const testerRunId = ref(null)
const quickTestSlug = ref(null)
const quickTestTerminalRef = ref(null)
// (testerAbortController removed — polling-based now, no fetch to abort)

// Progress tracking
const testerProgressCurrent = ref(0)   // labs completed so far
const testerProgressTotal = ref(0)     // total labs in this run
const testerProgressStarted = ref(0)   // Date.now() when run started
const testerLabDurations = ref([])     // durations of completed labs (seconds)

const testerProgress = computed(() => {
  const current = testerProgressCurrent.value
  const total = testerProgressTotal.value
  if (!total) return { current: 0, total: 0, pct: 0 }
  const pct = Math.round((current / total) * 100)
  return { current, total, pct }
})

const filteredTesterLabs = computed(() => {
  let labs = testerLabList.value
  if (testerTrackFilter.value) labs = labs.filter(l => l.track === testerTrackFilter.value)
  if (testerCategoryFilter.value) labs = labs.filter(l => l.category === testerCategoryFilter.value)
  if (testerCourseFilter.value) {
    const cid = Number(testerCourseFilter.value)
    labs = labs.filter(l => l.courses && l.courses.some(c => c.id === cid))
  }
  return labs
})

const testerSummaryPassed = computed(() =>
  Object.values(testerResults.value).filter(r => r.status === 'ok').length
)
const testerSummaryWarned = computed(() =>
  Object.values(testerResults.value).filter(r => r.status === 'warning').length
)
const testerSummaryFailed = computed(() =>
  Object.values(testerResults.value).filter(r => r.status === 'error' || r.status === 'cancelled').length
)

const searchedTesterLabs = computed(() => {
  let labs = filteredTesterLabs.value
  const sf = testerStatusFilter.value
  if (sf === 'ok') labs = labs.filter(l => testerResults.value[l.slug]?.status === 'ok')
  else if (sf === 'warning') labs = labs.filter(l => testerResults.value[l.slug]?.status === 'warning')
  else if (sf === 'failed') labs = labs.filter(l => testerResults.value[l.slug]?.status === 'error' || testerResults.value[l.slug]?.status === 'cancelled')
  else if (sf === 'untested') labs = labs.filter(l => !testerResults.value[l.slug])
  const q = testerSearchQuery.value.toLowerCase().trim()
  if (q) labs = labs.filter(l => l.name.toLowerCase().includes(q) || l.slug.toLowerCase().includes(q))
  // Sort by week when a course filter is active
  if (testerCourseFilter.value) {
    labs = [...labs].sort((a, b) => (a.week ?? 999) - (b.week ?? 999))
  }
  return labs
})

// Clear lab selections when filters change so hidden checked labs don't silently run
watch([testerStatusFilter, testerTrackFilter, testerCategoryFilter, testerCourseFilter], () => {
  testerLabSelection.value = []
})

// Container logs state
const sessionLogs = ref({})
const sessionLogsLoading = ref(false)
const viewingLogsSessionId = ref(null)

// Internal flags that should not be editable from the GUI
const hiddenSettingKeys = computed(() => {
  // Removed dead settings: platform_name (branding is fixed to OCR) and
  // deployment_mode (only ever toggled a cosmetic banner). Hide them if an
  // older DB still carries the rows.
  const s = new Set(['setup_complete', 'platform_name', 'deployment_mode', 'rangebox_stress_max', 'rangebox_stress_tested_at'])
  // API docs (Swagger /docs + ReDoc /redoc) is a developer surface and a real
  // exposure if a non-technical admin enables it. Hide the toggle off-dev; it
  // stays settable via the ENABLE_API_DOCS env var for dev/integration.
  if (!devTools.value) s.add('enable_api_docs')
  return s
})

const filteredSettings = computed(() => {
  const result = {}
  for (const [key, val] of Object.entries(allSettings.value)) {
    if (val.category === activeSettingsCategory.value && !hiddenSettingKeys.value.has(key)) {
      result[key] = settingsEdits[key] !== undefined ? settingsEdits[key] : val.value
    }
  }
  if (activeSettingsCategory.value === 'exports') {
    const order = [
      'export_label_enabled',
      'export_classification',
      'export_organisation',
      'export_handling_note',
      'export_include_timestamp',
    ]
    return Object.fromEntries(
      order.filter((key) => key in result).map((key) => [key, result[key]])
    )
  }
  return result
})

const securitySettingGroups = computed(() => {
  // Group the Security tab by operator intent rather than by database key.
  // Account and session controls, authorization, privacy, eventing, and the
  // developer/API surface are different decisions and should not be interleaved.
  const definitions = [
    {
      key: 'deployment',
      title: 'Deployment and change control',
      description: 'Production state and the ticket policy for platform changes.',
      keys: ['data_collection_mode', 'settings_change_ticket_mode'],
    },
    {
      key: 'sessions',
      title: 'Sign-in, sessions, and MFA',
      description: 'Authentication policy, token lifetimes, lockout, and recovery.',
      keys: [
        'sso_enabled',
        'require_approval',
        'jwt_expiration_hours',
        'refresh_token_days',
        'reauth_window_minutes',
        'max_failed_attempts',
        'lockout_duration_minutes',
        'mfa_max_failed_attempts',
        'mfa_lockout_minutes',
        'mfa_required_roles',
        'webauthn_enabled',
        'webauthn_rp_id',
        'webauthn_origin',
        'mfa_recovery_code_ttl_days',
        'mfa_recovery_code_count',
        'password_breach_check_enabled',
        'password_rehash_days',
      ],
    },
    {
      key: 'authorization',
      title: 'Authorization and tenant isolation',
      description: 'Role limits, tenant boundaries, and emergency access.',
      keys: [
        'max_privileged_accounts',
        'tenant_isolation_enabled',
        'authorization_strict_startup',
        'break_glass_enabled',
        'break_glass_require_mfa',
        'break_glass_require_approval',
        'break_glass_max_minutes',
      ],
    },
    {
      key: 'privacy',
      title: 'Privacy and data minimization',
      description: 'Visual privacy, cohort suppression, and share-link lifetime.',
      keys: [
        'privacy_default_on',
        'analytics_min_cohort_size',
        'portfolio_share_lifetime_days',
      ],
    },
    {
      key: 'events',
      title: 'Security events and alerting',
      description: 'Append-only evidence, HTTP coverage, retention, and alert thresholds.',
      keys: [
        'security_event_store_enabled',
        'security_event_http_logging',
        'security_event_retention_days',
        'security_alert_enabled',
        'security_alert_window_minutes',
        'security_alert_threshold',
      ],
    },
    {
      key: 'developer',
      title: 'API and developer surface',
      description: 'Expose the interactive API documentation only when an operator needs it.',
      keys: ['enable_api_docs'],
    },
  ]
  const present = filteredSettings.value
  const assigned = new Set()
  const groups = definitions
    .map((definition) => {
      const entries = definition.keys
        .filter((key) => key in present)
        .map((key) => [key, present[key]])
      entries.forEach(([key]) => assigned.add(key))
      return { ...definition, entries }
    })
    .filter((group) => group.entries.length > 0)
  const leftovers = Object.entries(present).filter(([key]) => !assigned.has(key))
  if (leftovers.length) {
    groups.push({
      key: 'other',
      title: 'Other security settings',
      description: 'Settings that do not yet belong to a reviewed group.',
      entries: leftovers,
    })
  }
  return groups
})

const securitySettingRows = computed(() => {
  const rows = []
  for (const group of securitySettingGroups.value) {
    rows.push({
      type: 'header',
      id: `header-${group.key}`,
      key: `header-${group.key}`,
      title: group.title,
      description: group.description,
    })
    if (group.key === 'privacy') {
      rows.push({ type: 'privacy-browser', id: 'privacy-browser', key: 'privacy-browser' })
    }
    for (const [key, value] of group.entries) {
      rows.push({ type: 'setting', id: key, key, value })
    }
  }
  return rows
})

const visibleSettingRows = computed(() => {
  if (activeSettingsCategory.value === 'security') return securitySettingRows.value
  return Object.entries(filteredSettings.value).map(([key, value]) => ({
    type: 'setting',
    id: key,
    key,
    value,
  }))
})

const fetchSettings = async () => {
  settingsLoading.value = true
  try {
    const { data } = await axios.get('/settings/')
    allSettings.value = {}
    // API returns array of {key, value, category, description, is_secret}
    for (const item of data) {
      allSettings.value[item.key] = item
      settingsEdits[item.key] = item.value
    }
    await fetchChangeControl()
  } catch (e) {
    showAlert('Failed to load settings', 'error')
  } finally {
    settingsLoading.value = false
  }
}

// A toggle reads as a commit, not an edit in progress, so it persists on click
// rather than waiting for Save Settings. Text inputs still batch behind Save,
// where that model fits: nobody wants a half-typed value written on each
// keystroke. The switch is applied optimistically and rolled back if the write
// fails, so what the toggle shows is always what is stored.
function changeTicketError() {
  const required =
    isProduction.value || changeControl.value?.ticket_mode === 'required'
  if (!required) return ''
  if (!changeTicket.value.trim()) {
    return (
      'A ticket number is required before changing settings in production. ' +
      'Enter it in Production change control at the top of this page.'
    )
  }
  if (changeReason.value.trim().length < 5) {
    return (
      'Add the ticket details or approval reason (at least 5 characters) ' +
      'in Production change control.'
    )
  }
  return ''
}

const ticketRequired = computed(
  () =>
    isProduction.value || changeControl.value?.ticket_mode === 'required',
)
const changeTicketMissing = computed(
  () => ticketRequired.value && !changeTicket.value.trim(),
)
const changeTicketReady = computed(() => !changeTicketError())

// Bring the production change-control fields into view and put the cursor in
// the field that is still missing. The ceiling test lives further down the
// settings page, so an alert alone left the operator hunting for the fields.
async function focusChangeControl(field = 'ticket') {
  ticketHintVisible.value = true
  await nextTick()
  changeControlPanel.value?.scrollIntoView?.({ behavior: 'smooth', block: 'center' })
  const input =
    field === 'reason' ? changeReasonInput.value : changeTicketInput.value
  input?.focus?.({ preventScroll: true })
}

// Returns true when the change may proceed; false after showing the reason and
// focusing the missing field.
async function ensureChangeTicket() {
  const error = changeTicketError()
  if (!error) {
    ticketHintVisible.value = false
    return true
  }
  showAlert(error, 'error')
  await focusChangeControl(changeTicketMissing.value ? 'ticket' : 'reason')
  return false
}

const toggleSetting = async (key) => {
  const ticketError = changeTicketError()
  if (ticketError) {
    showAlert(ticketError, 'error')
    return
  }
  if (togglesSaving[key]) return
  const previous = settingsEdits[key]
  const next = previous === 'true' ? 'false' : 'true'
  if (
    key === 'sso_enabled' &&
    next === 'false' &&
    !window.confirm(
      'Disable institution SSO? The sign-in panel will be hidden and new SSO logins will be rejected. Local password login and the break-glass administrator remain available. Existing SSO sessions are not signed out.'
    )
  ) {
    return
  }
  settingsEdits[key] = next
  togglesSaving[key] = true
  try {
    await axios.put('/settings/', {
      settings: { [key]: next },
      ticket_number: changeTicket.value.trim() || null,
      reason: changeReason.value.trim() || null,
    })
    if (allSettings.value[key]) allSettings.value[key].value = next
    if (key === 'privacy_default_on') setAdminPrivacyDefault(next === 'true')
    await fetchChangeControl()
  } catch (e) {
    settingsEdits[key] = previous
    showAlert(e.response?.data?.detail || 'Failed to save setting', 'error')
  } finally {
    togglesSaving[key] = false
  }
}

const settingsDirty = computed(() =>
  Object.entries(allSettings.value).some(([key, val]) =>
    String(settingsEdits[key] ?? '') !== String(val.value ?? '')
  )
)

const settingsDirtyByCategory = computed(() => {
  const dirty = {}
  for (const [key, val] of Object.entries(allSettings.value)) {
    if (String(settingsEdits[key] ?? '') !== String(val.value ?? '')) {
      dirty[val.category] = true
    }
  }
  return dirty
})

const discardSettings = () => {
  for (const [key, val] of Object.entries(allSettings.value)) {
    settingsEdits[key] = val.value
  }
}

const saveSettings = async () => {
  const ticketError = changeTicketError()
  if (ticketError) {
    showAlert(ticketError, 'error')
    return
  }
  if (!settingsDirty.value) return
  const summary = changeSummary.value
  const ticketText = changeTicket.value.trim()
  const confirmation = window.confirm(
    `Apply ${summary.length} settings change(s)` +
      (ticketText ? ` under ticket ${ticketText}` : '') +
      '?\n\n' +
      summary
        .map((row) => `${row.key}: ${row.before} → ${row.after}`)
        .join('\n') +
      (isProduction.value
        ? '\n\nThis is production. The change set is tracked and may be reverted.'
        : '')
  )
  if (!confirmation) return

  savingSettings.value = true
  try {
    const payload = {}
    for (const [key, val] of Object.entries(settingsEdits)) {
      if (val !== '••••••••') payload[key] = val
    }
    await axios.put('/settings/', {
      settings: payload,
      ticket_number: ticketText || null,
      reason: changeReason.value.trim() || null,
    })
    for (const [key, val] of Object.entries(payload)) {
      if (allSettings.value[key]) allSettings.value[key].value = val
    }
    changeTicket.value = ''
    changeReason.value = ''
    await fetchChangeControl()
    showAlert('Settings saved as a tracked change set.')
    if (activeSettingsCategory.value === 'labs') fetchRangeboxCapacity()
  } catch (e) {
    const detail = e.response?.data?.detail
    showAlert(
      detail?.message || detail || 'Failed to save settings',
      'error'
    )
  } finally {
    savingSettings.value = false
  }
}

const fetchRangeboxCapacity = async () => {
  rangeboxCapacityLoading.value = true
  try {
    const { data } = await axios.get('/admin/rangebox-capacity')
    rangeboxCapacity.value = data
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to load RangeBox capacity', 'error')
  } finally {
    rangeboxCapacityLoading.value = false
  }
}

const saveCapacityPercent = async () => {
  if (!(await ensureChangeTicket())) return false
  const value = Number(settingsEdits.rangebox_capacity_percent)
  if (!Number.isFinite(value) || value < 10 || value > 100) {
    showAlert('RangeBox capacity percentage must be between 10 and 100.', 'error')
    return false
  }
  try {
    await axios.put('/settings/', {
      settings: { rangebox_capacity_percent: String(Math.round(value)) },
      ticket_number: changeTicket.value.trim() || null,
      reason: changeReason.value.trim() || null,
    })
    if (allSettings.value.rangebox_capacity_percent) {
      allSettings.value.rangebox_capacity_percent.value = String(Math.round(value))
    }
    settingsEdits.rangebox_capacity_percent = String(Math.round(value))
    await fetchRangeboxCapacity()
    return true
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to save the capacity percentage', 'error')
    return false
  }
}

const runCapacityTest = async () => {
  // The test saves the capacity percentage first, which is a settings change.
  // Check the ticket up front so the operator is not asked to confirm a test
  // that cannot start, and so the missing field is brought into view.
  if (!(await ensureChangeTicket())) return
  const ceiling = Number(rangeboxCapacity.value?.computed_max || 0)
  if (!ceiling) {
    showAlert('Refresh the capacity information before running a test.', 'error')
    return
  }
  const confirmed = window.confirm(
    `Run a Level 4 ceiling test with up to ${ceiling} RangeBoxes? ` +
    'This spawns real desktop containers and may take several minutes. ' +
    'Run it only on an idle host.'
  )
  if (!confirmed) return

  rangeboxCapacityStarting.value = true
  try {
    const saved = await saveCapacityPercent()
    if (!saved) return
    const { data } = await axios.post('/admin/rangebox-capacity/test', {
      users: ceiling,
      concurrent_spawns: 5,
    })
    showAlert(
      `Ceiling test started with ${data.users} RangeBoxes. ` +
      'Follow progress in System → Stress Tester.'
    )
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to start the capacity test', 'error')
  } finally {
    rangeboxCapacityStarting.value = false
  }
}

const goToStressTester = () => {
  activeTab.value = 'system'
  systemSubTab.value = 'stress'
  checkActiveStressTest()
}

const sendTestMail = async () => {
  sendingTestMail.value = true
  try {
    const { data } = await axios.post('/settings/mail/test', {})
    showAlert(data.message || 'Test email sent')
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Could not send test email', 'error')
  } finally {
    sendingTestMail.value = false
  }
}

// Lab Discovery
const scanLabs = async () => {
  scanningLabs.value = true
  scanWarnings.value = []
  try {
    const { data } = await axios.post('/admin/labs/discover')
    showAlert(data.message)
    if (data.errors && data.errors.length) {
      scanWarnings.value = data.errors
    }
    fetchAll()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Exercise scan failed', 'error')
  } finally {
    scanningLabs.value = false
  }
}

// Activity log
const activityQueryParams = () => {
  const params = {}
  if (activityFilter.value) params.event_type = activityFilter.value
  const { start, end } = getTimeRangeDates(activityTimeRange.value, activityCustomStart.value, activityCustomEnd.value)
  if (start) params.start_date = start
  if (end) params.end_date = end
  return params
}

const fetchActivity = async (page = 1) => {
  activityLoading.value = true
  try {
    const { data } = await axios.get('/admin/activity', {
      params: { page, per_page: 50, ...activityQueryParams() },
    })
    activityEvents.value = data.events
    activityTotal.value = data.total
    activityPages.value = data.pages
    activityPage.value = data.page
    activityEventTypes.value = data.event_types
  } catch (e) {
    showAlert('Failed to load activity log', 'error')
  } finally {
    activityLoading.value = false
  }
}

const exportActivity = async (format) => {
  const reason = activityExportReason.value.trim()
  if (reason.length < 5) {
    showAlert('Enter a reason of at least 5 characters before exporting.', 'error')
    return
  }
  activityExporting.value = format
  activityMessage.value = ''
  try {
    const { data } = await axios.get('/admin/activity/export', {
      params: { format, reason, ...activityQueryParams() },
      responseType: 'blob',
    })
    const blob = new Blob([data], { type: format === 'csv' ? 'text/csv' : 'application/json' })
    downloadBlob(blob, `activity-log-${new Date().toISOString().slice(0, 10)}.${format}`)
    activityExportReason.value = ''
    activityMessage.value = `Activity log exported as ${format.toUpperCase()}.`
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to export activity log', 'error')
  } finally {
    activityExporting.value = ''
  }
}

const openActivityClear = () => {
  activityClearOpen.value = true
  activityClearConfirm.value = ''
  activityClearError.value = ''
  activityMessage.value = ''
}

const cancelActivityClear = () => {
  activityClearOpen.value = false
  activityClearConfirm.value = ''
  activityClearError.value = ''
}

const clearActivity = async () => {
  if (activityClearConfirm.value !== 'CLEAR') return
  activityClearing.value = true
  activityClearError.value = ''
  try {
    const body = { confirm: 'CLEAR' }
    if (activityClearScope.value === 'all') {
      body.all = true
    } else {
      body.older_than_days = Number(activityClearScope.value)
    }
    const { data } = await axios.post('/admin/activity/clear', body)
    activityMessage.value = data.message
    activityClearOpen.value = false
    activityClearConfirm.value = ''
    await fetchActivity(1)
  } catch (e) {
    activityClearError.value = e.response?.data?.detail || 'Failed to clear activity log'
  } finally {
    activityClearing.value = false
  }
}

// Minimal, install-aware status (the default System view)
const releaseStatusLabel = computed(() => {
  const status = releaseCheck.value?.status
  if (status === 'behind') return 'Update available'
  if (status === 'current') return 'Up to date'
  if (status === 'ahead') return 'Ahead of release'
  return 'Release check unavailable'
})

const releaseDocUrl = (path) => {
  if (!path) return 'https://github.com/RobChaykoski/opencyberrange'
  const tag = releaseCheck.value?.latest_tag
  return tag
    ? `https://github.com/RobChaykoski/opencyberrange/blob/${tag}/${path}`
    : `https://github.com/RobChaykoski/opencyberrange/blob/main/${path}`
}

const fetchReleaseCheck = async (force = false) => {
  releaseCheckLoading.value = true
  releaseCheckError.value = ''
  try {
    const { data } = await axios.get('/admin/system/release', {
      params: force ? { force: true } : undefined,
    })
    releaseCheck.value = data
    if (data.status !== 'behind') releasePanelOpen.value = false
  } catch (e) {
    releaseCheckError.value =
      e.response?.data?.detail || 'Could not check the latest GitHub release.'
  } finally {
    releaseCheckLoading.value = false
  }
}

const openRelease = () => {
  selectAdminTab('system')
  systemSubTab.value = 'health'
  releasePanelOpen.value = true
}

const fetchSystemStatus = async () => {
  systemStatusLoading.value = true
  try {
    const { data } = await axios.get('/admin/system/status')
    systemStatus.value = data
    // Keep the top System card in sync: a user refreshing health here expects
    // the summary card to match, not lag until the next poll.
    fetchDashboardHealth()
  } catch (e) {
    showAlert('Failed to load status', 'error')
  } finally {
    systemStatusLoading.value = false
  }
}

const fetchInstanceIdentity = async () => {
  instanceIdentityLoading.value = true
  try {
    const { data } = await axios.get('/admin/system/identity')
    instanceIdentity.value = data
  } catch {
    // Older backends may not expose the endpoint; the card stays hidden.
    instanceIdentity.value = null
  } finally {
    instanceIdentityLoading.value = false
  }
}

const fetchHaStatus = async () => {
  haStatusLoading.value = true
  haStatusError.value = ''
  try {
    const { data } = await axios.get('/admin/system/ha')
    haStatus.value = data
  } catch (e) {
    // The HA endpoint is optional on single-node installs; never block the
    // rest of the health page on it.
    haStatusError.value =
      e.response?.data?.detail || 'Unable to load high-availability status'
  } finally {
    haStatusLoading.value = false
  }
}

const fetchSystemMetrics = async () => {
  metricsLoading.value = true
  metricsError.value = ''
  try {
    const { data } = await axios.get(`/admin/system/metrics?hours=${metricsHours.value}`)
    systemMetrics.value = data
  } catch (e) {
    metricsError.value = e.response?.data?.detail || 'Could not load system metrics.'
  } finally {
    metricsLoading.value = false
  }
}

const sampleMetrics = async () => {
  metricsSampling.value = true
  metricsError.value = ''
  try {
    await axios.post('/admin/system/metrics/sample')
    await fetchSystemMetrics()
  } catch (e) {
    metricsError.value = e.response?.data?.detail || 'Could not take a metrics sample.'
  } finally {
    metricsSampling.value = false
  }
}

const startMetricsPoll = () => {
  if (metricsTimer) return
  metricsTimer = setInterval(() => {
    if (systemSubTab.value === 'metrics') fetchSystemMetrics()
  }, 60000)
}

const openMetricsTab = () => {
  systemSubTab.value = 'metrics'
  fetchSystemMetrics()
  startMetricsPoll()
}

const sparkPoints = (values) => {
  const clean = (values || []).filter((value) => typeof value === 'number' && !Number.isNaN(value))
  if (!clean.length) return '0,28 240,28'
  if (clean.length === 1) return '0,28 240,28'
  const min = Math.min(...clean)
  const max = Math.max(...clean)
  const span = max - min || 1
  return clean
    .map((value, index) => {
      const x = (index / (clean.length - 1)) * 240
      const y = 52 - ((value - min) / span) * 48
      return `${x.toFixed(1)},${y.toFixed(1)}`
    })
    .join(' ')
}

const pctSeries = (series, usedField, totalField) =>
  (series || [])
    .map((row) => (row[totalField] ? (row[usedField] / row[totalField]) * 100 : null))
    .filter((value) => value !== null)

const metricCards = computed(() => {
  const data = systemMetrics.value
  if (!data?.latest) return []
  const series = data.series || []
  const latest = data.latest
  const number = (value, digits = 1) =>
    typeof value === 'number' ? value.toFixed(digits) : '—'
  const memPct = latest.mem_total_mb
    ? Math.round((latest.mem_used_mb / latest.mem_total_mb) * 100)
    : 0
  const diskPct = latest.disk_total_gb
    ? Math.round((latest.disk_used_gb / latest.disk_total_gb) * 100)
    : 0
  const values = (field) => series.map((row) => row[field])
  return [
    {
      key: 'load',
      label: 'CPU load (1m)',
      value: number(latest.load1, 2),
      sub: `${latest.cpu_count || 1} cores · 5m ${number(latest.load5, 2)} · 15m ${number(latest.load15, 2)}`,
      points: sparkPoints(values('load1')),
    },
    {
      key: 'memory',
      label: 'Memory used',
      value: `${memPct}%`,
      sub: `${latest.mem_used_mb || 0} / ${latest.mem_total_mb || 0} MB`,
      points: sparkPoints(pctSeries(series, 'mem_used_mb', 'mem_total_mb')),
    },
    {
      key: 'disk',
      label: 'Disk used',
      value: `${diskPct}%`,
      sub: `${number(latest.disk_used_gb, 1)} / ${number(latest.disk_total_gb, 1)} GB`,
      points: sparkPoints(pctSeries(series, 'disk_used_gb', 'disk_total_gb')),
    },
    {
      key: 'sessions',
      label: 'Active lab sessions',
      value: latest.active_sessions ?? 0,
      sub: 'starting or running',
      points: sparkPoints(values('active_sessions')),
    },
    {
      key: 'db',
      label: 'DB connections',
      value: latest.db_connections ?? 0,
      sub: 'current database',
      points: sparkPoints(values('db_connections')),
    },
    {
      key: 'rangeboxes',
      label: 'Live RangeBoxes',
      value: latest.rangebox_count ?? 0,
      sub: 'containers labelled rangebox',
      points: sparkPoints(values('rangebox_count')),
    },
    {
      key: 'containers',
      label: 'Containers',
      value: latest.docker_containers ?? 0,
      sub: 'running on the host',
      points: sparkPoints(values('docker_containers')),
    },
    {
      key: 'images',
      label: 'Docker images',
      value: latest.docker_images ?? 0,
      sub: 'local image cache',
      points: sparkPoints(values('docker_images')),
    },
  ]
})

watch(systemSubTab, (tab) => {
  if (tab !== 'metrics' && metricsTimer) {
    clearInterval(metricsTimer)
    metricsTimer = null
  }
})

onUnmounted(() => {
  if (metricsTimer) {
    clearInterval(metricsTimer)
    metricsTimer = null
  }
})

// Header system-health dot -- driven by the minimal, install-aware status.
const fetchDataIntegrity = async () => {
  dataIntegrityLoading.value = true
  dataIntegrityError.value = ''
  try {
    const { data } = await axios.get('/admin/system/data-integrity')
    dataIntegrity.value = data
    syncReviewForms()
  } catch (e) {
    dataIntegrityError.value =
      e.response?.data?.detail || 'Could not load the data-integrity status.'
  } finally {
    dataIntegrityLoading.value = false
  }
}

const fetchDashboardHealth = async () => {
  try {
    const { data } = await axios.get('/admin/system/status')
    dashboardHealthStatus.value = data.overall || 'error'
    dashboardHealthItems.value = data.items || []
  } catch {
    dashboardHealthStatus.value = 'error'
    dashboardHealthItems.value = []
  } finally {
    dashboardHealthLoaded.value = true
  }
}

// Map the status 'ok' to the 'healthy' CSS class the card styling expects.
const dashboardHealthClass = computed(() =>
  dashboardHealthStatus.value === 'ok' ? 'healthy' : dashboardHealthStatus.value
)

const dashboardHealthLabel = computed(() => {
  if (!dashboardHealthLoaded.value) return 'Checking'
  if (dashboardHealthStatus.value === 'ok') return 'Healthy'
  if (dashboardHealthStatus.value === 'warning') return 'Warning'
  return 'Critical'
})

const adminSummary = computed(() => {
  if (!statsLoaded.value) return 'Loading today’s platform status…'
  const parts = []
  if (stats.value.pending_users) {
    parts.push(`${stats.value.pending_users} approval${stats.value.pending_users === 1 ? '' : 's'} waiting`)
  }
  if (stats.value.locked_users) {
    parts.push(`${stats.value.locked_users} locked account${stats.value.locked_users === 1 ? '' : 's'}`)
  }
  if (stats.value.active_labs) {
    parts.push(`${stats.value.active_labs} active exercise${stats.value.active_labs === 1 ? '' : 's'}`)
  }
  return parts.length
    ? parts.join(' · ')
    : 'No pending approvals or locked accounts need attention right now.'
})

const attentionItems = computed(() => {
  const items = []
  if (stats.value.pending_users) {
    items.push({
      key: 'pending',
      label: `${stats.value.pending_users} pending approval${stats.value.pending_users === 1 ? '' : 's'}`,
      actionLabel: 'Review approvals',
      action: openPending,
    })
  }
  if (stats.value.locked_users) {
    items.push({
      key: 'locked',
      label: `${stats.value.locked_users} locked account${stats.value.locked_users === 1 ? '' : 's'}`,
      actionLabel: 'View locked',
      action: openLockedUsers,
    })
  }
  if (releaseCheck.value?.status === 'behind') {
    items.push({
      key: 'release',
      label: `Update available: ${releaseCheck.value.latest_tag || releaseCheck.value.latest}`,
      actionLabel: 'View upgrade path',
      action: openRelease,
    })
  }
  if (dashboardHealthLoaded.value && dashboardHealthStatus.value && dashboardHealthStatus.value !== 'ok') {
    items.push({
      key: 'health',
      label: `System health: ${dashboardHealthLabel.value}`,
      actionLabel: 'Check health',
      action: openHealth,
    })
  }
  return items
})

// Tooltip mirrors the live checks: when anything is amber or red it names the
// exact item and its plain-language detail, so the dot never alarms without
// saying why. Newlines render because the InfoTip bubble uses pre-line.
const dashboardHealthTip = computed(() => {
  if (!dashboardHealthLoaded.value) return 'Checking platform health...'
  const items = dashboardHealthItems.value
  if (!items.length) return 'The status check did not respond. The backend may be down or unreachable.'
  const bad = items.filter(i => i.status !== 'ok')
  if (!bad.length) return 'All checks passing: platform and database, disk space, active sessions, backups, and core secrets.'
  return bad.map(i => `${i.name}: ${i.detail}`).join('\n')
})


// â”€â”€ Exercise Tester functions â”€â”€

const fetchTesterLabs = async () => {
  try {
    const { data } = await axios.get('/admin/exercise-test/labs')
    testerLabList.value = data
    const tracks = new Set(data.map(l => l.track).filter(Boolean))
    testerTracks.value = [...tracks].sort()
    const cats = new Set(data.map(l => l.category).filter(Boolean))
    testerCategories.value = [...cats].sort()
    // Extract unique courses from lab data
    const courseMap = {}
    for (const lab of data) {
      for (const c of (lab.courses || [])) {
        courseMap[c.id] = c
      }
    }
    testerCourses.value = Object.values(courseMap).sort((a, b) => a.name.localeCompare(b.name))
  } catch {}
}

const fetchTesterResults = async () => {
  // Editions without the exercise tester do not ship these routes, so calling
  // them 404s on every visit and leaves the panel dead. The backend already
  // reports availability; ask it instead of guessing.
  if (!exerciseTester.value) return
  try {
    const { data } = await axios.get('/admin/exercise-test/results')
    // Always apply DB results so status badges stay current after re-tests
    const merged = { ...testerResults.value }
    for (const [slug, result] of Object.entries(data)) {
      merged[slug] = result
    }
    testerResults.value = merged
  } catch {}
}

const clearTesterResults = async () => {
  testerSections.value = []
  testerComplete.value = null
  testerResults.value = {}
  // Also clear from backend
  if (!exerciseTester.value) return
  try { await axios.delete('/admin/exercise-test/results') } catch {}
}

const runExerciseTestAll = () => {
  testerLabSelection.value = searchedTesterLabs.value.map(l => l.slug)
  nextTick(() => runExerciseTest())
}

let _testerPollTimer = null

const _processTestEvents = (events, ctx) => {
  for (const event of events) {
    if (event.type === 'started' && event.run_id) {
      testerRunId.value = event.run_id
      testerProgressTotal.value = event.total_labs || 0
      if (!testerProgressStarted.value) testerProgressStarted.value = Date.now()
    } else if (event.type === 'lab_start') {
      ctx.currentLabSlug = event.lab_slug
      ctx.currentLabName = event.lab_name
      ctx.labSections[ctx.currentLabSlug] = []
      const sep = { name: `Lab ${event.lab_index}/${event.total_labs}: ${event.lab_name}`, test_key: `_lab_${event.lab_slug}`, status: 'running', lines: [] }
      ctx.sectionMap[sep.test_key] = sep
      testerSections.value.push(sep)
    } else if (event.type === 'section_start') {
      const section = { name: event.name, test_key: event.test_key, status: 'running', lines: [] }
      ctx.sectionMap[event.test_key] = section
      testerSections.value.push(section)
      if (ctx.currentLabSlug && ctx.labSections[ctx.currentLabSlug]) {
        ctx.labSections[ctx.currentLabSlug].push(section)
      }
    } else if (event.type === 'line') {
      const sec = ctx.sectionMap[event.test_key]
      if (sec) {
        sec.lines.push({ timestamp: event.timestamp, level: event.level, message: event.message })
        testerSections.value = [...testerSections.value]
      }
    } else if (event.type === 'section_end') {
      const sec = ctx.sectionMap[event.test_key]
      if (sec) sec.status = event.status
      testerSections.value = [...testerSections.value]
    } else if (event.type === 'lab_end') {
      testerProgressCurrent.value++
      testerLabDurations.value.push(event.duration_seconds || 0)
      const sep = ctx.sectionMap[`_lab_${event.lab_slug}`]
      if (sep) {
        sep.status = event.status
        sep.lines.push({ timestamp: '', level: event.status === 'ok' ? 'ok' : 'error', message: `Completed in ${event.duration_seconds}s -- ${event.status.toUpperCase()}` })
        testerSections.value = [...testerSections.value]
      }
      const labInfo = testerLabList.value.find(l => l.slug === event.lab_slug)
      testerResults.value = {
        ...testerResults.value,
        [event.lab_slug]: {
          status: event.status,
          date: new Date().toLocaleString(),
          labName: ctx.currentLabName || event.lab_slug,
          category: labInfo?.category || '',
          duration: event.duration_seconds,
          sections: JSON.parse(JSON.stringify(ctx.labSections[event.lab_slug] || []))
        }
      }
    } else if (event.type === 'complete') {
      testerComplete.value = event
    }
  }
  // Auto-scroll terminal(s)
  nextTick(() => {
    if (testerTerminalRef.value) {
      testerTerminalRef.value.scrollTop = testerTerminalRef.value.scrollHeight
    }
    if (quickTestTerminalRef.value) {
      quickTestTerminalRef.value.scrollTop = quickTestTerminalRef.value.scrollHeight
    }
  })
}

const _startPolling = (runId) => {
  if (_testerPollTimer) { clearTimeout(_testerPollTimer); _testerPollTimer = null }
  let afterIdx = 0
  const ctx = { sectionMap: {}, labSections: {}, currentLabSlug: null, currentLabName: null }

  const poll = async () => {
    try {
      const res = await axios.get(`/admin/exercise-test/events/${runId}`, { params: { after: afterIdx } })
      const { events, status, labs_completed, event_count } = res.data
      testerProgressCurrent.value = labs_completed
      if (events && events.length) {
        _processTestEvents(events, ctx)
      }
      afterIdx = event_count
      if (status !== 'running') {
        testerRunning.value = false
        testerCancelling.value = false
        _testerPollTimer = null
        await fetchTesterResults()
        return
      }
    } catch (e) {
      console.error('Test poll error:', e)
    }
    _testerPollTimer = setTimeout(poll, 2000)
  }
  poll()
}

const runQuickTest = async (lab) => {
  quickTestSlug.value = lab.slug
  testerRunning.value = true
  testerCancelling.value = false
  testerRunId.value = null
  testerSections.value = []
  testerComplete.value = null
  testerProgressCurrent.value = 0
  testerProgressTotal.value = 0
  testerProgressStarted.value = Date.now()
  testerLabDurations.value = []
  try {
    const res = await axios.post('/admin/exercise-test', { lab_slugs: [lab.slug] })
    const { run_id, total_labs } = res.data
    testerRunId.value = run_id
    testerProgressTotal.value = total_labs
    _startPolling(run_id)
  } catch (e) {
    showAlert(`Exercise tester failed: ${e.response?.data?.detail || e.message}`, 'error')
    testerRunning.value = false
  }
}

const runExerciseTest = async () => {
  if (testerLabSelection.value.length === 0) return
  testerRunning.value = true
  testerCancelling.value = false
  testerRunId.value = null
  testerSections.value = []
  testerComplete.value = null
  testerProgressCurrent.value = 0
  testerProgressTotal.value = 0
  testerProgressStarted.value = Date.now()
  testerLabDurations.value = []

  // Send all selected labs (selection is cleared on filter change, so stale picks are not possible)
  const slugsToTest = [...testerLabSelection.value]
  if (slugsToTest.length === 0) { testerRunning.value = false; return }
  const payload = { lab_slugs: slugsToTest }
  try {
    const res = await axios.post('/admin/exercise-test', payload)
    const { run_id, total_labs } = res.data
    testerRunId.value = run_id
    testerProgressTotal.value = total_labs
    _startPolling(run_id)
  } catch (e) {
    showAlert(`Exercise tester failed: ${e.response?.data?.detail || e.message}`, 'error')
    testerRunning.value = false
  }
}

const cancelExerciseTest = async () => {
  testerCancelling.value = true
  if (testerRunId.value) {
    try {
      await axios.post('/admin/exercise-test/cancel', { run_id: testerRunId.value })
    } catch (e) {
      console.error('Cancel request failed', e)
    }
  }
  // Polling will detect status change and stop automatically.
  // Fetch persisted results after a short delay for reports.
  setTimeout(async () => {
    await fetchTesterResults()
  }, 3000)
}

const checkActiveTestRun = async () => {
  if (!exerciseTester.value) return
  try {
    const res = await axios.get('/admin/exercise-test/active')
    if (res.data.run_id && res.data.status === 'running') {
      testerRunning.value = true
      testerRunId.value = res.data.run_id
      testerProgressTotal.value = res.data.total_labs
      testerProgressCurrent.value = res.data.labs_completed
      testerProgressStarted.value = Date.now()
      testerSections.value = []
      testerComplete.value = null
      testerLabDurations.value = []
      // Restore inline quick-test panel for single-lab runs
      const slugs = res.data.lab_slugs || []
      if (slugs.length === 1 && !quickTestSlug.value) {
        quickTestSlug.value = slugs[0]
      }
      _startPolling(res.data.run_id)
    }
  } catch {}
}

const generateTestReport = async (slug) => {
  const result = testerResults.value[slug]
  if (!result) return
  const reason = requireExportReason('Why are you exporting this exercise test report?')
  if (!reason) return

  try {
    const res = await axios.post('/admin/exercise-test/report', result, {
      params: { reason },
      responseType: 'blob'
    })
    const safeName = result.labName.replace(/[^a-zA-Z0-9_-]/g, '_').toLowerCase()
    downloadBlob(new Blob([res.data], { type: 'application/pdf' }), `exercise_test_${safeName}.pdf`)
  } catch (e) {
    console.error('Failed to download exercise test report', e)
    showAlert('Failed to generate report PDF', 'error')
  }
}

// â”€â”€ Stress Tester â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

let _stressPollTimer = null

const runStressTest = async () => {
  stressRunning.value = true
  stressRunId.value = null
  stressSections.value = []
  stressResults.value = null
  stressProgressCompleted.value = 0
  stressProgressTotal.value = 0
  stressPhase.value = null

  try {
    const payload = {
      level: stressLevel.value,
      users: stressUsers.value,
      concurrent_spawns: stressConcurrentSpawns.value,
    }
    const res = await axios.post('/admin/stress-test', payload)
    stressRunId.value = res.data.run_id
    stressProgressTotal.value = res.data.users
    _startStressPolling(res.data.run_id)
  } catch (e) {
    showAlert(`Stress test failed: ${e.response?.data?.detail || e.message}`, 'error')
    stressRunning.value = false
  }
}

const _startStressPolling = (runId) => {
  if (_stressPollTimer) { clearTimeout(_stressPollTimer); _stressPollTimer = null }
  let afterIdx = 0

  const poll = async () => {
    try {
      const res = await axios.get(`/admin/stress-test/events/${runId}`, { params: { after: afterIdx } })
      const { events, status, event_count, results } = res.data
      if (events && events.length) {
        for (const event of events) {
          if (event.type === 'line') {
            stressSections.value.push(event)
          } else if (event.type === 'phase') {
            stressPhase.value = event.phase
            // Reset progress bar when entering timed phase
            if (event.phase === 'timed') {
              stressProgressCompleted.value = 0
            }
          } else if (event.type === 'progress') {
            stressProgressCompleted.value = event.completed || 0
            stressProgressTotal.value = event.total || stressProgressTotal.value
          } else if (event.type === 'endpoint_result') {
            // Update results table in real time
            if (!stressResults.value) {
              stressResults.value = { endpoints: [], total_calls: 0, total_errors: 0, error_rate: 0, error_rate_passed: true, all_thresholds_passed: true, duration_seconds: 0 }
            }
            // Check if endpoint already exists (shouldn't, but be safe)
            const existing = stressResults.value.endpoints.find(e => e.endpoint === event.endpoint)
            if (!existing) {
              stressResults.value.endpoints.push({
                endpoint: event.endpoint,
                calls: event.calls,
                p50: event.p50,
                p95: event.p95,
                p99: event.p99,
                errors: event.errors,
                passed: event.passed,
              })
            }
          } else if (event.type === 'complete' && event.results) {
            stressResults.value = event.results
          }
        }
        // Auto-scroll terminal
        nextTick(() => {
          if (stressTerminalRef.value) {
            stressTerminalRef.value.scrollTop = stressTerminalRef.value.scrollHeight
          }
        })
      }
      afterIdx = event_count

      // If results came with the response (for completed runs)
      if (results && status !== 'running') {
        stressResults.value = results
      }

      if (status !== 'running') {
        stressRunning.value = false
        _stressPollTimer = null
        return
      }
    } catch (e) {
      console.error('Stress test poll error:', e)
    }
    _stressPollTimer = setTimeout(poll, 2000)
  }
  poll()
}

const cancelStressTest = async () => {
  if (stressRunId.value) {
    try {
      await axios.post('/admin/stress-test/cancel', { run_id: stressRunId.value })
      showAlert('Cancelling stress test...')
    } catch (e) {
      console.error('Cancel stress test failed', e)
    }
  }
}

const checkActiveStressTest = async () => {
  try {
    const res = await axios.get('/admin/stress-test/active')
    if (res.data.run_id && res.data.status === 'running') {
      stressRunning.value = true
      stressRunId.value = res.data.run_id
      stressProgressTotal.value = res.data.users
      stressSections.value = []
      stressResults.value = null
      _startStressPolling(res.data.run_id)
      return
    }
    // No active test — try to restore last completed results
    if (!stressResults.value) {
      const last = await axios.get('/admin/stress-test/last-result')
      if (last.data.results) {
        stressResults.value = last.data.results
        stressLevel.value = last.data.level || 1
        stressUsers.value = last.data.users || 45
      }
    }
  } catch {}
}

const downloadStressReport = async () => {
  if (!stressResults.value) return
  const reason = requireExportReason('Why are you exporting this stress test report?')
  if (!reason) return
  try {
    const res = await axios.post('/admin/stress-test/report', stressResults.value, {
      params: { reason },
      responseType: 'blob'
    })
    const now = new Date()
    const ts = String(now.getMonth()+1).padStart(2,'0') + String(now.getDate()).padStart(2,'0') + now.getFullYear() + '_' + String(now.getHours()).padStart(2,'0') + String(now.getMinutes()).padStart(2,'0')
    const lvl = stressLevel.value || stressResults.value?.level || 1
    downloadBlob(new Blob([res.data], { type: 'application/pdf' }), `${ts}_Type${lvl}_StressTest.pdf`)
  } catch (e) {
    console.error('Failed to download stress test report', e)
    showAlert('Failed to generate report PDF', 'error')
  }
}

const stressCleanup = async () => {
  if (!confirm('Remove all stress test users and data from the database?')) return
  try {
    const res = await axios.post('/admin/stress-test/cleanup')
    showAlert(res.data.messages?.join('; ') || 'Cleanup complete')
  } catch (e) {
    showAlert(`Cleanup failed: ${e.response?.data?.detail || e.message}`, 'error')
  }
}

// â”€â”€ End Stress Tester â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

const closeVmTerminal = (vmName) => {
  const term = vmTerminals.value[vmName]
  if (term?.eventSource) term.eventSource.close()
  delete vmTerminals.value[vmName]
}

// â”€â”€ Provision event streaming (SSE) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
// Uses Server-Sent Events for real-time event delivery from the backend.
// The backend pushes events as they happen — no polling, no timers, no race conditions.
let _provisionEventSource = null

// â”€â”€ VM Definition CRUD â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

const resetVmDefForm = () => {
  Object.assign(vmDefForm, {
    container_name: '',
    display_name: '',
    description: '',
    vm_type: 'windows',
    os_version: '',
    image: 'dockurr/windows',
    ram: '4G',
    cpu_cores: '2',
    subnet: '',
    forward_ports: '',
    local_iso: '',
    setup_script: '',
    setup_script_container_path: '',
    shared_volume_host: '',
    shared_volume_container: '/storage/shared',
    two_phase: false,
    committed_tag: 'configured',
    winrm_user: '',
    winrm_pass: '',
    docker_command: '',
    environment_vars: '',
    extra_volumes: '',
    extra_cap_add: '',
    health_check_port: null,
    is_enabled: true,
  })
}

const openEditVmDef = (def, vm = null) => {
  editingVmDefId.value = def.id
  editingVmIsActive.value = vm ? (vm.status === 'running' || vm.status === 'created') : false
  Object.assign(vmDefForm, {
    container_name: def.container_name,
    display_name: def.display_name,
    description: def.description || '',
    vm_type: def.vm_type || 'windows',
    os_version: def.os_version || '',
    image: def.image,
    ram: def.ram || '4G',
    cpu_cores: def.cpu_cores || '2',
    subnet: def.subnet,
    forward_ports: Array.isArray(def.forward_ports) ? def.forward_ports.join(', ') : (def.forward_ports || ''),
    local_iso: def.local_iso || '',
    setup_script: def.setup_script || '',
    setup_script_container_path: def.setup_script_container_path || '',
    shared_volume_host: def.shared_volume_host || '',
    shared_volume_container: def.shared_volume_container || '/storage/shared',
    two_phase: def.two_phase || false,
    committed_tag: def.committed_tag || 'configured',
    winrm_user: def.winrm_user || '',
    winrm_pass: def.winrm_pass || '',
    docker_command: def.docker_command || '',
    environment_vars: def.environment_vars || '',
    extra_volumes: def.extra_volumes || '',
    extra_cap_add: def.extra_cap_add || '',
    health_check_port: def.health_check_port,
    is_enabled: def.is_enabled !== false,
  })
  showVmDefPanel.value = true
}

const getVmDefForVm = (vm) => {
  return vmDefinitions.value.find(d => d.container_name === vm.name)
}

const fetchBackups = async () => {
  backupsLoading.value = true
  try {
    const { data } = await axios.get('/admin/system/backups')
    backups.value = data.backups
  } catch (e) {
    showAlert('Failed to load backups', 'error')
  } finally {
    backupsLoading.value = false
  }
}

const fetchActivityCalendar = async () => {
  try {
    const { data } = await axios.get('/admin/system/activity-calendar')
    calendarDays.value = data.days || {}
  } catch (e) { /* silent */ }
}

const createBackup = async () => {
  creatingBackup.value = true
  try {
    const { data } = await axios.post('/admin/system/backup')
    showAlert(data.message)
    fetchBackups()
    fetchActivityCalendar()
    // A fresh backup clears the "last backup was N days ago" warning, so refresh
    // both health views now rather than leaving them stale until the 5-min poll
    // or a page reload: the top card (dashboard health) and the System panel.
    fetchDashboardHealth()
    fetchSystemStatus()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Backup failed', 'error')
  } finally {
    creatingBackup.value = false
  }
}

const downloadBackup = async (filename) => {
  const reason = (prompt(
    'Why is this backup being downloaded?\n\n' +
    'A reason of at least 5 characters is required and is recorded in the audit log.'
  ) || '').trim()
  if (reason.length < 5) {
    showAlert('A reason of at least 5 characters is required before downloading a backup.', 'error')
    return
  }
  try {
    const response = await axios.get(`/admin/system/backups/${encodeURIComponent(filename)}`, {
      params: { reason },
      responseType: 'blob'
    })
    downloadBlob(new Blob([response.data], { type: 'application/sql' }), filename)
  } catch (e) {
    showAlert(parseApiError(e, 'Failed to download backup'), 'error')
  }
}

const confirmRestore = (backup) => {
  const dateStr = formatDate(backup.created)
  if (!confirm(`RESTORE DATABASE\n\nThis will replace ALL current data with the snapshot from ${dateStr}.\n\nFilename: ${backup.filename}\n\nThis action cannot be undone. Are you sure?`)) return
  if (!confirm('Final confirmation: All current data will be overwritten. Continue?')) return
  restoreBackup(backup.filename)
}

const restoreBackup = async (filename) => {
  restoringBackup.value = true
  try {
    const { data } = await axios.post('/admin/system/restore', { filename })
    showAlert(data.message || 'Database restored successfully')
    fetchSystemStatus()
    fetchBackups()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Restore failed', 'error')
  } finally {
    restoringBackup.value = false
  }
}

const onRestoreUploadFile = (event) => {
  const file = event.target?.files?.[0] || null
  restoreUploadFile.value = file
  restoreUploadFileName.value = file?.name || ''
  restoreUploadMessage.value = ''
}

const uploadRestoreBackup = async () => {
  if (!restoreUploadFile.value) return
  const willRestore = restoreUploadImmediately.value

  if (willRestore) {
    if (!confirm(
      'RESTORE FROM ANOTHER SYSTEM\n\nThis will replace ALL current data with ' +
      'the uploaded snapshot. This action cannot be undone.\n\nContinue?'
    )) return
    if (!confirm('Final confirmation: every current account, course, and record will be overwritten. Continue?')) return
  }

  restoreUploadBusy.value = true
  restoreUploadMessage.value = ''
  try {
    const form = new FormData()
    form.append('file', restoreUploadFile.value)
    form.append('restore_now', willRestore ? 'true' : 'false')
    const { data } = await axios.post('/admin/system/restore/upload', form)
    restoreUploadMessage.value = data.message || 'Snapshot uploaded'
    showAlert(data.message || 'Snapshot uploaded')
    fetchBackups()
    fetchActivityCalendar()
    if (data.restored) {
      fetchSystemStatus()
      restoreUploadMessage.value +=
        ' If you were signed out, sign in with an account that exists in the restored snapshot.'
    }
    restoreUploadFile.value = null
    restoreUploadFileName.value = ''
  } catch (e) {
    showAlert(parseApiError(e, 'Restore upload failed'), 'error')
  } finally {
    restoreUploadBusy.value = false
  }
}

const confirmDeleteBackup = (backup) => {
  if (!confirm(`Delete snapshot "${backup.filename}"?\n\nThis cannot be undone.`)) return
  deleteBackup(backup.filename)
}

const deleteBackup = async (filename) => {
  deletingBackup.value = filename
  try {
    await axios.delete(`/admin/system/backups/${filename}`)
    showAlert('Snapshot deleted')
    fetchBackups()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Delete failed', 'error')
  } finally {
    deletingBackup.value = null
  }
}

const formatBackupSize = (bytes) => {
  if (bytes >= 1024 * 1024) return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
  return (bytes / 1024).toFixed(1) + ' KB'
}

const diskBarClass = (pct) => {
  if (pct >= 91) return 'disk-bar--critical'
  if (pct >= 76) return 'disk-bar--warning'
  return 'disk-bar--healthy'
}

const backupHeatmapData = computed(() => {
  const now = new Date()
  const oneYearAgo = new Date(now)
  oneYearAgo.setFullYear(oneYearAgo.getFullYear() - 1)
  oneYearAgo.setDate(oneYearAgo.getDate() - oneYearAgo.getDay())

  const days = calendarDays.value

  const backupTimestamps = []
  for (const b of backups.value) {
    backupTimestamps.push(new Date(b.created).getTime())
  }
  backupTimestamps.sort()
  const lastGlobalBackupTs = backupTimestamps.length
    ? backupTimestamps[backupTimestamps.length - 1] : 0
  const totalBackups = backupTimestamps.filter(
    (ts) => ts >= oneYearAgo.getTime()
  ).length

  const weeks = []
  let currentWeek = []
  const cursor = new Date(oneYearAgo)
  const startDow = cursor.getDay()
  for (let i = 0; i < startDow; i++) currentWeek.push(null)

  const monthLabels = []
  let lastMonth = -1
  let weekIdx = 0

  while (cursor <= now) {
    const m = cursor.getMonth()
    if (m !== lastMonth) {
      const names = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
      monthLabels.push({ label: names[m], col: weekIdx + 1, span: 1, key: `${cursor.getFullYear()}-${m}` })
      lastMonth = m
    }
    const key = `${cursor.getFullYear()}-${String(cursor.getMonth()+1).padStart(2,'0')}-${String(cursor.getDate()).padStart(2,'0')}`
    const dayData = days[key] || {}
    const hasBackup = (dayData.backups || 0) > 0
    const hasChanges = (dayData.changes || 0) > 0
    const dayBackupTs = dayData.last_backup_ts ? new Date(dayData.last_backup_ts).getTime() : 0
    const dayChangeTs = dayData.last_change_ts ? new Date(dayData.last_change_ts).getTime() : 0

    let color = 'none'
    let tooltip = key + ': No activity'

    if (hasBackup && hasChanges && dayChangeTs > dayBackupTs) {
      color = 'split'
      tooltip = key + ': Backup created, but changes occurred after'
    } else if (hasBackup) {
      color = 'green'
      tooltip = key + ': Snapshot created'
    } else if (hasChanges && dayChangeTs > lastGlobalBackupTs) {
      color = 'yellow'
      tooltip = key + ': System changes (not yet backed up)'
    } else if (hasChanges) {
      color = 'none'
      tooltip = key + ': System changes (covered by later backup)'
    }

    currentWeek.push({ date: key, color, tooltip })

    if (cursor.getDay() === 6) {
      weeks.push(currentWeek)
      currentWeek = []
      weekIdx++
    }
    cursor.setDate(cursor.getDate() + 1)
  }
  if (currentWeek.length > 0) {
    while (currentWeek.length < 7) currentWeek.push(null)
    weeks.push(currentWeek)
  }

  for (let i = 1; i < monthLabels.length; i++) {
    monthLabels[i-1].span = monthLabels[i].col - monthLabels[i-1].col
  }
  if (monthLabels.length > 0) {
    monthLabels[monthLabels.length-1].span = weeks.length - monthLabels[monthLabels.length-1].col + 1
  }

  return { weeks, monthLabels, totalBackups }
})

// Container logs
const viewSessionLogs = async (sessionId) => {
  viewingLogsSessionId.value = sessionId
  sessionLogsLoading.value = true
  try {
    const { data } = await axios.get(`/admin/sessions/${sessionId}/logs`)
    sessionLogs.value = data.containers
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to get logs', 'error')
  } finally {
    sessionLogsLoading.value = false
  }
}

const closeSessionLogs = () => {
  viewingLogsSessionId.value = null
  sessionLogs.value = {}
}

// Impersonation
const impersonatingSessionId = ref(null)

const impersonateSession = async (sessionId, username) => {
  // If already impersonating this session, disconnect
  if (impersonatingSessionId.value === sessionId) {
    try {
      await axios.post('/admin/impersonate/disconnect')
      impersonatingSessionId.value = null
      showAlert(`Disconnected from ${username}'s lab network`)
    } catch (e) {
      showAlert(e.response?.data?.detail || 'Failed to disconnect', 'error')
    }
    return
  }

  // Connect to new session (auto-disconnects previous)
  try {
    const { data } = await axios.post(`/admin/impersonate/${sessionId}`)
    impersonatingSessionId.value = sessionId
    showAlert(`Connected to ${data.target_user}'s lab network. Open your RangeBox to test.`)
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to impersonate. Make sure you have a standalone RangeBox running.', 'error')
  }
}

// Check impersonation status on load
const checkImpersonationStatus = async () => {
  try {
    const { data } = await axios.get('/admin/impersonate/status')
    if (data.active) {
      // Find the matching session
      const sessions = sessionsHealth.value?.sessions || []
      const match = sessions.find(s => s.user_id === data.user_id && s.lab_slug === data.lab_slug)
      if (match) impersonatingSessionId.value = match.session_id
    }
  } catch {
    // Ignore — not critical
  }
}

// Launch As Student
const showLaunchAsModal = ref(false)
const launchAsForm = reactive({ userId: '', labSlug: '' })
const launchAsLoading = ref(false)
const launchAsError = ref('')

const launchAsStudentList = computed(() => {
  return users.value
    .filter(u => u.is_approved && u.is_active && u.role !== 'admin')
    .sort((a, b) => a.username.localeCompare(b.username))
})

const launchAsLabList = computed(() => {
  return labs.value
    .filter(l => l.is_active !== false)
    .sort((a, b) => (a.name || '').localeCompare(b.name || ''))
})

const launchAsStudent = async () => {
  if (!launchAsForm.userId || !launchAsForm.labSlug) return

  launchAsLoading.value = true
  launchAsError.value = ''

  try {
    const { data } = await axios.post('/admin/impersonate/launch', {
      user_id: Number(launchAsForm.userId),
      lab_slug: launchAsForm.labSlug,
    })

    showLaunchAsModal.value = false
    launchAsForm.userId = ''
    launchAsForm.labSlug = ''

    showAlert(
      data.bridged
        ? `${data.message}. Open your RangeBox to access the lab.`
        : `${data.message}. Launch a standalone RangeBox first, then use the Impersonate button.`
    )

    // Refresh sessions to show the new admin-initiated session
    await refreshSessionsHealth()
  } catch (e) {
    launchAsError.value = e.response?.data?.detail || 'Failed to launch lab. Check that the student has no active session.'
  } finally {
    launchAsLoading.value = false
  }
}

// Curriculum state
const curriculumTracks = ref([])
const curriculumLoading = ref(false)
const expandedCurriculumTracks = ref({})
const showCreateTrackModal = ref(false)
const showEditTrackModal = ref(false)
const showCreateLevelModal = ref(false)
const showEditLevelModal = ref(false)
const trackForm = reactive({ name: '', slug: '', description: '', icon: '', color: '#3b82f6', is_active: true })
const levelForm = reactive({ name: '', description: '' })
const levelFormTrack = ref(null)
const editingTrackId = ref(null)
const editingLevelId = ref(null)

const toggleCurriculumTrack = (id) => {
  expandedCurriculumTracks.value[id] = !expandedCurriculumTracks.value[id]
}

const fetchCurriculum = async () => {
  curriculumLoading.value = true
  try {
    const { data } = await axios.get('/admin/curriculum/tracks')
    curriculumTracks.value = data
  } catch (e) {
    showAlert('Failed to load curriculum', 'error')
  } finally {
    curriculumLoading.value = false
  }
}

const createTrack = async () => {
  try {
    await axios.post('/admin/curriculum/tracks', trackForm)
    showCreateTrackModal.value = false
    Object.assign(trackForm, { name: '', slug: '', description: '', icon: '', color: '#3b82f6', is_active: true })
    fetchCurriculum()
    showAlert('Track created')
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to create track', 'error')
  }
}

const editTrack = (track) => {
  editingTrackId.value = track.id
  Object.assign(trackForm, { name: track.name, description: track.description || '', icon: track.icon || '', color: track.color || '#3b82f6', is_active: track.is_active })
  showEditTrackModal.value = true
}

const updateTrack = async () => {
  try {
    await axios.put(`/admin/curriculum/tracks/${editingTrackId.value}`, trackForm)
    showEditTrackModal.value = false
    fetchCurriculum()
    showAlert('Track updated')
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to update track', 'error')
  }
}

const deleteTrack = async (track) => {
  const msg = track.lab_count > 0
    ? `Delete track "${track.name}"?\n\nThis will remove ${track.level_count} levels and unassign ${track.lab_count} labs. Labs will not be deleted but will no longer belong to this track.`
    : `Delete track "${track.name}" and its ${track.level_count} levels?\n\nThis cannot be undone.`
  if (!confirm(msg)) return
  try {
    const { data } = await axios.delete(`/admin/curriculum/tracks/${track.id}`)
    fetchCurriculum()
    showAlert(data.message || 'Track deleted')
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to delete track', 'error')
  }
}

const openCreateLevelModal = (track) => {
  levelFormTrack.value = track
  Object.assign(levelForm, { name: '', description: '' })
  showCreateLevelModal.value = true
}

const createLevel = async () => {
  try {
    await axios.post(`/admin/curriculum/tracks/${levelFormTrack.value.id}/levels`, levelForm)
    showCreateLevelModal.value = false
    fetchCurriculum()
    showAlert('Level created')
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to create level', 'error')
  }
}

const editLevel = (level) => {
  editingLevelId.value = level.id
  Object.assign(levelForm, { name: level.name, description: level.description || '' })
  showEditLevelModal.value = true
}

const updateLevel = async () => {
  try {
    await axios.put(`/admin/curriculum/levels/${editingLevelId.value}`, levelForm)
    showEditLevelModal.value = false
    fetchCurriculum()
    showAlert('Level updated')
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to update level', 'error')
  }
}

const deleteLevel = async (level) => {
  if (!confirm(`Delete level "${level.name}"?`)) return
  try {
    await axios.delete(`/admin/curriculum/levels/${level.id}`)
    fetchCurriculum()
    showAlert('Level deleted')
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to delete level', 'error')
  }
}

// Create Lab state
const showCreateLabModal = ref(false)
const createLabMode = ref('yaml')
const createLabForm = reactive({
  name: '', slug: '', description: '', scenario: '', difficulty: 'beginner', category: 'general',
  duration_minutes: 60, level_id: null, compose_file: '', flag: '', visibility: 'public',
  lab_yaml: '', objectives: '', hints: '',
  nice: { work_role: [], task: [], knowledge: [], skill: [] },
})
const yamlParsed = ref(null)
const yamlParseError = ref('')

const openCreateLabModal = () => {
  Object.assign(createLabForm, {
    name: '', slug: '', description: '', scenario: '', difficulty: 'beginner', category: 'general',
    duration_minutes: 60, level_id: null, compose_file: '', flag: '', visibility: 'public',
    lab_yaml: '', objectives: '', hints: '',
    nice: { work_role: [], task: [], knowledge: [], skill: [] },
  })
  createLabMode.value = 'yaml'
  yamlParsed.value = null
  yamlParseError.value = ''
  if (curriculumTracks.value.length === 0) fetchCurriculum()
  showCreateLabModal.value = true
}

const parseLabYaml = () => {
  yamlParsed.value = null
  yamlParseError.value = ''
  if (!createLabForm.lab_yaml.trim()) return
  try {
    // Simple YAML parser for lab.yaml — handles the key fields we need
    const text = createLabForm.lab_yaml
    const parsed = {}
    // Extract simple key: value fields
    const simpleFields = ['title', 'name', 'description', 'difficulty', 'category', 'estimated_time', 'duration_minutes', 'flag', 'visibility']
    for (const field of simpleFields) {
      const match = text.match(new RegExp(`^${field}:\\s*(?:"([^"]*?)"|'([^']*?)'|(.+?))\\s*$`, 'm'))
      if (match) parsed[field] = (match[1] ?? match[2] ?? match[3]).trim()
    }
    // Extract scenario (multiline block after "scenario: |")
    const scenarioMatch = text.match(/^scenario:\s*\|\s*\n((?:[ \t]+.+\n?)+)/m)
    if (scenarioMatch) parsed.scenario = scenarioMatch[1].replace(/^ {2}/gm, '').trim()
    // Extract learning outcome count (canonical key, legacy objectives fallback)
    const objMatches = text.match(/^(?:learning_outcomes|objectives):\s*\n((?:\s*-\s*.+\n?)+)/m)
    if (objMatches) {
      const items = objMatches[1].match(/^\s*-\s*(.+)/gm)
      parsed.outcomes_count = items ? items.length : 0
    }
    // Extract mapped skills count
    const skillMatches = text.match(/^mapped_skills:\s*\n((?:\s*-\s*.+\n?)+)/m)
    if (skillMatches) {
      const items = skillMatches[1].match(/^\s*-\s*(.+)/gm)
      parsed.skills_count = items ? items.length : 0
    }
    // Extract prerequisites count
    const prereqMatches = text.match(/^prerequisites:\s*\n((?:\s*-\s*.+\n?)+)/m)
    if (prereqMatches) {
      const items = prereqMatches[1].match(/^\s*-\s*(.+)/gm)
      parsed.prerequisites_count = items ? items.length : 0
    }
    // Extract hints count
    const hintMatches = text.match(/^hints:\s*\n((?:\s+.+\n?)+)/m)
    if (hintMatches) {
      const items = hintMatches[1].match(/^\s*-\s*text:/gm)
      parsed.hints_count = items ? items.length : 0
    }
    // Extract test steps count
    const testMatch = text.match(/^test:\s*\n\s*steps:\s*\n((?:\s+.+\n?)+)/m)
    if (testMatch) {
      const items = testMatch[1].match(/^\s*-\s*name:/gm)
      parsed.test_steps_count = items ? items.length : 0
    }
    yamlParsed.value = parsed
    // Auto-fill form fields from parsed YAML
    if (parsed.title || parsed.name) createLabForm.name = parsed.title || parsed.name
    if (parsed.difficulty) createLabForm.difficulty = parsed.difficulty
    if (parsed.category) createLabForm.category = parsed.category
    if (parsed.estimated_time || parsed.duration_minutes) createLabForm.duration_minutes = parseInt(parsed.estimated_time || parsed.duration_minutes) || 60
    if (parsed.flag) createLabForm.flag = parsed.flag
    if (parsed.visibility) createLabForm.visibility = parsed.visibility
    if (parsed.description) createLabForm.description = parsed.description
  } catch (e) {
    yamlParseError.value = 'Failed to parse YAML: ' + e.message
  }
}

const createNewLab = async () => {
  try {
    const payload = { ...createLabForm }
    if (!payload.level_id) delete payload.level_id
    // Clean up empty strings to let backend use YAML-parsed values
    for (const key of ['scenario', 'objectives', 'hints', 'flag', 'lab_yaml']) {
      if (!payload[key]) delete payload[key]
    }
    await axios.post('/admin/labs', payload)
    showCreateLabModal.value = false
    showAlert('Exercise created')
    fetchAll()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to create exercise', 'error')
  }
}

// Compose modal state
const showLabEditModal = ref(false)
const labEditTab = ref('details')

// Delegates to the shared global toast (components/Toast.vue), which also
// carries the FastAPI 422 normalization this function used to do inline.
// Kept as a wrapper so the ~150 existing call sites stay unchanged.
const showAlert = (message, type = 'success') => showToast(message, type, 5000)

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  // Backend stores naive UTC — append 'Z' so JS knows it's UTC, then display in CST
  const d = new Date(dateStr.endsWith('Z') || dateStr.includes('+') ? dateStr : dateStr + 'Z')
  return d.toLocaleString('en-US', { timeZone: getUserTimeZone() })
}

const isDiagnosticEvent = (event) => {
  if (event.actor_role === 'admin') return true
  if (event.detail) {
    try {
      const obj = JSON.parse(event.detail)
      if (obj.source === 'diagnostic') return true
    } catch {}
  }
  return false
}

const formatActivityDetail = (detail) => {
  if (!detail) return ''
  try {
    const obj = JSON.parse(detail)
    const parts = []
    if (obj.time_to_solve_seconds != null) {
      const mins = Math.floor(obj.time_to_solve_seconds / 60)
      const secs = obj.time_to_solve_seconds % 60
      parts.push(mins > 0 ? `Solve time: ${mins}m ${secs}s` : `Solve time: ${secs}s`)
    }
    if (obj.attempts != null) parts.push(`Attempts: ${obj.attempts}`)
    if (obj.hints_used != null) parts.push(`Hints: ${obj.hints_used}`)
    if (obj.hint_number != null) parts.push(`Hint #${obj.hint_number}`)
    for (const [k, v] of Object.entries(obj)) {
      if (['time_to_solve_seconds', 'attempts', 'hints_used', 'hint_number', 'source'].includes(k)) continue
      parts.push(`${k.replace(/_/g, ' ')}: ${v}`)
    }
    return parts.join(' · ')
  } catch {
    return detail
  }
}

const fetchAll = async () => {
  try {
    const [statsRes, usersRes, pendingRes, labsRes, sessionsRes, historyRes, vpnPeersRes, vpnStatusRes] = await Promise.all([
      axios.get('/admin/stats'),
      axios.get('/admin/users'),
      axios.get('/admin/users/pending'),
      axios.get('/admin/labs'),
      axios.get('/admin/sessions/active'),
      axios.get('/admin/sessions/history', { params: { per_page: 50 } }),
      axios.get('/admin/vpn/peers').catch(() => ({ data: { peers: [] } })),
      axios.get('/admin/vpn/status').catch(() => ({ data: { registered_count: 0, unregistered_count: 0, registered: [], unregistered: [] } }))
    ])
    stats.value = statsRes.data
    statsLoaded.value = true
    users.value = usersRes.data
    syncNewRegistrationsFromUsers()
    pendingUsers.value = sortPendingUsers(pendingRes.data)
    labs.value = labsRes.data
    activeSessions.value = sessionsRes.data
    // Session history now returns paginated response
    sessionHistory.value = historyRes.data.sessions || historyRes.data
    sessionHistoryTotal.value = historyRes.data.total || 0
    sessionHistoryPages.value = historyRes.data.pages || 0
    sessionHistoryPage.value = historyRes.data.page || 1
    vpnPeers.value = vpnPeersRes.data.peers || []
    vpnStatus.value = vpnStatusRes.data
    registrationPollReady.value = true
  } catch (e) {
    showAlert('Failed to load data', 'error')
  }
  // Load session health in background — it queries Docker per-session and can take 30s+
  axios.get('/admin/sessions/health').then(res => {
    sessionsHealth.value = res.data
    checkImpersonationStatus()
  }).catch(() => {})
}

const refreshSessionsHealth = async () => {
  loadingHealth.value = true
  try {
    const { data } = await axios.get('/admin/sessions/health')
    sessionsHealth.value = data
  } catch (e) {
    showAlert('Failed to refresh session health', 'error')
  } finally {
    loadingHealth.value = false
  }
}

const formatTimeRemaining = (seconds) => {
  if (!seconds || seconds <= 0) return '00:00:00'
  const hrs = Math.floor(seconds / 3600)
  const mins = Math.floor((seconds % 3600) / 60)
  const secs = seconds % 60
  return `${String(hrs).padStart(2, '0')}:${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`
}

const pollNewRegistrations = async () => {
  if (!registrationPollReady.value || registrationPollInFlight) return
  if (document.visibilityState === 'hidden') return
  registrationPollInFlight = true
  try {
    const { data: nextStats } = await axios.get('/admin/stats')
    const totalIncreased = (nextStats.total_users || 0) > (stats.value.total_users || 0)
    const pendingIncreased = (nextStats.pending_users || 0) > (stats.value.pending_users || 0)
    if (!totalIncreased && !pendingIncreased) {
      stats.value = nextStats
      statsLoaded.value = true
      return
    }

    const [usersRes, pendingRes] = await Promise.all([
      axios.get('/admin/users'),
      axios.get('/admin/users/pending')
    ])
    const known = new Set(users.value.map(u => u.id))
    const fresh = usersRes.data.filter(u => !known.has(u.id))
    users.value = usersRes.data
    pendingUsers.value = sortPendingUsers(pendingRes.data)
    stats.value = nextStats
    statsLoaded.value = true

    syncNewRegistrationsFromUsers()

    if (fresh.length) {
      const existing = new Set(newRegistrations.value.map(u => u.id))
      const added = fresh.filter(u => !existing.has(u.id))
      newRegistrations.value = [...added, ...newRegistrations.value]
      if (added.length) {
        const names = added.slice(0, 3).map(u => maskUsername(u.username)).join(', ')
        const extra = added.length > 3 ? ` and ${added.length - 3} more` : ''
        showToast(
          added.length === 1
            ? `New registration: ${names}`
            : `${added.length} new registrations: ${names}${extra}`,
          'info',
          10000
        )
      }
    }
  } catch {
    // Best-effort polling: a transient failure must not interrupt the admin.
  } finally {
    registrationPollInFlight = false
  }
}

const reviewNewRegistrations = () => {
  const first = newRegistrations.value[0]
  if (newRegistrationHasPending.value) {
    activeTab.value = 'pending'
  } else {
    activeTab.value = 'users'
    userSearch.value = newRegistrations.value.length === 1 && first ? first.username : ''
    userPage.value = 1
  }
  newRegistrations.value = []
}

const dismissNewRegistrations = () => {
  newRegistrations.value = []
}

const onAdminVisibilityChange = () => {
  if (document.visibilityState === 'visible') pollNewRegistrations()
}

onMounted(async () => {
  await fetchAll()
  fetchDashboardHealth()
  fetchReleaseCheck()
  fetchRangeboxCapacity()
  healthPollTimer = setInterval(fetchDashboardHealth, 5 * 60 * 1000)
  releasePollTimer = setInterval(() => fetchReleaseCheck(), 15 * 60 * 1000)
  registrationPollTimer = setInterval(pollNewRegistrations, REGISTRATION_POLL_MS)
  document.addEventListener('visibilitychange', onAdminVisibilityChange)
})

onUnmounted(() => {
  if (healthPollTimer) clearInterval(healthPollTimer)
  if (releasePollTimer) { clearInterval(releasePollTimer); releasePollTimer = null }
  if (registrationPollTimer) { clearInterval(registrationPollTimer); registrationPollTimer = null }
  document.removeEventListener('visibilitychange', onAdminVisibilityChange)
  if (_testerPollTimer) { clearTimeout(_testerPollTimer); _testerPollTimer = null }
  if (_provisionEventSource) { _provisionEventSource.close(); _provisionEventSource = null }
})

/**
 * Extract a human-readable error message from an API error response.
 * Handles both string details (HTTPException) and array details (Pydantic 422).
 */
const parseApiError = (error, fallback = 'An error occurred') => {
  const detail = error.response?.data?.detail
  if (!detail) return fallback
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    return detail
      .map(err => {
        const field = err.loc?.slice(-1)[0] || 'field'
        const label = field.replace(/_/g, ' ')
        return `${label.charAt(0).toUpperCase() + label.slice(1)}: ${err.msg}`
      })
      .join('. ')
  }
  return fallback
}

/**
 * Validate a password against complexity requirements.
 * Returns an array of failure reasons (empty if valid).
 */
const validatePasswordComplexity = (password) => {
  const errors = []
  if (!password || password.length < 8) errors.push('Password must be at least 8 characters')
  if (password && !/[A-Z]/.test(password)) errors.push('Password must contain at least one uppercase letter')
  if (password && !/[a-z]/.test(password)) errors.push('Password must contain at least one lowercase letter')
  if (password && !/[0-9]/.test(password)) errors.push('Password must contain at least one number')
  return errors
}

// User actions
const exportUsers = async () => {
  const reason = userExportReason.value.trim()
  if (reason.length < 5) {
    showAlert('Enter a reason of at least 5 characters before exporting.', 'error')
    return
  }
  userExporting.value = true
  try {
    const response = await axios.get('/admin/users/export', {
      params: {
        include_avatars: userExportIncludeAvatars.value,
        reason
      },
      responseType: 'blob'
    })
    const filename = filenameFromDisposition(
      response.headers?.['content-disposition'],
      'swocts-cyber-range-users.json'
    )
    downloadBlob(new Blob([response.data], { type: 'application/json' }), filename)
    userExportReason.value = ''
    showAlert('User export downloaded. Treat the file as sensitive.')
  } catch (e) {
    showAlert(parseApiError(e, 'Failed to export users'), 'error')
  } finally {
    userExporting.value = false
  }
}

const onUserImportFile = (event) => {
  const file = event.target?.files?.[0] || null
  userImportFile.value = file
  userImportFileName.value = file?.name || ''
  userImportResult.value = null
}

const submitUserImport = async (dryRun) => {
  if (!userImportFile.value) return
  userImportBusy.value = true
  userImportDryRun.value = dryRun
  userImportResult.value = null
  try {
    let payload
    try {
      payload = JSON.parse(await userImportFile.value.text())
    } catch (e) {
      showAlert('That file is not valid JSON.', 'error')
      return
    }
    const { data } = await axios.post('/admin/users/import', {
      payload,
      update: userImportUpdate.value,
      dry_run: dryRun
    })
    userImportResult.value = data
    if (dryRun) {
      showAlert(
        `Preview: ${data.created} would be created, ${data.updated} updated, ` +
        `${data.skipped} skipped, ${data.errors} error(s).`
      )
    } else {
      showAlert(
        `Import complete: ${data.created} created, ${data.updated} updated, ` +
        `${data.skipped} skipped, ${data.errors} error(s).`
      )
      fetchAll()
    }
  } catch (e) {
    showAlert(parseApiError(e, 'User import failed'), 'error')
  } finally {
    userImportBusy.value = false
  }
}

const previewUserImport = () => submitUserImport(true)

const importUsers = async () => {
  if (!userImportFile.value) return
  const mode = userImportUpdate.value
    ? 'Existing usernames will be updated with the imported values.'
    : 'Existing usernames will be skipped.'
  if (!confirm(`Import users from ${userImportFileName.value}?\n\n${mode}\n\nContinue?`)) return
  await submitUserImport(false)
}

const createUser = async () => {
  // Frontend validation
  const errors = []
  if (!newUser.username || newUser.username.trim().length < 3) {
    errors.push('Username must be at least 3 characters')
  } else if (!/^[a-zA-Z][a-zA-Z0-9_-]*$/.test(newUser.username)) {
    errors.push('Username must start with a letter and contain only letters, numbers, underscores, and hyphens')
  }
  if (!newUser.email || !/^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$/.test(newUser.email)) {
    errors.push('A valid email address is required')
  }
  errors.push(...validatePasswordComplexity(newUser.password))
  if (newUser.age_band === 'under_13' && !newUser.parental_consent_reference.trim()) {
    errors.push('An under-13 account requires a parental or guardian consent reference')
  }
  if (errors.length) {
    showAlert(errors.join('. '), 'error')
    return
  }

  try {
    await axios.post('/admin/users/create', newUser)
    showAlert('User created successfully')
    Object.assign(newUser, {
      username: '',
      email: '',
      first_name: '',
      last_name: '',
      password: '',
      is_approved: false,
      role: 'student',
      age_band: '18_plus',
      parental_consent_reference: ''
    })
    showCreateForm.value = false
    fetchAll()
  } catch (e) {
    showAlert(parseApiError(e, 'Failed to create user'), 'error')
  }
}

const approveUser = async (id) => {
  try {
    await axios.post(`/admin/users/approve?user_id=${id}&approved=true`)
    showAlert('User approved')
    fetchAll()
  } catch (e) {
    showAlert('Failed to approve user', 'error')
  }
}

const unlockUser = async (id) => {
  try {
    await axios.post(`/admin/users/${id}/unlock`)
    showAlert('User unlocked')
    fetchAll()
  } catch (e) {
    showAlert('Failed to unlock user', 'error')
  }
}

const toggleUserActive = async (user) => {
  // Prevent admin from disabling themselves
  try {
    const me = JSON.parse(localStorage.getItem('user') || '{}')
    if (user.id === me.id && user.is_active) {
      showAlert('You cannot disable your own account', 'error')
      return
    }
  } catch {}
  try {
    await axios.put(`/admin/users/${user.id}`, { is_active: !user.is_active })
    showAlert(user.is_active ? `${user.username} disabled` : `${user.username} enabled`)
    fetchAll()
  } catch (e) {
    showAlert('Failed to toggle user status', 'error')
  }
}

const deleteUser = async (id) => {
  const target = users.value.find((u) => u.id === id)
    || pendingUsers.value.find((u) => u.id === id)
  const label = target?.username || `user #${id}`
  const typed = window.prompt(
    `Permanently delete ${label} and all personal data?\n\n`
    + 'This removes their profile, VPN config, progress, badges, enrolments '
    + 'and activity history. It cannot be undone.\n\n'
    + `Type ${label} to confirm.`
  )
  if (typed === null) return
  if (typed.trim() !== label) {
    showAlert('Deletion cancelled: the username did not match', 'error')
    return
  }

  try {
    await axios.delete(`/admin/users/${id}`)
    showAlert('User and personal data deleted')
    fetchAll()
  } catch (e) {
    const detail = e.response?.data?.detail
    if (detail && typeof detail === 'object') {
      const courses = detail.details?.courses || []
      if (detail.code === 'owned_courses') {
        showAlert(
          `Cannot delete: this account owns ${courses.length} course(s). `
          + 'Transfer them in Admin â†’ Courses â†’ Manage, then try again.',
          'error'
        )
      } else {
        showAlert(detail.message || 'Failed to delete user', 'error')
      }
    } else {
      showAlert(detail || 'Failed to delete user', 'error')
    }
  }
}

const displayName = (user) => {
  if (!user) return 'Loading account…'
  const fullName = [user.first_name, user.last_name].filter(Boolean).join(' ').trim()
  return fullName || user.username || 'User'
}

const userInitials = (user) => {
  if (!user) return '?'
  const parts = [user.first_name, user.last_name].filter(Boolean)
  if (parts.length) {
    return parts.map((part) => part[0]).join('').slice(0, 2).toUpperCase()
  }
  return (user.username || '?').slice(0, 2).toUpperCase()
}

const userRole = (user) => user?.role || (user?.is_admin ? 'admin' : 'student')

const userRoleLabel = (user) => {
  const role = userRole(user)
  return role === 'admin' ? 'Admin' : role === 'instructor' ? 'Instructor' : 'Student'
}

const userRoleBadgeClass = (user) => {
  const role = userRole(user)
  if (role === 'admin') return 'status-badge--admin'
  if (role === 'instructor') return 'status-badge--instructor'
  return 'status-badge--approved'
}

const userAccountStatusLabel = (user) => {
  if (!user) return 'Loading'
  if (user.is_locked) return 'Locked'
  if (!user.is_approved) return 'Pending approval'
  if (user.is_active === false) return 'Disabled'
  return 'Active'
}

const userAccountBadgeClass = (user) => {
  if (!user) return 'status-badge--pending'
  if (user.is_locked) return 'status-badge--locked'
  if (!user.is_approved) return 'status-badge--pending'
  if (user.is_active === false) return 'status-badge--locked'
  return 'status-badge--approved'
}

const openEditUserFromDetails = () => {
  if (!userDetails.value) return
  showUserDetailsModal.value = false
  openEditUserModal(userDetails.value)
}

const openUserDetailsModal = async (userId) => {
  userIdBeingViewed.value = userId
  userCompletionFilter.value = ''
  showUserDetailsModal.value = true
  loadingUserDetails.value = true
  userDetails.value = null

  try {
    const { data } = await axios.get(`/admin/users/${userId}/details`)
    userDetails.value = data
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to load user details', 'error')
    userDetails.value = null
  } finally {
    loadingUserDetails.value = false
  }
}

const resetLabForUser = async (userId, labId, labName) => {
  if (!confirm(`Are you sure you want to reset "${labName}" for this user? This will:\n\n- Delete the completion record\n- Clear all flag attempts and hint requests\n- Stop any active session for this exercise\n\nThe user will be able to replay this exercise from the beginning.`)) {
    return
  }
  
  resettingLab.value = true
  try {
    const { data } = await axios.post(`/admin/users/${userId}/labs/${labId}/reset`)
    showAlert(data.message || 'Exercise reset successfully', 'success')
    // Refresh user details
    await openUserDetailsModal(userId)
    // Refresh main user list
    fetchAll()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to reset exercise', 'error')
  } finally {
    resettingLab.value = false
  }
}

const openEditUserModal = (user) => {
  editUser.value = user
  editForm.username = user.username || ''
  editForm.email = user.email || ''
  editForm.first_name = user.first_name || ''
  editForm.last_name = user.last_name || ''
  editForm.is_approved = user.is_approved || false
  editForm.role = user.role || 'student'
  editForm.is_active = user.is_active !== undefined ? user.is_active : true
  editForm.must_change_password = user.must_change_password || false
  editForm.age_band = user.age_band || null
  editForm.parental_consent_reference = user.parental_consent_reference || ''

  // Clear errors and any previous privileged reset state.
  editErrors.username = ''
  editErrors.email = ''
  editErrors.consent = ''
  editErrorMessage.value = ''
  editSuccessMessage.value = ''
  cancelPasswordReset()

  showEditUserModal.value = true
}

const closeEditUserModal = () => {
  cancelPasswordReset()
  showEditUserModal.value = false
}

const validateEditForm = () => {
  let isValid = true
  
  // Clear previous errors
  editErrors.username = ''
  editErrors.email = ''
  editErrors.consent = ''

  if (editForm.age_band === 'under_13' && !editForm.parental_consent_reference.trim()) {
    editErrors.consent =
      'An under-13 account requires a parental or guardian consent reference.'
    isValid = false
  }
  
  // Validate username if provided
  if (editForm.username) {
    if (editForm.username.length < 3 || editForm.username.length > 50) {
      editErrors.username = 'Username must be between 3 and 50 characters'
      isValid = false
    } else if (!/^[a-zA-Z][a-zA-Z0-9_-]*$/.test(editForm.username)) {
      editErrors.username = 'Username must start with a letter and contain only letters, numbers, underscores, and hyphens'
      isValid = false
    }
  }
  
  // Validate email if provided
  if (editForm.email) {
    const emailRegex = /^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$/
    if (!emailRegex.test(editForm.email)) {
      editErrors.email = 'Invalid email format'
      isValid = false
    }
  }
  
  return isValid
}

const saveUserEdits = async () => {
  editErrorMessage.value = ''
  editSuccessMessage.value = ''
  
  if (!validateEditForm()) {
    return
  }
  
  editLoading.value = true
  
  try {
    // Build update payload - only include fields that have changed
    const payload = {}
    
    if (editForm.username !== editUser.value.username) {
      payload.username = editForm.username
    }
    if (editForm.email !== editUser.value.email) {
      payload.email = editForm.email
    }
    if ((editForm.first_name || '') !== (editUser.value.first_name || '')) {
      payload.first_name = editForm.first_name.trim()
    }
    if ((editForm.last_name || '') !== (editUser.value.last_name || '')) {
      payload.last_name = editForm.last_name.trim()
    }
    if (editForm.is_approved !== editUser.value.is_approved) {
      payload.is_approved = editForm.is_approved
    }
    if (editForm.role !== (editUser.value.role || 'student')) {
      payload.role = editForm.role
    }
    if (editForm.is_active !== (editUser.value.is_active !== undefined ? editUser.value.is_active : true)) {
      payload.is_active = editForm.is_active
    }
    if (editForm.must_change_password !== (editUser.value.must_change_password || false)) {
      payload.must_change_password = editForm.must_change_password
    }
    if ((editForm.age_band || null) !== (editUser.value.age_band || null)) {
      payload.age_band = editForm.age_band || null
    }
    if ((editForm.parental_consent_reference || '') !== (editUser.value.parental_consent_reference || '')) {
      payload.parental_consent_reference = editForm.parental_consent_reference.trim() || null
    }
    
    await axios.put(`/admin/users/${editUser.value.id}`, payload)
    
    editSuccessMessage.value = 'User updated successfully'
    showAlert('User updated successfully')
    
    // Refresh user list
    await fetchAll()
    
    // Close modal after short delay
    setTimeout(() => {
      closeEditUserModal()
    }, 1000)
  } catch (error) {
    const msg = parseApiError(error, 'Failed to update user. Please try again.')
    editErrorMessage.value = msg
    showAlert(msg, 'error')
  } finally {
    editLoading.value = false
  }
}

// Password reset is a separate privileged action. It is deliberately not part
// of the normal profile update: it requires re-authentication, revokes target
// sessions, and forces a password change.
const openPasswordReset = () => {
  passwordResetForm.confirmUsername = ''
  passwordResetForm.adminPassword = ''
  passwordResetForm.newPassword = ''
  passwordResetForm.confirmPassword = ''
  passwordResetForm.mustChangePassword = true
  passwordResetErrors.confirmUsername = ''
  passwordResetErrors.adminPassword = ''
  passwordResetErrors.newPassword = ''
  passwordResetErrors.confirmPassword = ''
  passwordResetMessage.value = ''
  showAdminPassword.value = false
  showResetPassword.value = false
  showResetConfirmPassword.value = false
  showPasswordReset.value = true
  nextTick(() => document.getElementById('reset-confirm-username')?.focus())
}

const cancelPasswordReset = () => {
  showPasswordReset.value = false
  passwordResetForm.confirmUsername = ''
  passwordResetForm.adminPassword = ''
  passwordResetForm.newPassword = ''
  passwordResetForm.confirmPassword = ''
  passwordResetErrors.confirmUsername = ''
  passwordResetErrors.adminPassword = ''
  passwordResetErrors.newPassword = ''
  passwordResetErrors.confirmPassword = ''
  passwordResetMessage.value = ''
  showAdminPassword.value = false
  showResetPassword.value = false
  showResetConfirmPassword.value = false
}

const submitPasswordReset = async () => {
  if (!editUser.value) return

  passwordResetErrors.confirmUsername = ''
  passwordResetErrors.adminPassword = ''
  passwordResetErrors.newPassword = ''
  passwordResetErrors.confirmPassword = ''
  passwordResetMessage.value = ''

  let valid = true
  if (passwordResetForm.confirmUsername.trim() !== editUser.value.username) {
    passwordResetErrors.confirmUsername = `Type ${editUser.value.username} exactly to confirm`
    valid = false
  }
  if (!passwordResetForm.adminPassword) {
    passwordResetErrors.adminPassword = 'Enter your admin password to re-authenticate'
    valid = false
  }
  const complexityErrors = validatePasswordComplexity(passwordResetForm.newPassword)
  if (complexityErrors.length) {
    passwordResetErrors.newPassword = complexityErrors[0]
    valid = false
  }
  if (passwordResetForm.newPassword !== passwordResetForm.confirmPassword) {
    passwordResetErrors.confirmPassword = 'Passwords do not match'
    valid = false
  }
  if (!valid) return

  passwordResetLoading.value = true
  try {
    const { data } = await axios.post(
      `/admin/users/${editUser.value.id}/reset-password`,
      {
        new_password: passwordResetForm.newPassword,
        admin_password: passwordResetForm.adminPassword,
        must_change_password: passwordResetForm.mustChangePassword,
      }
    )
    const message = data.message || `Password reset for ${editUser.value.username}`
    passwordResetMessage.value = `${message}. Existing sessions were revoked.`
    showAlert(passwordResetMessage.value)
    editUser.value.must_change_password = passwordResetForm.mustChangePassword

    // Never keep the secrets in the component after the request completes.
    passwordResetForm.adminPassword = ''
    passwordResetForm.newPassword = ''
    passwordResetForm.confirmPassword = ''
    passwordResetForm.confirmUsername = ''
    showAdminPassword.value = false
    showResetPassword.value = false
    showResetConfirmPassword.value = false
    showPasswordReset.value = false

    await fetchAll()
  } catch (error) {
    const status = error.response?.status
    const detail = error.response?.data?.detail
    if (status === 403) {
      passwordResetErrors.adminPassword = detail || 'Your admin password is incorrect'
    } else if (status === 400) {
      passwordResetErrors.newPassword = detail || 'The password reset was rejected'
    } else {
      passwordResetErrors.newPassword = detail || 'Failed to reset password. Please try again.'
    }
    showAlert(detail || 'Failed to reset password. Please try again.', 'error')
  } finally {
    passwordResetLoading.value = false
  }
}

// Exercise export/import actions
const openImportExercise = () => {
  showImportExerciseModal.value = true
  importFile.value = null
  importTrack.value = ''
  importLevelId.value = ''
  importName.value = ''
  importFlag.value = ''
  importReuseFlag.value = false
  importError.value = ''
  importResult.value = null
  if (curriculumTracks.value.length === 0) fetchCurriculum()
}

const closeImportExercise = () => {
  if (!importingExercise.value) showImportExerciseModal.value = false
}

const handleImportFile = (event) => {
  const file = event.target.files?.[0]
  importError.value = ''
  importResult.value = null
  if (!file) {
    importFile.value = null
    return
  }
  if (!file.name.toLowerCase().endsWith('.zip')) {
    importFile.value = null
    importError.value = 'Choose a .zip file.'
    event.target.value = ''
    return
  }
  importFile.value = file
}

const submitImportExercise = async () => {
  if (!importFile.value || !importTrack.value || !importLevelId.value) return
  importingExercise.value = true
  importError.value = ''
  importResult.value = null
  const form = new FormData()
  form.append('file', importFile.value)
  form.append('track', importTrack.value)
  form.append('level_id', String(importLevelId.value))
  if (importName.value.trim()) form.append('name', importName.value.trim())
  if (importFlag.value.trim()) form.append('flag', importFlag.value.trim())
  if (importReuseFlag.value) form.append('reuse_flag', 'true')
  try {
    const { data } = await axios.post('/admin/labs/import', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    importResult.value = data
    await fetchAll()
  } catch (e) {
    importError.value =
      e.response?.data?.detail || 'Could not import the exercise.'
  } finally {
    importingExercise.value = false
  }
}

const exportExercise = async (lab) => {
  try {
    const response = await axios.get(`/admin/labs/${lab.id}/export`, {
      responseType: 'blob',
    })
    const filename = filenameFromDisposition(
      response.headers?.['content-disposition'],
      `${lab.slug || 'exercise'}-export.zip`
    )
    downloadBlob(response.data, filename)
    showAlert(`Exported ${lab.name}. The flag is replaced with a placeholder.`)
  } catch (e) {
    showAlert(
      'Failed to export exercise: ' + (e.response?.data?.detail || e.message),
      'error'
    )
  }
}

// Disk management actions
const formatBytes = (bytes) => {
  if (bytes >= 1073741824) return (bytes / 1073741824).toFixed(1) + ' GB'
  if (bytes >= 1048576) return (bytes / 1048576).toFixed(1) + ' MB'
  if (bytes >= 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return bytes + ' B'
}

const fetchDiskUsage = async () => {
  diskUsageLoading.value = true
  try {
    const { data } = await axios.get('/admin/docker/disk-usage')
    diskUsage.value = data
  } catch (e) {
    showAlert('Failed to load disk usage: ' + (e.response?.data?.detail || e.message), 'error')
  } finally {
    diskUsageLoading.value = false
  }
}

const openDiskManagement = () => {
  showDiskModal.value = true
  fetchDiskUsage()
}

const pruneImages = async () => {
  if (!confirm('Remove all unused Docker images?\n\nExercises will rebuild their images on next student launch (1-3 minute delay).')) return
  pruningImages.value = true
  try {
    const { data } = await axios.post('/admin/docker/prune-images')
    showAlert(data.message)
    fetchDiskUsage()
  } catch (e) {
    showAlert('Failed to prune images: ' + (e.response?.data?.detail || e.message), 'error')
  } finally {
    pruningImages.value = false
  }
}

const pruneBuildCache = async () => {
  if (!confirm('Remove Docker build cache?\n\nFuture image builds will take longer as cached layers must be rebuilt from scratch.')) return
  pruningBuildCache.value = true
  try {
    const { data } = await axios.post('/admin/docker/prune-build-cache')
    showAlert(data.message)
    fetchDiskUsage()
  } catch (e) {
    showAlert('Failed to prune build cache: ' + (e.response?.data?.detail || e.message), 'error')
  } finally {
    pruningBuildCache.value = false
  }
}

const deleteLabImages = async (lab) => {
  if (!confirm(`Delete cached Docker images for "${lab.name}"?\n\nThe exercise will rebuild on its next launch (1-3 minute delay for the first student).`)) return
  deletingLabImages.value = { ...deletingLabImages.value, [lab.id]: true }
  try {
    const { data } = await axios.delete(`/admin/labs/${lab.id}/images`)
    showAlert(data.message)
  } catch (e) {
    showAlert('Failed to delete images: ' + (e.response?.data?.detail || e.message), 'error')
  } finally {
    deletingLabImages.value = { ...deletingLabImages.value, [lab.id]: false }
  }
}

// Lab actions
const toggleLab = async (id) => {
  try {
    await axios.post(`/admin/labs/${id}/toggle`)
    fetchAll()
  } catch (e) {
    showAlert('Failed to toggle exercise', 'error')
  }
}

const openLabEditModal = async (lab) => {
  try {
    const [{ data }, _] = await Promise.all([
      axios.get(`/admin/labs/${lab.id}/details`),
      trackCatalog.value.length ? Promise.resolve() :
        axios.get('/instructor/tracks-and-levels').then(r => { trackCatalog.value = r.data.tracks || [] })
    ])
    const niceResponse = await axios.get(`/nice/labs/${lab.id}`).catch(() => ({ data: {} }))
    editNice.value = {
      work_role: (niceResponse.data.work_role || []).map(item => item.code),
      task: (niceResponse.data.task || []).map(item => item.code),
      knowledge: (niceResponse.data.knowledge || []).map(item => item.code),
      skill: (niceResponse.data.skill || []).map(item => item.code),
    }
    editNiceLoaded.value = Boolean(niceResponse.data.version || niceResponse.data.work_role)
    editLab.value = { ...data }
    // Resolve current track from level_id
    const lvlId = data.level_id
    editTrackId.value = null
    if (lvlId) {
      const owner = trackCatalog.value.find(t => t.levels.some(l => l.id === lvlId))
      if (owner) editTrackId.value = owner.id
    }
    labEditTab.value = 'details'
    // Never carry a revealed flag from the previously opened exercise into this
    // one: the value would be wrong AND still on screen.
    revealedFlag.value = null
    flagRevealError.value = ''
    flagCopied.value = false
    showLabEditModal.value = true
  } catch (e) {
    showAlert('Failed to load exercise details', 'error')
  }
}

const revealedFlag = ref(null)
const flagRevealLoading = ref(false)
const flagRevealError = ref('')
const flagCopied = ref(false)

const revealFlag = async (labId) => {
  flagRevealLoading.value = true
  flagRevealError.value = ''
  try {
    const { data } = await axios.get(`/instructor/labs/${labId}/flag`)
    revealedFlag.value = data
  } catch (e) {
    flagRevealError.value = e.response?.data?.detail || 'Could not load the flag for this exercise.'
  } finally {
    flagRevealLoading.value = false
  }
}

const copyFlag = async () => {
  if (!revealedFlag.value?.flag) return
  try {
    await navigator.clipboard.writeText(revealedFlag.value.flag)
    flagCopied.value = true
    setTimeout(() => { flagCopied.value = false }, 1500)
  } catch (e) {
    flagRevealError.value = 'Clipboard unavailable. Select the flag and copy it manually.'
  }
}

const saveLabEdit = async () => {
  try {
    // Build payload explicitly so we can send level_id: null when uncategorizing
    const payload = {
      name: editLab.value.name,
      duration_minutes: editLab.value.duration_minutes,
      difficulty: editLab.value.difficulty,
      level_id: editLab.value.level_id ?? null,
    }
    if (editNiceLoaded.value) payload.nice = editNice.value
    await Promise.all([
      axios.put(`/admin/labs/${editLab.value.id}`, payload),
      axios.put(`/admin/labs/${editLab.value.id}/compose`, { compose_file: editLab.value.compose_file || '' })
    ])
    showAlert('Exercise updated successfully')
    showLabEditModal.value = false
    fetchAll()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to update exercise', 'error')
  }
}

const onEditTrackChange = () => {
  // When the user picks a different track, clear the level selection until they pick one
  if (editLab.value) editLab.value.level_id = null
}

// Computed list of instructors who have created labs (for filter dropdown)
const labCreators = computed(() => {
  const creators = new Map()
  labs.value.forEach(lab => {
    if (lab.created_by && lab.created_by_username) {
      creators.set(lab.created_by, lab.created_by_username)
    }
  })
  return [...creators.entries()].sort((a, b) => a[1].localeCompare(b[1]))
})

// Sidebar track summaries (derived from labs + curriculumTracks for colors)
const adminTrackSummaries = computed(() => {
  const trackMap = new Map()
  for (const lab of labs.value) {
    const slug = lab.track_slug || '__uncategorized__'
    const name = lab.track_name || 'Uncategorized'
    if (!trackMap.has(slug)) {
      const ctMatch = curriculumTracks.value.find(ct => ct.name === name)
      trackMap.set(slug, { slug, name, color: ctMatch?.color || '#3b82f6', lab_count: 0 })
    }
    trackMap.get(slug).lab_count++
  }
  return [...trackMap.values()].sort((a, b) => a.name.localeCompare(b.name))
})

const adminTrackColorMap = computed(() => {
  const m = {}
  for (const t of adminTrackSummaries.value) m[t.name] = t.color
  return m
})

// Flat filtered+sorted list for sidebar-based table view
const adminFilteredLabs = computed(() => {
  let result = labs.value
  if (activeLabStatus.value === 'enabled') result = result.filter(lab => lab.is_active)
  else if (activeLabStatus.value === 'disabled') result = result.filter(lab => !lab.is_active)
  if (selectedTrack.value) result = result.filter(lab => (lab.track_slug || '__uncategorized__') === selectedTrack.value)
  if (labSearch.value.trim()) {
    const q = labSearch.value.toLowerCase()
    result = result.filter(lab => lab.name.toLowerCase().includes(q) || (lab.description || '').toLowerCase().includes(q))
  }
  if (difficultyFilter.value) result = result.filter(lab => lab.difficulty === difficultyFilter.value)
  if (labInstructorFilter.value) result = result.filter(lab => lab.created_by === labInstructorFilter.value)
  if (labVisibilityFilter.value) result = result.filter(lab => (lab.visibility || 'public') === labVisibilityFilter.value)
  return [...result].sort((a, b) => {
    if (a.track_name !== b.track_name) return (a.track_name || '').localeCompare(b.track_name || '')
    const lvA = a.level_number ?? 999; const lvB = b.level_number ?? 999
    if (lvA !== lvB) return lvA - lvB
    return (a.sort_order ?? 0) - (b.sort_order ?? 0)
  })
})

// Computed properties for lab organization by Track â†’ Level
const labsByTrackLevel = computed(() => {
  const grouped = {}
  // Apply filters before grouping
  let filteredLabs = labs.value
  if (labInstructorFilter.value) {
    filteredLabs = filteredLabs.filter(lab => lab.created_by === labInstructorFilter.value)
  }
  if (labVisibilityFilter.value) {
    filteredLabs = filteredLabs.filter(lab => (lab.visibility || 'public') === labVisibilityFilter.value)
  }
  filteredLabs.forEach(lab => {
    const trackName = lab.track_name || 'Uncategorized'
    const levelName = lab.level_name || 'Uncategorized'
    const levelKey = `${trackName}::${levelName}`
    
    if (!grouped[levelKey]) {
      grouped[levelKey] = {
        track_name: trackName,
        level_name: levelName,
        level_number: lab.level_number || 999,
        enabled: [],
        disabled: []
      }
    }
    if (lab.is_active) {
      grouped[levelKey].enabled.push(lab)
    } else {
      grouped[levelKey].disabled.push(lab)
    }
  })
  
  // Sort labs within each level by sort_order or name
  Object.keys(grouped).forEach(key => {
    grouped[key].enabled.sort((a, b) => {
      if (a.sort_order !== undefined && b.sort_order !== undefined) {
        return a.sort_order - b.sort_order
      }
      return a.name.localeCompare(b.name)
    })
    grouped[key].disabled.sort((a, b) => {
      if (a.sort_order !== undefined && b.sort_order !== undefined) {
        return a.sort_order - b.sort_order
      }
      return a.name.localeCompare(b.name)
    })
  })
  
  return grouped
})

const enabledLevels = computed(() => {
  return Object.keys(labsByTrackLevel.value)
    .filter(key => labsByTrackLevel.value[key].enabled.length > 0)
    .sort((a, b) => {
      const levelA = labsByTrackLevel.value[a]
      const levelB = labsByTrackLevel.value[b]
      // Sort by track name, then level number
      if (levelA.track_name !== levelB.track_name) {
        return levelA.track_name.localeCompare(levelB.track_name)
      }
      return (levelA.level_number || 999) - (levelB.level_number || 999)
    })
})

const disabledLevels = computed(() => {
  return Object.keys(labsByTrackLevel.value)
    .filter(key => labsByTrackLevel.value[key].disabled.length > 0)
    .sort((a, b) => {
      const levelA = labsByTrackLevel.value[a]
      const levelB = labsByTrackLevel.value[b]
      // Sort by track name, then level number
      if (levelA.track_name !== levelB.track_name) {
        return levelA.track_name.localeCompare(levelB.track_name)
      }
      return (levelA.level_number || 999) - (levelB.level_number || 999)
    })
})

const enabledLabsCount = computed(() => {
  let filtered = labs.value
  if (labInstructorFilter.value) {
    filtered = filtered.filter(lab => lab.created_by === labInstructorFilter.value)
  }
  if (labVisibilityFilter.value) {
    filtered = filtered.filter(lab => (lab.visibility || 'public') === labVisibilityFilter.value)
  }
  return filtered.filter(lab => lab.is_active).length
})

const disabledLabsCount = computed(() => {
  let filtered = labs.value
  if (labInstructorFilter.value) {
    filtered = filtered.filter(lab => lab.created_by === labInstructorFilter.value)
  }
  if (labVisibilityFilter.value) {
    filtered = filtered.filter(lab => (lab.visibility || 'public') === labVisibilityFilter.value)
  }
  return filtered.filter(lab => !lab.is_active).length
})

const toggleCategory = (category) => {
  expandedCategories.value[category] = !expandedCategories.value[category]
}

const expandAllCategories = (tab) => {
  const levels = tab === 'enabled' ? enabledLevels.value : disabledLevels.value
  levels.forEach(key => { expandedCategories.value[key] = true })
}

const collapseAllCategories = (tab) => {
  const levels = tab === 'enabled' ? enabledLevels.value : disabledLevels.value
  levels.forEach(key => { expandedCategories.value[key] = false })
}

const bulkToggleCategory = async (levelKey, enable) => {
  const group = labsByTrackLevel.value[levelKey]
  if (!group) return
  const labs = enable ? group.disabled : group.enabled
  const labIds = labs.map(l => l.id)
  if (!labIds.length) return
  try {
    await axios.post('/admin/labs/bulk-toggle', { lab_ids: labIds, is_active: enable })
    fetchAll()
    showAlert(`${enable ? 'Enabled' : 'Disabled'} ${labIds.length} exercises in ${group.track_name} â†’ ${group.level_name}`, 'success')
  } catch (e) {
    showAlert('Failed to toggle exercises', 'error')
  }
}

const visibilityLabels = { public: 'Public', course: 'Course', pending_public: 'Pending Review', draft: 'Draft' }

const setLabVisibility = async (lab, newVisibility) => {
  try {
    await axios.put(`/admin/labs/${lab.id}`, { visibility: newVisibility })
    lab.visibility = newVisibility
    if (allLabsForAssign.value) {
      const match = allLabsForAssign.value.find(l => l.id === lab.id)
      if (match) match.visibility = newVisibility
    }
    showAlert(`"${lab.name}" visibility set to ${visibilityLabels[newVisibility] || newVisibility}`)
  } catch (e) {
    showAlert('Failed to update exercise visibility', 'error')
  }
}

// Auto-expand all levels on mount
watch(labs, () => {
  if (labs.value.length > 0) {
    const allLevels = [...enabledLevels.value, ...disabledLevels.value]
    allLevels.forEach(levelKey => {
      if (expandedCategories.value[levelKey] === undefined) {
        expandedCategories.value[levelKey] = true
      }
    })
  }
}, { immediate: true })

// Session actions
const terminateSession = async (id) => {
  try {
    await axios.post(`/admin/sessions/terminate/${id}`)
    showAlert('Session terminated')
    // Remove from local UI immediately so user doesn't double-click
    if (sessionsHealth.value.sessions) {
      sessionsHealth.value.sessions = sessionsHealth.value.sessions.filter(s => s.session_id !== id)
      sessionsHealth.value.total_sessions = sessionsHealth.value.sessions.length
    }
    fetchAll()
  } catch (e) {
    // If 400, session was already stopped — just remove it from UI
    if (e.response?.status === 400) {
      showAlert('Session already stopped')
      if (sessionsHealth.value.sessions) {
        sessionsHealth.value.sessions = sessionsHealth.value.sessions.filter(s => s.session_id !== id)
        sessionsHealth.value.total_sessions = sessionsHealth.value.sessions.length
      }
    } else {
      showAlert('Failed to terminate session', 'error')
    }
  }
}

const resetStaleSession = async (sessionId, username) => {
  if (!confirm(`Reset stale session for ${username}? This marks the session as stopped so they can start a new lab.`)) return
  try {
    const res = await axios.post(`/admin/sessions/${sessionId}/reset-stale`)
    showAlert(res.data.message)
    refreshSessionsHealth()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to reset stale session', 'error')
  }
}

const resyncSessionVpn = async (sessionId, username) => {
  if (!confirm(`Re-sync VPN for ${username}? This removes and re-adds their WireGuard peer and refreshes firewall rules.`)) return
  try {
    const res = await axios.post(`/admin/sessions/${sessionId}/resync-vpn`)
    showAlert(res.data.message)
    refreshSessionsHealth()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to re-sync VPN', 'error')
  }
}

const terminateAll = async () => {
  if (!confirm('Are you sure you want to terminate ALL active sessions?')) return
  try {
    const res = await axios.post('/admin/sessions/terminate-all')
    showAlert(res.data.message)
    fetchAll()
  } catch (e) {
    showAlert('Failed to terminate sessions', 'error')
  }
}


const fetchSessionHistory = async (page = 1) => {
  sessionHistoryLoading.value = true
  try {
    const params = { page, per_page: 50 }
    const { start, end } = getTimeRangeDates(sessionsTimeRange.value, sessionsCustomStart.value, sessionsCustomEnd.value)
    if (start) params.start_date = start
    if (end) params.end_date = end
    const { data } = await axios.get('/admin/sessions/history', { params })
    sessionHistory.value = data.sessions
    sessionHistoryTotal.value = data.total
    sessionHistoryPages.value = data.pages
    sessionHistoryPage.value = data.page
  } catch (e) {
    showAlert('Failed to load session history', 'error')
  } finally {
    sessionHistoryLoading.value = false
  }
}

const clearSessionHistory = async () => {
  if (!confirm('Are you sure you want to clear all session history? This cannot be undone.')) return
  try {
    const res = await axios.delete('/admin/sessions/history')
    showAlert(res.data.message)
    sessionHistory.value = []
    sessionHistoryTotal.value = 0
    sessionHistoryPages.value = 0
    sessionHistoryPage.value = 1
  } catch (e) {
    showAlert('Failed to clear history', 'error')
  }
}

// VPN actions
const syncVpnPeers = async () => {
  syncing.value = true
  try {
    const res = await axios.post('/admin/vpn/sync')
    showAlert(res.data.message)
    fetchAll()
  } catch (e) {
    showAlert('Failed to sync peers', 'error')
  } finally {
    syncing.value = false
  }
}

const registerPeer = async (userId) => {
  try {
    await axios.post(`/admin/vpn/register/${userId}`)
    showAlert('Peer registered successfully')
    fetchAll()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to register peer', 'error')
  }
}

const removePeer = async (userId) => {
  if (!confirm('Are you sure you want to remove this VPN peer?')) return
  try {
    await axios.delete(`/admin/vpn/peer/${userId}`)
    showAlert('Peer removed')
    fetchAll()
  } catch (e) {
    showAlert('Failed to remove peer', 'error')
  }
}

const removePeerByKey = async (publicKey) => {
  if (!confirm('Are you sure you want to remove this unknown VPN peer?')) return
  try {
    // URL encode the public key for the path
    const encodedKey = encodeURIComponent(publicKey)
    await axios.delete(`/admin/vpn/peer-by-key/${encodedKey}`)
    showAlert('Peer removed')
    fetchAll()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to remove peer', 'error')
  }
}

const repairPeer = async (userId) => {
  if (!confirm('Repair this peer? Any conflicting peer registrations will be removed and the DB peer will be re-added.')) return
  try {
    const res = await axios.post(`/admin/vpn/peers/${userId}/repair`)
    const removedCount = (res.data?.removed_peers || []).length
    showAlert(`${res.data?.message || 'Peer repaired'} (cleared ${removedCount} stale peer${removedCount === 1 ? '' : 's'})`)
    fetchAll()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to repair peer', 'error')
  }
}

// ==================== Course Management ====================
const adminCourses = ref([])
const managingCourse = ref(null)
const courseManageTab = ref('students')
const courseStudents = ref([])
const courseLabs = ref([])
const allLabsForAssign = ref([])
const selectedLabIds = ref([])
const showAdminCreateCourse = ref(false)
const creatingAdminCourse = ref(false)
const newCourseForm = ref({ name: '', code: '', semester: '', description: '', start_date: '', end_date: '', instructor_id: '' })
const downloadingAdminReport = ref(false)
const expandedAssignCategories = ref({})
const courseFilter = ref('all')
const courseSortKey = ref('created_at')
const courseSortDir = ref('desc')
const studentLabDetails = ref({})  // { userId: [...labs] | 'loading' }
const resettingCourseLab = ref(null)  // "userId-labId" while resetting
const retentionForm = ref({ retention_until: '', note: '' })
const retentionPreview = ref(null)
const retentionRuns = ref([])
const retentionBusy = ref(false)
const retentionMessage = ref('')
const courseStaff = ref([])
const staffCandidates = ref([])
const staffForm = ref({ user_id: '', staff_role: 'mentor' })
const staffBusy = ref(false)
const staffError = ref('')
const niceCoverage = ref(null)
const niceCoverageBusy = ref(false)
const niceReviewBusy = ref(null)
const niceCoverageError = ref('')

const instructorUsers = computed(() => {
  return users.value.filter(u => u.role === 'instructor' || u.role === 'admin')
})

const staffCandidateOptions = computed(() => {
  const assigned = new Set(courseStaff.value.map((member) => member.user_id))
  return staffCandidates.value.filter((candidate) => !assigned.has(candidate.id))
})

const enrollableUsers = computed(() => {
  const enrolledIds = new Set(courseStudents.value.map(s => s.id))
  return users.value.filter(u => u.role !== 'admin' && !enrolledIds.has(u.id))
})

const REVIEW_STATUS_META = {
  reviewed: { label: 'Reviewed', class: 'reviewed' },
  pathway_implementation: { label: 'Pathway', class: 'provisional' },
  baseline_derived: { label: 'Baseline', class: 'provisional' },
  pending: { label: 'Pending', class: 'pending' },
  unmapped: { label: 'Unmapped', class: 'missing' },
}

function reviewStatusMeta(status) {
  return REVIEW_STATUS_META[status] || { label: 'Unreviewed', class: 'missing' }
}

function reviewStatusTitle(lab) {
  const parts = [reviewStatusMeta(lab.review_status).label]
  if (lab.content_version) parts.push(`content v${lab.content_version}`)
  if (lab.reviewed_at) parts.push(`reviewed ${lab.reviewed_at}`)
  if (!lab.has_flag) parts.push('no flag hash')
  return parts.join(' · ')
}

// Group labs for assignment by Track > Level, excluding already-assigned labs
const assignLabsByTrackLevel = computed(() => {
  const assignedIds = new Set(courseLabs.value.map(l => l.id))
  const grouped = {}
  allLabsForAssign.value.forEach(lab => {
    if (assignedIds.has(lab.id)) return          // skip already-assigned
    const trackName = lab.track_name || 'Uncategorized'
    const levelName = lab.level_name || 'Uncategorized'
    const levelKey = `${trackName}::${levelName}`
    if (!grouped[levelKey]) {
      grouped[levelKey] = {
        track_name: trackName,
        level_name: levelName,
        level_number: lab.level_number || 999,
        labs: []
      }
    }
    grouped[levelKey].labs.push(lab)
  })
  Object.keys(grouped).forEach(key => {
    grouped[key].labs.sort((a, b) => (a.sort_order || 0) - (b.sort_order || 0) || a.name.localeCompare(b.name))
  })
  return grouped
})

const assignLevelKeys = computed(() => {
  return Object.keys(assignLabsByTrackLevel.value).sort((a, b) => {
    const la = assignLabsByTrackLevel.value[a]
    const lb = assignLabsByTrackLevel.value[b]
    if (la.track_name !== lb.track_name) return la.track_name.localeCompare(lb.track_name)
    return (la.level_number || 999) - (lb.level_number || 999)
  })
})

const toggleAssignCategory = (key) => {
  expandedAssignCategories.value[key] = !expandedAssignCategories.value[key]
}

const allAssignExpanded = computed(() => {
  const keys = assignLevelKeys.value
  if (keys.length === 0) return false
  return keys.every(k => expandedAssignCategories.value[k])
})

const toggleAllAssignCategories = () => {
  const expand = !allAssignExpanded.value
  const updated = {}
  assignLevelKeys.value.forEach(k => { updated[k] = expand })
  expandedAssignCategories.value = updated
}

const selectAllInGroup = (levelKey) => {
  const group = assignLabsByTrackLevel.value[levelKey]
  if (!group) return
  const ids = group.labs.map(l => l.id)
  const current = new Set(selectedLabIds.value)
  ids.forEach(id => current.add(id))
  selectedLabIds.value = [...current]
}

// Sort and filter courses
const sortedFilteredCourses = computed(() => {
  let list = [...adminCourses.value]
  // Filter
  if (courseFilter.value === 'active') {
    list = list.filter(c => c.is_active && !c.is_archived)
  } else if (courseFilter.value === 'pending') {
    list = list.filter(c => !c.is_active && !c.is_archived)
  } else if (courseFilter.value === 'archived') {
    list = list.filter(c => c.is_archived)
  }
  // Sort
  const key = courseSortKey.value
  const dir = courseSortDir.value === 'asc' ? 1 : -1
  list.sort((a, b) => {
    let va = a[key], vb = b[key]
    if (key === 'status') {
      va = adminCourseStatus(a).text
      vb = adminCourseStatus(b).text
    }
    if (va == null) va = ''
    if (vb == null) vb = ''
    if (typeof va === 'string') return dir * va.localeCompare(vb)
    return dir * ((va > vb ? 1 : va < vb ? -1 : 0))
  })
  return list
})

const fetchAdminCourses = async () => {
  try {
    const res = await axios.get('/courses/')
    adminCourses.value = res.data.courses
  } catch (e) {
    console.error('Failed to fetch courses', e)
  }
}

const adminCourseStatus = (course) => {
  if (course.is_archived) return { text: 'Archived', class: 'status-badge--muted' }
  const now = new Date()
  const end = new Date(course.end_date)
  const start = new Date(course.start_date)
  if (!course.is_active) return { text: 'Pending Review', class: 'status-badge--warning' }
  if (now > end) return { text: 'Ended', class: 'status-badge--muted' }
  if (now < start) return { text: 'Upcoming', class: 'status-badge--warning' }
  return { text: 'Active', class: 'status-badge--success' }
}

const createAdminCourse = async () => {
  if (!newCourseForm.value.name || !newCourseForm.value.code || !newCourseForm.value.start_date || !newCourseForm.value.end_date) {
    showAlert('Please fill in name, code, start date, and end date', 'error')
    return
  }
  creatingAdminCourse.value = true
  try {
    const payload = {
      name: newCourseForm.value.name,
      code: newCourseForm.value.code,
      semester: newCourseForm.value.semester || '',
      description: newCourseForm.value.description || null,
      start_date: new Date(newCourseForm.value.start_date).toISOString(),
      end_date: new Date(newCourseForm.value.end_date).toISOString(),
    }
    if (newCourseForm.value.instructor_id) {
      payload.instructor_id = Number(newCourseForm.value.instructor_id)
    }
    await axios.post('/courses/', payload)
    showAlert('Course created successfully')
    newCourseForm.value = { name: '', code: '', semester: '', description: '', start_date: '', end_date: '', instructor_id: '' }
    showAdminCreateCourse.value = false
    fetchAdminCourses()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to create course', 'error')
  } finally {
    creatingAdminCourse.value = false
  }
}

const updateCourseInstructor = async (newId) => {
  if (!managingCourse.value) return
  try {
    await axios.put(`/courses/${managingCourse.value.id}`, { instructor_id: Number(newId) })
    managingCourse.value.instructor_id = Number(newId)
    showAlert('Instructor updated')
    fetchAdminCourses()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to update instructor', 'error')
  }
}

const loadCourseStaff = async (courseId) => {
  staffError.value = ''
  try {
    const [staff, candidates] = await Promise.all([
      axios.get(`/courses/${courseId}/staff`),
      axios.get(`/courses/${courseId}/staff/candidates`),
    ])
    courseStaff.value = staff.data.staff || []
    staffCandidates.value = candidates.data.candidates || []
  } catch (e) {
    staffError.value = e.response?.data?.detail || 'Could not load course staff.'
  }
}

const assignCourseStaff = async () => {
  if (!managingCourse.value || !staffForm.value.user_id) return
  staffBusy.value = true
  staffError.value = ''
  try {
    await axios.post(`/courses/${managingCourse.value.id}/staff`, {
      user_id: Number(staffForm.value.user_id),
      staff_role: staffForm.value.staff_role,
    })
    staffForm.value.user_id = ''
    await loadCourseStaff(managingCourse.value.id)
  } catch (e) {
    staffError.value = e.response?.data?.detail || 'Could not assign course staff.'
  } finally {
    staffBusy.value = false
  }
}

const removeCourseStaff = async (staffId) => {
  if (!managingCourse.value) return
  staffBusy.value = true
  staffError.value = ''
  try {
    await axios.delete(`/courses/${managingCourse.value.id}/staff/${staffId}`)
    await loadCourseStaff(managingCourse.value.id)
  } catch (e) {
    staffError.value = e.response?.data?.detail || 'Could not remove course staff.'
  } finally {
    staffBusy.value = false
  }
}

const loadNiceCoverage = async () => {
  try {
    const { data } = await axios.get('/nice/coverage')
    niceCoverage.value = data
    niceCoverageError.value = ''
  } catch (e) {
    niceCoverageError.value = e.response?.data?.detail || 'Could not load NICE coverage.'
  }
}

const seedNiceMappings = async () => {
  niceCoverageBusy.value = true
  niceCoverageError.value = ''
  try {
    await axios.post('/nice/labs/seed')
    await loadNiceCoverage()
  } catch (e) {
    niceCoverageError.value = e.response?.data?.detail || 'Could not seed NICE mappings.'
  } finally {
    niceCoverageBusy.value = false
  }
}

const markNiceReviewed = async (item) => {
  if (!item?.lab_id) return
  niceReviewBusy.value = item.lab_id
  niceCoverageError.value = ''
  try {
    await axios.post(`/nice/labs/${item.lab_id}/review`)
    await loadNiceCoverage()
  } catch (e) {
    niceCoverageError.value = e.response?.data?.detail || 'Could not mark the lab reviewed.'
  } finally {
    niceReviewBusy.value = null
  }
}

const reviewNiceLab = (item) => {
  const lab = labs.value.find((entry) => entry.id === item?.lab_id)
  if (lab) openLabEditModal(lab)
}

const loadRetention = async (courseId) => {
  retentionPreview.value = null
  retentionMessage.value = ''
  try {
    const [policy, runs] = await Promise.all([
      axios.get(`/admin/courses/${courseId}/retention`),
      axios.get(`/admin/courses/${courseId}/retention/runs`),
    ])
    retentionForm.value = {
      retention_until: policy.data.retention_until
        ? String(policy.data.retention_until).slice(0, 16)
        : '',
      note: policy.data.retention_note || '',
    }
    retentionRuns.value = runs.data.runs || []
  } catch (e) {
    retentionMessage.value = e.response?.data?.detail || 'Could not load the retention policy.'
  }
}

const saveRetention = async () => {
  if (!managingCourse.value) return
  retentionBusy.value = true
  retentionMessage.value = ''
  try {
    const until = retentionForm.value.retention_until
    await axios.put(`/admin/courses/${managingCourse.value.id}/retention`, {
      retention_until: until ? until : null,
      note: retentionForm.value.note,
    })
    await loadRetention(managingCourse.value.id)
    retentionMessage.value = 'Retention policy saved.'
  } catch (e) {
    retentionMessage.value = e.response?.data?.detail || 'Could not save the retention policy.'
  } finally {
    retentionBusy.value = false
  }
}

const previewRetention = async () => {
  if (!managingCourse.value) return
  retentionBusy.value = true
  retentionMessage.value = ''
  try {
    const { data } = await axios.post(`/admin/courses/${managingCourse.value.id}/retention/preview`)
    retentionPreview.value = data
    retentionMessage.value = `Preview run #${data.run_id} recorded.`
    const runs = await axios.get(`/admin/courses/${managingCourse.value.id}/retention/runs`)
    retentionRuns.value = runs.data.runs || []
  } catch (e) {
    retentionMessage.value = e.response?.data?.detail || 'Could not run the retention preview.'
  } finally {
    retentionBusy.value = false
  }
}

const completeRetention = async () => {
  if (!managingCourse.value) return
  const reference = window.prompt('Reference for the completed purge (ticket, runbook id):')
  if (!reference || reference.trim().length < 2) return
  retentionBusy.value = true
  retentionMessage.value = ''
  try {
    const { data } = await axios.post(
      `/admin/courses/${managingCourse.value.id}/retention/complete`,
      { note: retentionForm.value.note, reference: reference.trim() }
    )
    retentionMessage.value = `Completion recorded as run #${data.run_id}.`
    const runs = await axios.get(`/admin/courses/${managingCourse.value.id}/retention/runs`)
    retentionRuns.value = runs.data.runs || []
  } catch (e) {
    retentionMessage.value = e.response?.data?.detail || 'Could not record the completion.'
  } finally {
    retentionBusy.value = false
  }
}

const openCourseManager = (course) => {
  // Toggle: clicking same course closes panel
  if (managingCourse.value && managingCourse.value.id === course.id) {
    managingCourse.value = null
  } else {
    managingCourse.value = course
    loadRetention(course.id)
    loadCourseStaff(course.id)
  }
}

const openCourseManagement = () => {
  if (!managingCourse.value) return
  // Enrollment and exercise management live in the Instructor Panel course
  // workspace. The learner-facing course page does not expose admin controls.
  router.push({
    path: '/instructor',
    query: { tab: 'courses', course: String(managingCourse.value.id) },
  })
}

const fetchCourseStudents = async () => {
  try {
    const res = await axios.get(`/courses/${managingCourse.value.id}/students`)
    courseStudents.value = res.data.students
  } catch (e) {
    showAlert('Failed to load students: ' + (e.response?.data?.detail || e.message), 'error')
  }
}

const fetchCourseLabs = async () => {
  try {
    const res = await axios.get(`/courses/${managingCourse.value.id}`)
    courseLabs.value = res.data.labs
  } catch (e) {
    showAlert('Failed to load course exercises: ' + (e.response?.data?.detail || e.message), 'error')
  }
}

const fetchAllLabsForAssign = async () => {
  try {
    const res = await axios.get('/admin/labs')
    allLabsForAssign.value = res.data
  } catch (e) {
    showAlert('Failed to load exercises for assignment: ' + (e.response?.data?.detail || e.message), 'error')
  }
}

const removeStudent = async (student) => {
  if (!confirm(`Remove ${student.username} from this course?`)) return
  try {
    await axios.delete(`/courses/${managingCourse.value.id}/enroll/${student.id}`)
    showAlert('Student removed')
    fetchCourseStudents()
    fetchAdminCourses()
  } catch (e) {
    showAlert('Failed to remove student', 'error')
  }
}

const toggleStudentLabs = async (student) => {
  // Toggle: if already showing, hide
  if (studentLabDetails.value[student.id]) {
    delete studentLabDetails.value[student.id]
    studentLabDetails.value = { ...studentLabDetails.value }
    return
  }
  // Show loading
  studentLabDetails.value = { ...studentLabDetails.value, [student.id]: 'loading' }
  try {
    const res = await axios.get(`/courses/${managingCourse.value.id}/scoreboard`)
    const entry = res.data.scoreboard.find(e => e.user_id === student.id)
    const labs = res.data.labs.map(lab => {
      const scores = entry?.lab_scores?.[String(lab.id)] || {}
      return {
        lab_id: lab.id,
        lab_name: lab.name,
        completed: scores.completed || false,
        score: scores.score || 0,
        attempts: scores.attempts || 0,
        hints_used: scores.hints_used || 0,
      }
    })
    studentLabDetails.value = { ...studentLabDetails.value, [student.id]: labs }
  } catch (e) {
    showAlert('Failed to load exercise details', 'error')
    delete studentLabDetails.value[student.id]
    studentLabDetails.value = { ...studentLabDetails.value }
  }
}

const resetStudentLab = async (student, lab) => {
  if (!confirm(`Reset "${lab.lab_name}" for ${student.username}? They will need to resubmit.`)) return
  resettingCourseLab.value = `${student.id}-${lab.lab_id}`
  try {
    await axios.post(`/courses/${managingCourse.value.id}/labs/${lab.lab_id}/reset/${student.id}`)
    showAlert(`Reset ${lab.lab_name} for ${student.username}`)
    // Refresh the expanded lab details
    delete studentLabDetails.value[student.id]
    studentLabDetails.value = { ...studentLabDetails.value }
    await toggleStudentLabs(student)
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to reset exercise', 'error')
  } finally {
    resettingCourseLab.value = null
  }
}

const assignSelectedLabs = async () => {
  if (selectedLabIds.value.length === 0) return
  try {
    await axios.post(`/courses/${managingCourse.value.id}/labs`, { lab_ids: selectedLabIds.value })
    showAlert('Exercises assigned')
    selectedLabIds.value = []
    fetchCourseLabs()
    fetchAdminCourses()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to assign exercises', 'error')
  }
}

const unassignLab = async (lab) => {
  if (!confirm(`Remove "${lab.name}" from this course?`)) return
  try {
    await axios.delete(`/courses/${managingCourse.value.id}/labs/${lab.id}`)
    showAlert('Exercise removed from course')
    fetchCourseLabs()
    fetchAdminCourses()
  } catch (e) {
    showAlert('Failed to remove exercise', 'error')
  }
}


const toggleCourseActive = async (course) => {
  try {
    const res = await axios.post(`/courses/${course.id}/toggle-active`)
    showAlert(res.data.is_active ? 'Course activated' : 'Course deactivated')
    fetchAdminCourses()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to toggle active', 'error')
  }
}

const archiveCourse = async (course) => {
  if (!confirm(`Archive "${course.name}"? It will be deactivated and hidden from students.`)) return
  try {
    await axios.post(`/courses/${course.id}/archive`)
    showAlert('Course archived')
    fetchAdminCourses()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to archive', 'error')
  }
}

const unarchiveCourse = async (course) => {
  try {
    await axios.post(`/courses/${course.id}/unarchive`)
    showAlert('Course unarchived (still inactive — activate manually)')
    fetchAdminCourses()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to unarchive', 'error')
  }
}

const deleteCourse = async (course) => {
  if (!confirm(`Delete course "${course.name}"? This cannot be undone.`)) return
  try {
    await axios.delete(`/courses/${course.id}`)
    showAlert('Course deleted')
    if (managingCourse.value && managingCourse.value.id === course.id) {
      managingCourse.value = null
    }
    fetchAdminCourses()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Failed to delete course', 'error')
  }
}

const downloadStudentReport = async (student) => {
  const reason = requireExportReason('Why are you exporting this student report?')
  if (!reason) return
  try {
    const res = await axios.get(`/courses/${managingCourse.value.id}/report/${student.id}`, {
      params: { reason },
      responseType: 'blob'
    })
    downloadBlob(
      new Blob([res.data], { type: 'application/pdf' }),
      `report_${managingCourse.value.code}_${student.username}.pdf`
    )
  } catch (e) {
    showAlert('Failed to download report', 'error')
  }
}

const downloadClassReportAdmin = async () => {
  const reason = requireExportReason('Why are you exporting the class report?')
  if (!reason) return
  downloadingAdminReport.value = true
  try {
    const res = await axios.get(`/courses/${managingCourse.value.id}/report`, {
      params: { reason },
      responseType: 'blob'
    })
    downloadBlob(
      new Blob([res.data], { type: 'application/pdf' }),
      `report_${managingCourse.value.code}_class.pdf`
    )
  } catch (e) {
    showAlert('Failed to download report', 'error')
  } finally {
    downloadingAdminReport.value = false
  }
}

const formatDateShort = (dt) => {
  if (!dt) return ''
  const d = new Date(dt.endsWith('Z') || dt.includes('+') ? dt : dt + 'Z')
  return d.toLocaleDateString('en-US', { timeZone: getUserTimeZone(), month: 'short', day: 'numeric', year: 'numeric' })
}

// Fetch tab-specific data when switching tabs (immediate: true ensures it
// also fires on mount, so direct navigation like /admin?tab=courses works)
watch(activeTab, (tab) => {
  if (tab === 'courses' && adminCourses.value.length === 0) {
    fetchAdminCourses()
  }
  if (tab === 'settings' && Object.keys(allSettings.value).length === 0) {
    fetchSettings()
  }
  if (tab === 'monitoring') {
    if (activityEvents.value.length === 0) fetchActivity()
  }
  if (tab === 'exercises') {
    if (curriculumTracks.value.length === 0) fetchCurriculum()
    if (!niceCoverage.value) loadNiceCoverage()
    if (!testerRunning.value) checkActiveTestRun()
    if (Object.keys(testerResults.value).length === 0) fetchTesterResults()
  }
  if (tab === 'system') {
    fetchSystemStatus()
    fetchInstanceIdentity()
    fetchHaStatus()
    fetchBackups()
    fetchActivityCalendar()
    if (systemSubTab.value === 'tester') {
      if (testerLabList.value.length === 0) fetchTesterLabs()
      if (Object.keys(testerResults.value).length === 0) fetchTesterResults()
      if (!testerRunning.value) checkActiveTestRun()
    }
  }
}, { immediate: true })

// Lazy-load tester data when switching to the Tester sub-tab within System
</script>

<style scoped>
.admin-page {
  min-height: 100vh;
  background: var(--bg-primary);
  padding: 1rem 1.25rem;
}

.admin-container {
  max-width: 1400px;
  margin: 0 auto;
}

/* Header */
.admin-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 1rem;
  margin-bottom: 2rem;
  padding: 1.25rem 1.4rem;
  border: 1px solid var(--border-color);
  border-left: 4px solid var(--accent);
  border-radius: 14px;
  background:
    linear-gradient(135deg, var(--accent-bg), transparent 62%),
    var(--bg-secondary);
}

.admin-header__links {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.page-title {
  font-size: 2rem;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 0.5rem 0;
}

.page-subtitle {
  font-size: 1rem;
  color: var(--text-secondary);
  margin: 0;
}

/* Persistent section navigation: the sidebar is global; this keeps the
   current admin job visible when the sidebar is collapsed or mobile. */
.admin-section-nav {
  display: flex;
  align-items: flex-start;
  gap: 1.25rem;
  overflow-x: auto;
  margin: 0 0 1.5rem;
  padding-bottom: 0.25rem;
  border-bottom: 1px solid var(--border-color);
  position: sticky;
  top: 0;
  z-index: 5;
  background: var(--bg-primary);
}

.admin-section-nav__group {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
  flex-shrink: 0;
}

.admin-section-nav__group-label {
  padding-left: 0.8rem;
  color: var(--text-muted);
  font-size: 0.62rem;
  font-weight: 600;
  letter-spacing: 0.09em;
  text-transform: uppercase;
}

.admin-section-nav__items {
  display: flex;
  gap: 0.25rem;
}

.admin-section-nav__item {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  flex-shrink: 0;
  padding: 0.6rem 0.8rem;
  border: 0;
  border-bottom: 2px solid transparent;
  background: transparent;
  color: var(--text-secondary);
  font: inherit;
  font-size: 0.8rem;
  font-weight: 600;
  white-space: nowrap;
  cursor: pointer;
}

.admin-section-nav__item:hover {
  color: var(--text-primary);
  background: var(--bg-tertiary);
}

.admin-section-nav__item--active {
  color: var(--accent-text);
  border-bottom-color: var(--accent);
}

.admin-section-nav__item:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.admin-section-nav__count {
  min-width: 1.25rem;
  padding: 0.05rem 0.35rem;
  border-radius: 999px;
  background: var(--bg-tertiary);
  color: var(--text-secondary);
  font-size: 0.68rem;
  text-align: center;
}

.admin-attention {
  display: flex;
  align-items: flex-start;
  gap: 0.85rem;
  margin: 0 0 1.5rem;
  padding: 1rem 1.1rem;
  border: 1px solid color-mix(in srgb, var(--warning) 35%, var(--border-color));
  border-left: 3px solid var(--warning);
  border-radius: 10px;
  background: var(--warning-bg);
}

.admin-attention--clear {
  border-color: color-mix(in srgb, var(--success) 35%, var(--border-color));
  border-left-color: var(--success);
  background: var(--success-bg);
}

.admin-attention__icon svg {
  width: 20px;
  height: 20px;
  color: var(--warning);
}

.admin-attention--clear .admin-attention__icon svg {
  color: var(--success);
}

.admin-attention__body {
  min-width: 0;
  flex: 1;
}

.admin-attention__body strong {
  display: block;
  color: var(--text-primary);
  font-size: 0.9rem;
}

.admin-attention__body p {
  margin: 0.2rem 0 0;
  color: var(--text-secondary);
  font-size: 0.8rem;
  line-height: 1.5;
}

.admin-attention__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
  margin-left: auto;
}

.release-banner {
  display: flex;
  align-items: flex-start;
  gap: 0.85rem;
  margin: 0 0 1.5rem;
  padding: 0.9rem 1.1rem;
  border: 1px solid color-mix(in srgb, var(--warning) 35%, var(--border-color));
  border-left: 4px solid var(--warning);
  border-radius: 12px;
  background: color-mix(in srgb, var(--warning) 9%, var(--bg-secondary));
}

.release-banner__icon svg {
  width: 20px;
  height: 20px;
  color: var(--warning);
}

.release-banner__body {
  flex: 1;
  min-width: 0;
}

.release-banner__body strong {
  display: block;
  color: var(--text-primary);
  font-size: 0.9rem;
}

.release-banner__body p {
  margin: 0.2rem 0 0;
  color: var(--text-secondary);
  font-size: 0.8rem;
  line-height: 1.5;
}

.release-banner__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
  margin-left: auto;
}

.release-panel {
  display: grid;
  gap: 0.65rem;
  margin-bottom: 1rem;
  padding: 1rem;
  border: 1px solid var(--border-color);
  border-radius: 12px;
  background: var(--bg-secondary);
}

.release-panel--behind {
  border-left: 4px solid var(--warning);
}

.release-panel--current {
  border-left: 4px solid var(--success);
}

.release-panel--ahead,
.release-panel--unknown {
  border-left: 4px solid var(--text-muted);
}

.release-panel__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.release-panel__message {
  margin: 0.2rem 0 0;
  color: var(--text-secondary);
  font-size: 0.82rem;
  line-height: 1.5;
}

.release-panel__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
}

.release-panel__meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.4rem;
}

.release-panel__pill {
  display: inline-flex;
  align-items: center;
  padding: 0.18rem 0.55rem;
  border-radius: 999px;
  font-size: 0.72rem;
  font-weight: 700;
}

.release-panel__pill--behind {
  color: var(--warning);
  background: color-mix(in srgb, var(--warning) 14%, transparent);
}

.release-panel__pill--current {
  color: var(--success);
  background: var(--success-bg);
}

.release-panel__pill--ahead,
.release-panel__pill--unknown {
  color: var(--text-muted);
  background: var(--bg-primary);
}

.release-panel__stale,
.release-panel__note {
  color: var(--text-muted);
  font-size: 0.78rem;
}

.release-panel__upgrade {
  display: grid;
  gap: 0.5rem;
}

.release-panel__path {
  display: grid;
  gap: 0.55rem;
}

.release-panel__path ol {
  display: grid;
  gap: 0.35rem;
  margin: 0;
  padding-left: 1.2rem;
}

.release-panel__path code {
  display: block;
  padding: 0.4rem 0.5rem;
  overflow-wrap: anywhere;
  white-space: pre-wrap;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  background: var(--bg-primary);
  font-size: 0.75rem;
}

.release-panel__links {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  font-size: 0.8rem;
}

.release-panel__error {
  margin: 0;
  color: var(--danger);
  font-size: 0.8rem;
}

@media (max-width: 760px) {
  .release-banner {
    flex-direction: column;
  }

  .release-banner__actions {
    margin-left: 0;
  }
}

/* Scan Warnings */
.scan-warnings {
  background: rgba(234, 179, 8, 0.1);
  border: 1px solid rgba(234, 179, 8, 0.3);
  border-radius: 8px;
  margin-bottom: 1rem;
  overflow: hidden;
}
.scan-warnings__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.6rem 1rem;
  color: var(--warning);
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
}
.scan-warnings__dismiss {
  font-size: 1.2rem;
  opacity: 0.7;
  background: none;
  border: 0;
  padding: 0 0.25rem;
  color: inherit;
  font-family: inherit;
  line-height: 1;
  cursor: pointer;
}
.scan-warnings__dismiss:hover { opacity: 1; }
.scan-warnings__dismiss:focus-visible {
  outline: 2px solid var(--warning);
  outline-offset: 2px;
  border-radius: 4px;
}
.scan-warnings__list {
  list-style: none;
  padding: 0 1rem 0.6rem;
  margin: 0;
}
.scan-warnings__list li {
  font-size: 0.8rem;
  color: rgba(234, 179, 8, 0.85);
  padding: 0.2rem 0;
  border-top: 1px solid rgba(234, 179, 8, 0.1);
}

/* Registration notification banner */
.registration-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  margin: 0 0 1rem 0;
  padding: 0.85rem 1rem;
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-left: 4px solid var(--accent, #3b82f6);
  border-radius: 10px;
}

.registration-banner__body {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  min-width: 0;
}

.registration-banner__dot {
  width: 10px;
  height: 10px;
  margin-top: 0.35rem;
  border-radius: 50%;
  background: var(--accent, #3b82f6);
  flex: 0 0 auto;
}

.registration-banner strong {
  color: var(--text-primary);
}

.registration-banner p {
  margin: 0.15rem 0 0;
  color: var(--text-muted);
  font-size: 0.875rem;
}

.registration-banner__actions {
  display: flex;
  gap: 0.5rem;
  flex-shrink: 0;
}

@media (max-width: 640px) {
  .registration-banner {
    flex-direction: column;
    align-items: flex-start;
  }
}

/* Stats Grid */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 1rem;
  margin-bottom: 2rem;
}

.stat-card {
  background: var(--bg-secondary);
  border-radius: 12px;
  padding: 1.25rem;
  display: flex;
  align-items: center;
  gap: 1rem;
  border: 1px solid var(--border-color);
  position: relative;
  transition: border-color 0.2s, box-shadow 0.2s;
}

.stat-card[role="button"] {
  cursor: pointer;
  text-align: left;
  font: inherit;
  color: inherit;
}

.stat-card[role="button"]:hover {
  border-color: var(--accent);
}

.stat-card[role="button"]:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.stat-card--alert {
  border-color: var(--warning);
  box-shadow: 0 0 0 1px rgba(245, 158, 11, 0.3);
  animation: pending-pulse 2s ease-in-out infinite;
}

.health-card-status {
  margin-left: 0.25rem;
  font-weight: 700;
}

.health-card-status.healthy { color: var(--success); }
.health-card-status.warning { color: var(--warning); }
.health-card-status.error { color: var(--danger); }

.stat-card--alert:hover {
  box-shadow: 0 0 0 2px rgba(245, 158, 11, 0.5);
}

@keyframes pending-pulse {
  0%, 100% { box-shadow: 0 0 0 1px rgba(245, 158, 11, 0.3); }
  50% { box-shadow: 0 0 8px 2px rgba(245, 158, 11, 0.25); }
}

.stat-card__badge {
  position: absolute;
  top: -6px;
  right: -6px;
  background: var(--danger);
  color: white;
  font-size: 0.7rem;
  font-weight: 700;
  min-width: 20px;
  height: 20px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 5px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
}

.stat-card__icon {
  width: 48px;
  height: 48px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-card__icon svg {
  width: 24px;
  height: 24px;
  color: white;
}

.stat-card__icon--users { background: linear-gradient(135deg, #3b82f6, #1d4ed8); }
.stat-card__icon--pending { background: linear-gradient(135deg, #f59e0b, #d97706); }
.stat-card__icon--locked { background: linear-gradient(135deg, #ef4444, #dc2626); }
.stat-card__icon--active { background: linear-gradient(135deg, #22c55e, #16a34a); }
.stat-card__icon--vpn { background: linear-gradient(135deg, #8b5cf6, #7c3aed); }

.stat-card__content {
  display: flex;
  flex-direction: column;
}

.stat-card__value {
  font-size: 1.75rem;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1;
}

.stat-card__label {
  font-size: 0.75rem;
  color: var(--text-muted);
  margin-top: 0.25rem;
}

/* Panel */
.panel {
  background: var(--bg-secondary);
  border-radius: 12px;
  padding: 1rem;
  border: 1px solid var(--border-color);
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.panel-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.panel-section {
  margin-bottom: 1.5rem;
}

.section-title {
  font-size: 1rem;
  font-weight: 600;
  color: var(--text-secondary);
  margin: 0 0 1rem 0;
}

.section-title--warning {
  color: var(--warning);
}

/* Buttons */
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

.btn--primary {
  background: var(--accent);
  color: white;
}

.btn--primary:hover {
  background: var(--accent);
}

.btn--secondary {
  background: var(--bg-tertiary);
  color: var(--text-primary);
}

.btn--secondary:hover {
  background: var(--nav-label);
}

.btn--success {
  background: var(--success);
  color: white;
}

.btn--success:hover {
  background: var(--success);
}

.btn--danger {
  background: var(--danger);
  color: white;
}

.btn--danger:hover {
  background: var(--danger);
}

.btn--sm {
  padding: 0.375rem 0.75rem;
  font-size: 0.8125rem;
}

.btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* Expand Button */
.expand-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  background: transparent;
  border: none;
  color: var(--accent);
  cursor: pointer;
  font-size: 0.875rem;
  font-weight: 500;
  padding: 0;
  margin-bottom: 1rem;
}

.expand-icon {
  width: 16px;
  height: 16px;
  transition: transform 0.2s ease;
}

.expand-icon--open {
  transform: rotate(90deg);
}

/* Forms */
.create-form {
  background: var(--bg-tertiary);
  border-radius: 8px;
  padding: 1rem;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.form-stack {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.form-input {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 6px;
  padding: 0.625rem 0.875rem;
  color: var(--text-primary);
  font-size: 0.875rem;
}

.form-input:focus {
  border-color: var(--accent);
}

.form-input::placeholder {
  color: var(--text-muted);
}

.form-input::-webkit-calendar-picker-indicator {
  filter: invert(0.85) brightness(1.2);
  cursor: pointer;
}

.form-select {
  padding: 0.5rem 0.75rem;
  background: var(--bg-deeper);
  border: 1px solid var(--border);
  border-radius: 6px;
  color: var(--text-primary);
  font-size: 0.8125rem;
}

.form-select--inline {
  padding: 0.375rem 0.5rem;
  font-size: 0.8125rem;
}

.select-label {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  color: var(--text-secondary);
  font-size: 0.875rem;
}

.form-select--vis {
  padding: 0.25rem 0.375rem;
  font-size: 0.6875rem;
  font-weight: 600;
  border-radius: 4px;
}

.form-select--public { background: rgba(34, 197, 94, 0.15); color: var(--success); border-color: rgba(34, 197, 94, 0.3); }
.form-select--course { background: rgba(59, 130, 246, 0.15); color: var(--accent-text); border-color: rgba(59, 130, 246, 0.3); }
.form-select--pending_public { background: rgba(234, 179, 8, 0.15); color: var(--warning); border-color: rgba(234, 179, 8, 0.3); }
.form-select--draft { background: rgba(148, 163, 184, 0.15); color: var(--text-secondary); border-color: rgba(148, 163, 184, 0.3); }

.form-group--inline {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0;
}

.form-group--inline label {
  color: var(--text-secondary);
  font-size: 0.875rem;
  white-space: nowrap;
}

.form-actions {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.form-actions--sticky {
  position: sticky;
  bottom: 0;
  z-index: 4;
  flex-wrap: wrap;
  margin-top: 1rem;
  padding: 0.85rem 0 0;
  border-top: 1px solid var(--border-color);
  background: var(--bg-secondary);
}

.settings-dirty-label {
  margin-left: auto;
  color: var(--text-muted);
  font-size: 0.75rem;
}

.settings-scope {
  max-width: 70ch;
  margin: -0.75rem 0 1rem;
  color: var(--text-muted);
  font-size: 0.8rem;
  line-height: 1.5;
}

@media (max-width: 768px) {
  .admin-section-nav {
    position: static;
  }
}

@media (max-width: 640px) {
  .admin-attention {
    flex-direction: column;
  }

  .admin-attention__actions {
    margin-left: 0;
  }

  .settings-dirty-label {
    width: 100%;
    margin-left: 0;
  }
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  color: var(--text-secondary);
  font-size: 0.875rem;
  cursor: pointer;
}

.checkbox-label input {
  accent-color: var(--accent);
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

.data-table--compact td {
  padding: 0.625rem 1rem;
  font-size: 0.8125rem;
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

.cell-muted {
  color: var(--text-muted);
}

.cell-mono {
  font-family: monospace;
  font-size: 0.8125rem;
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

.action-btn--test {
  background: rgba(245, 158, 11, 0.15);
  color: var(--warning);
}

.action-btn--test:hover {
  background: var(--warning);
  color: white;
}

.action-btn--test:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.action-btn--cache {
  background: rgba(168, 85, 247, 0.15);
  color: var(--purple);
}

.action-btn--cache:hover {
  background: var(--purple);
  color: white;
}

.action-btn--cache:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.action-btn--cache .spin {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.action-btn--available {
  background: rgba(34, 197, 94, 0.15);
  color: var(--success);
}

.action-btn--available:hover {
  background: var(--success);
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

/* Event Badges (color-coded pills for activity/session feeds) */
.event-badge {
  display: inline-block;
  padding: 0.15rem 0.5rem;
  border-radius: 9999px;
  font-size: 0.6875rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.02em;
  white-space: nowrap;
}

.event-badge--lab_started       { background: rgba(59, 130, 246, 0.15); color: var(--accent-text); }
.event-badge--lab_stopped       { background: rgba(100, 116, 139, 0.2); color: var(--text-secondary); }
.event-badge--lab_completed     { background: rgba(34, 197, 94, 0.15); color: var(--success); }
.event-badge--flag_correct      { background: rgba(34, 197, 94, 0.15); color: var(--success); }
.event-badge--flag_incorrect    { background: rgba(239, 68, 68, 0.15); color: var(--danger); }
.event-badge--hint_used         { background: rgba(245, 158, 11, 0.15); color: var(--warning); }
.event-badge--user_registered   { background: rgba(168, 85, 247, 0.15); color: var(--badge-purple); }
.event-badge--user_approved     { background: rgba(168, 85, 247, 0.15); color: var(--badge-purple); }
.event-badge--session_expired   { background: rgba(245, 158, 11, 0.15); color: var(--warning); }
.event-badge--vpn_downloaded    { background: rgba(6, 182, 212, 0.15); color: var(--badge-cyan); }
.event-badge--course_enrolled   { background: rgba(236, 72, 153, 0.15); color: var(--badge-pink); }
.event-badge--achievement_awarded { background: rgba(245, 158, 11, 0.15); color: var(--warning); }

/* Diagnostic activity (admin-initiated) */
.event-badge--diagnostic        { background: rgba(245, 158, 11, 0.15); color: var(--warning); }

.admin-session-tag {
  display: inline-block;
  margin-left: 0.375rem;
  padding: 0.125rem 0.5rem;
  border-radius: 0.25rem;
  font-size: 0.625rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  background: rgba(239, 68, 68, 0.15);
  color: var(--danger);
  border: 1px solid rgba(239, 68, 68, 0.3);
}

.diagnostic-tag {
  display: inline-block;
  margin-left: 0.375rem;
  padding: 0.125rem 0.5rem;
  border-radius: 0.25rem;
  font-size: 0.625rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  background: rgba(245, 158, 11, 0.1);
  color: var(--warning);
  border: 1px solid rgba(245, 158, 11, 0.25);
  vertical-align: middle;
}

.activity-row--diagnostic {
  background: rgba(245, 158, 11, 0.03);
}

.activity-row--diagnostic td {
  opacity: 0.75;
}

.activity-row--diagnostic td:nth-child(2) {
  opacity: 1;
}

/* Session status badges */
.event-badge--session-running   { background: rgba(34, 197, 94, 0.15); color: var(--success); }
.event-badge--session-stopped   { background: rgba(100, 116, 139, 0.2); color: var(--text-secondary); }
.event-badge--session-expired   { background: rgba(245, 158, 11, 0.15); color: var(--warning); }
.event-badge--session-error     { background: rgba(239, 68, 68, 0.15); color: var(--danger); }

/* Empty State */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 3rem;
  color: var(--text-muted);
}

.empty-icon {
  width: 48px;
  height: 48px;
  margin-bottom: 1rem;
  opacity: 0.5;
}

/* Pending list styles moved to components/AdminPendingTab.vue */

/* Labs List */
.lab-tabs {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 1.5rem;
  border-bottom: 2px solid var(--border-color);
}

.lab-tab {
  position: relative;
  padding: 0.75rem 1.5rem;
  background: transparent;
  border: none;
  border-bottom: 3px solid transparent;
  color: var(--text-muted);
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  margin-bottom: -2px;
}

.lab-tab:hover {
  color: var(--text-primary);
  background: var(--bg-tertiary);
}

.lab-tab--active {
  color: var(--accent);
  border-bottom-color: var(--accent);
}

.lab-tab__dirty {
  position: absolute;
  top: 0.35rem;
  right: 0.35rem;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--warning);
}

.labs-toolbar {
  display: flex;
  justify-content: flex-end;
  gap: 0.5rem;
  margin-bottom: 0.25rem;
}

.labs-content {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.lab-category-section {
  background: var(--bg-secondary);
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid var(--border-color);
}

.lab-category-header {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1rem 1.25rem;
  background: var(--bg-tertiary);
  border: none;
  cursor: pointer;
  transition: background 0.2s ease;
  text-align: left;
}

.lab-category-header:hover {
  background: var(--bg-primary);
}

.lab-category-name {
  font-weight: 600;
  color: var(--text-primary);
  text-transform: capitalize;
  font-size: 1rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.lab-track-name {
  color: var(--accent);
  font-weight: 600;
}

.lab-level-separator {
  color: var(--text-muted);
  margin: 0 0.25rem;
}

.lab-level-name {
  color: var(--text-primary);
  font-weight: 500;
}

.lab-category-count {
  color: var(--text-muted);
  font-size: 0.875rem;
  margin-left: 0.5rem;
}

.lab-category-toggle {
  color: var(--text-muted);
  font-size: 1.25rem;
  font-weight: 300;
  width: 24px;
  text-align: center;
}

.lab-category-content {
  padding: 0.5rem;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.lab-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.875rem 1rem;
  background: var(--bg-tertiary);
  border-radius: 6px;
  margin: 0 0.5rem 0.5rem 0.5rem;
}

.lab-info {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.lab-status-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  flex-shrink: 0;
}

.lab-status-dot--active {
  background: var(--success);
}

.lab-status-dot--inactive {
  background: var(--text-muted);
}

.lab-name {
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 0.25rem 0;
}

.lab-meta {
  font-size: 0.8125rem;
  color: var(--text-muted);
  margin: 0;
}

.lab-actions {
  display: flex;
  gap: 0.5rem;
}

/* Exercise Management - Tester-style flat list */
.exercise-list {
  border: 1px solid var(--border-color);
  border-radius: 6px;
  background: var(--bg-primary);
  margin: 0.25rem 0.5rem 0.5rem;
  overflow: hidden;
}

.exercise-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.4rem 0.75rem;
  font-size: 0.8125rem;
  color: var(--text-secondary);
  border-bottom: 1px solid rgba(51, 65, 85, 0.4);
  transition: background 0.15s ease;
}

.exercise-item:last-child {
  border-bottom: none;
}

.exercise-item:hover {
  background: var(--hover-bg);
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

.exercise-name {
  flex: 1;
  font-weight: 500;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.exercise-badge {
  display: inline-flex;
  align-items: center;
  padding: 0.0625rem 0.375rem;
  border-radius: 3px;
  font-size: 0.6875rem;
  font-weight: 600;
  flex-shrink: 0;
  text-transform: capitalize;
}

.exercise-badge--difficulty {
  background: rgba(59, 130, 246, 0.15);
  color: var(--accent-text);
  border: 1px solid rgba(59, 130, 246, 0.3);
}

.exercise-badge--duration {
  background: rgba(100, 116, 139, 0.15);
  color: var(--text-secondary);
  border: 1px solid rgba(100, 116, 139, 0.3);
}

.exercise-badge--creator {
  background: var(--bg-tertiary);
  color: var(--text-muted);
  font-size: 0.625rem;
  padding: 0.0625rem 0.375rem;
  border-radius: 3px;
}

.exercise-vis-select {
  appearance: none;
  -webkit-appearance: none;
  padding: 0.125rem 1.125rem 0.125rem 0.375rem;
  border-radius: 3px;
  font-size: 0.6875rem;
  font-weight: 600;
  border: 1px solid rgba(100, 116, 139, 0.3);
  background-color: rgba(100, 116, 139, 0.1);
  color: var(--text-secondary);
  cursor: pointer;
  flex-shrink: 0;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='8' height='8' viewBox='0 0 8 8'%3E%3Cpath fill='%2394a3b8' d='M0 2l4 4 4-4z'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 0.25rem center;
}

.exercise-vis-select--public {
  border-color: rgba(34, 197, 94, 0.3);
  color: var(--success);
  background-color: rgba(34, 197, 94, 0.1);
}

.exercise-vis-select--course {
  border-color: rgba(59, 130, 246, 0.3);
  color: var(--accent-text);
  background-color: rgba(59, 130, 246, 0.1);
}

.exercise-vis-select--pending_public {
  border-color: rgba(245, 158, 11, 0.3);
  color: var(--warning);
  background-color: rgba(245, 158, 11, 0.1);
}

.exercise-vis-select--draft {
  border-color: rgba(100, 116, 139, 0.3);
  color: var(--text-secondary);
  background-color: rgba(100, 116, 139, 0.1);
}

.exercise-actions {
  display: flex;
  gap: 0.5rem;
  flex-shrink: 0;
}

.review-badge {
  display: inline-flex;
  align-items: center;
  padding: 0.125rem 0.5rem;
  border-radius: 9999px;
  border: 1px solid var(--border-color);
  font-size: 0.6875rem;
  font-weight: 700;
  letter-spacing: 0.02em;
  white-space: nowrap;
}

.review-badge--reviewed {
  border-color: rgba(34, 197, 94, 0.35);
  color: var(--success);
  background: rgba(34, 197, 94, 0.1);
}

.review-badge--provisional {
  border-color: rgba(245, 158, 11, 0.35);
  color: var(--warning);
  background: rgba(245, 158, 11, 0.1);
}

.review-badge--pending {
  border-color: rgba(59, 130, 246, 0.35);
  color: var(--accent-text);
  background: rgba(59, 130, 246, 0.1);
}

.review-badge--missing {
  border-color: rgba(239, 68, 68, 0.35);
  color: var(--danger);
  background: rgba(239, 68, 68, 0.1);
}

.nice-coverage {
  margin: 0 0 1rem;
  padding: 0.85rem 1rem;
  border: 1px solid var(--border);
  border-radius: 0.6rem;
  background: var(--surface-1, rgba(255, 255, 255, 0.03));
}

.nice-coverage__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  flex-wrap: wrap;
}

.nice-coverage__meta {
  display: block;
  margin-top: 0.2rem;
  color: var(--text-muted);
  font-size: 0.8125rem;
}

.nice-coverage__error {
  margin: 0.5rem 0 0;
  color: var(--danger);
  font-size: 0.8125rem;
}

.nice-coverage__queue {
  margin-top: 0.75rem;
  border-top: 1px solid var(--border);
  padding-top: 0.65rem;
}

.nice-coverage__queue-title {
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--text-muted);
  margin-bottom: 0.45rem;
}

.nice-coverage__row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 0.35rem 0;
  border-bottom: 1px solid var(--border-faint, rgba(255, 255, 255, 0.06));
}

.nice-coverage__row:last-of-type {
  border-bottom: none;
}

.nice-coverage__lab {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.nice-coverage__lab small {
  color: var(--text-muted);
  font-size: 0.75rem;
}

.nice-coverage__more,
.nice-coverage__empty {
  margin-top: 0.45rem;
  color: var(--text-muted);
  font-size: 0.75rem;
}

.exercise-action-btn {
  display: inline-flex;
  align-items: center;
  padding: 0.125rem 0.4rem;
  border-radius: 3px;
  font-size: 0.625rem;
  font-weight: 700;
  border: 1px solid rgba(100, 116, 139, 0.3);
  background: rgba(100, 116, 139, 0.15);
  color: var(--text-secondary);
  cursor: pointer;
  transition: background 0.15s ease, border-color 0.15s ease;
  line-height: 1.5;
}

.exercise-action-btn:hover {
  background: rgba(100, 116, 139, 0.25);
  filter: brightness(1.2);
}

.exercise-action-btn--danger {
  background: rgba(239, 68, 68, 0.15);
  color: var(--danger);
  border-color: rgba(239, 68, 68, 0.3);
}

.exercise-action-btn--danger:hover {
  background: rgba(239, 68, 68, 0.25);
}

.exercise-action-btn--success {
  background: rgba(34, 197, 94, 0.15);
  color: var(--success);
  border-color: rgba(34, 197, 94, 0.3);
}

.exercise-action-btn--success:hover {
  background: rgba(34, 197, 94, 0.25);
}

.exercise-action-btn--test {
  background: rgba(245, 158, 11, 0.15);
  color: var(--warning);
  border-color: rgba(245, 158, 11, 0.3);
}

.exercise-action-btn--test:hover {
  background: rgba(245, 158, 11, 0.25);
}

.exercise-action-btn--test:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

/* Inline quick-test row */
.quick-test-row td {
  background: var(--bg-secondary);
  border-bottom: 2px solid var(--border-color);
}

.category-toggle-btn {
  margin-left: auto;
  margin-right: 0.5rem;
}

.empty-state {
  text-align: center;
  padding: 3rem;
  color: var(--text-muted);
}

/* Session History */
.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.session-history {
  margin-top: 2rem;
}

/* Sessions Health Dashboard */
.sessions-health-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
  gap: 1.5rem;
}

.session-health-card {
  background: var(--bg-tertiary);
  border-radius: 12px;
  padding: 1.25rem;
  border: 1px solid var(--border-color);
  transition: all 0.2s ease;
}

.session-health-card--warning {
  border-color: var(--warning);
  background: rgba(245, 158, 11, 0.05);
}

.session-health-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 1rem;
}

.session-user-info {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.session-username {
  font-weight: 600;
  font-size: 1.1rem;
  color: var(--text-primary);
}

.session-lab {
  color: var(--text-secondary);
  font-size: 0.9rem;
}

.session-time {
  font-family: 'JetBrains Mono', monospace;
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--success);
  background: rgba(34, 197, 94, 0.1);
  padding: 0.25rem 0.75rem;
  border-radius: 6px;
}

.session-time--warning {
  color: var(--danger);
  background: var(--danger-bg);
  animation: pulse 1s infinite;
}

.session-network {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 1rem;
  padding: 0.5rem 0;
  border-bottom: 1px solid var(--border-color);
}

.network-label {
  color: var(--text-secondary);
  font-size: 0.875rem;
}

.network-value {
  font-family: 'JetBrains Mono', monospace;
  color: var(--text-primary);
}

.containers-section {
  margin-bottom: 1rem;
}

.containers-title {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: 0.5rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.containers-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.container-row {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.5rem 0.75rem;
  background: var(--bg-secondary);
  border-radius: 6px;
  font-size: 0.875rem;
}

.container-name {
  font-weight: 500;
  color: var(--text-primary);
  flex: 1;
}

.container-status {
  padding: 0.125rem 0.5rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
}

.container-status--running {
  background: rgba(34, 197, 94, 0.15);
  color: var(--success);
}

.container-status--exited {
  background: rgba(239, 68, 68, 0.15);
  color: var(--danger);
}

.container-status--paused {
  background: rgba(245, 158, 11, 0.15);
  color: var(--warning);
}

.container-health {
  padding: 0.125rem 0.5rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 600;
}

.container-health--healthy {
  background: rgba(34, 197, 94, 0.15);
  color: var(--success);
}

.container-health--unhealthy {
  background: rgba(239, 68, 68, 0.15);
  color: var(--danger);
}

.container-health--starting {
  background: rgba(245, 158, 11, 0.15);
  color: var(--warning);
}

.container-ports {
  color: var(--accent);
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.75rem;
  font-weight: 500;
}

.container-resources {
  color: var(--text-secondary);
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.75rem;
}

.container-port-test {
  display: inline-flex;
  align-items: center;
  gap: 0.375rem;
  margin-left: 0.25rem;
}

.port-test-result .status-badge {
  font-size: 0.6875rem;
  padding: 0.1rem 0.35rem;
  font-family: 'JetBrains Mono', monospace;
}

.no-containers {
  color: var(--text-secondary);
  font-style: italic;
  font-size: 0.875rem;
}

.session-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.5rem;
  padding-top: 0.75rem;
  border-top: 1px solid var(--border-color);
}

/* Stale session card */
.session-health-card--stale {
  border-color: var(--danger);
  background: rgba(239, 68, 68, 0.05);
}

.session-health-card--diagnostic {
  border-color: rgba(245, 158, 11, 0.4);
  background: rgba(245, 158, 11, 0.04);
  opacity: 0.8;
}

.session-health-card--diagnostic .session-username {
  opacity: 0.75;
}

/* VPN status row */
.session-vpn-status {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.5rem;
}

.vpn-status-label {
  color: var(--text-secondary);
  font-size: 0.875rem;
  font-weight: 500;
}

.vpn-badge {
  padding: 0.125rem 0.5rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
}

.vpn-badge--connected {
  background: rgba(34, 197, 94, 0.15);
  color: var(--success);
}

.vpn-badge--disconnected {
  background: rgba(245, 158, 11, 0.15);
  color: var(--warning);
}

.vpn-badge--unregistered {
  background: rgba(239, 68, 68, 0.15);
  color: var(--danger);
}

.vpn-badge--none {
  background: rgba(100, 116, 139, 0.2);
  color: var(--text-secondary);
}

.vpn-handshake {
  font-weight: 400;
  font-size: 0.7rem;
  text-transform: none;
  opacity: 0.8;
}

.session-connectivity-status {
  display: flex;
  gap: 1rem;
  align-items: center;
  flex-wrap: wrap;
}

.session-rangebox-status {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.impersonate-btn {
  border-color: var(--purple) !important;
  color: var(--purple) !important;
}

.impersonate-btn:hover {
  background: rgba(139, 92, 246, 0.15) !important;
}

/* Stale warning banner */
.stale-warning {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 0.75rem;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: 6px;
  margin-bottom: 0.75rem;
  color: var(--danger);
  font-size: 0.8rem;
  font-weight: 500;
}

.stale-warning-icon {
  width: 16px;
  height: 16px;
  flex-shrink: 0;
}

/* Container IP badge */
.container-ip {
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.75rem;
  color: var(--text-secondary);
  background: var(--bg-primary);
  padding: 0.125rem 0.375rem;
  border-radius: 3px;
}

/* Warning button variant */
.btn--warning {
  background: rgba(245, 158, 11, 0.15);
  color: var(--warning);
  border: 1px solid rgba(245, 158, 11, 0.3);
}
.btn--warning:hover {
  background: rgba(245, 158, 11, 0.25);
}

.panel-actions {
  display: flex;
  gap: 0.75rem;
}

/* VPN Time Filter */
.vpn-filter-bar {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 1rem;
  flex-wrap: wrap;
}

.vpn-filter-presets {
  display: flex;
  gap: 0.375rem;
}

.vpn-filter-pill {
  background: transparent;
  border: 1px solid var(--border-color);
  color: var(--text-secondary);
  padding: 0.3125rem 0.75rem;
  border-radius: 9999px;
  font-size: 0.75rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.15s ease;
  white-space: nowrap;
}

.vpn-filter-pill:hover {
  border-color: var(--nav-label);
}

.vpn-filter-pill--active {
  background: var(--accent);
  border-color: var(--accent);
  color: #ffffff;
}

.vpn-filter-pill--active:hover {
  background: var(--accent);
  border-color: #2563eb;
}

.vpn-filter-custom {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

/* VPN Tab */
.vpn-stats {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.vpn-stat-card {
  padding: 1.25rem;
  border-radius: 8px;
  text-align: center;
}

.vpn-stat-card--registered {
  background: rgba(34, 197, 94, 0.15);
  border: 1px solid var(--success);
}

.vpn-stat-card--unregistered {
  background: rgba(245, 158, 11, 0.15);
  border: 1px solid var(--warning);
}

.vpn-stat-value {
  display: block;
  font-size: 2rem;
  font-weight: 700;
  color: var(--text-primary);
}

.vpn-stat-label {
  font-size: 0.8125rem;
  color: var(--text-muted);
}

.unregistered-section {
  margin-bottom: 1.5rem;
}

.unregistered-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.unregistered-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.75rem 1rem;
  background: var(--bg-tertiary);
  border-radius: 6px;
}

.unregistered-info {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.unregistered-name {
  font-weight: 500;
  color: var(--text-primary);
}

.unregistered-ip {
  font-family: monospace;
  font-size: 0.8125rem;
  color: var(--text-muted);
}

.peers-section {
  margin-top: 1.5rem;
}

.server-badge {
  background: var(--purple);
  color: white;
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 500;
}

.handshake-active {
  color: var(--success);
}

.health-badge {
  display: inline-block;
  padding: 0.15rem 0.5rem;
  border-radius: 4px;
  font-size: 0.7rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  cursor: help;
}

.health-badge--ok {
  background: rgba(34, 197, 94, 0.15);
  color: var(--success);
}

.health-badge--warn {
  background: rgba(234, 179, 8, 0.18);
  color: #ca8a04;
}

.health-badge--bad {
  background: rgba(239, 68, 68, 0.18);
  color: var(--danger);
}

.transfer-down::before {
  content: 'â†“';
  margin-right: 0.25rem;
}

.transfer-up::before {
  content: 'â†‘';
  margin-right: 0.25rem;
}

.transfer-up {
  margin-left: 0.75rem;
}

/* Modal */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}

.modal {
  background: var(--bg-secondary);
  border-radius: 12px;
  padding: 1.5rem;
  width: 100%;
  max-width: 400px;
  border: 1px solid var(--border-color);
}

.modal--large {
  max-width: 900px;
  max-height: 90vh;
  overflow-y: auto;
}

.lab-edit-tabs {
  display: flex;
  gap: 0.25rem;
  margin-bottom: 1.25rem;
  border-bottom: 1px solid var(--border-color);
  padding-bottom: 0;
}

.lab-edit-tab {
  padding: 0.5rem 1.25rem;
  background: none;
  border: none;
  border-bottom: 2px solid transparent;
  color: var(--text-muted);
  cursor: pointer;
  font-size: 0.875rem;
  font-weight: 500;
  transition: color 0.2s, border-color 0.2s;
}

.lab-edit-tab:hover {
  color: var(--text-primary);
}

.lab-edit-tab--active {
  color: var(--accent);
  border-bottom-color: var(--accent);
}

.modal--xlarge {
  max-width: 1100px;
  max-height: 90vh;
  overflow-y: auto;
}

/* Create Lab Tabs */
.create-lab-tabs {
  display: flex;
  gap: 0;
  margin-bottom: 1rem;
  border-bottom: 1px solid var(--border);
}
.create-lab-tab {
  background: none;
  border: none;
  color: var(--text-secondary);
  padding: 0.5rem 1rem;
  font-size: 0.85rem;
  cursor: pointer;
  border-bottom: 2px solid transparent;
  transition: all 0.2s;
}
.create-lab-tab:hover { color: var(--text-primary); }
.create-lab-tab.active {
  color: var(--accent);
  border-bottom-color: var(--accent);
}

/* YAML Import layout */
.create-lab-yaml-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
}
.create-lab-yaml-col { min-width: 0; }

.label-hint {
  font-size: 0.75rem;
  font-weight: 400;
  color: var(--text-secondary);
  margin-left: 0.25rem;
}

/* YAML parse feedback */
.yaml-parse-error {
  margin-top: 0.4rem;
  font-size: 0.8rem;
  color: var(--danger);
}
.yaml-preview {
  background: rgba(99, 102, 241, 0.08);
  border: 1px solid rgba(99, 102, 241, 0.2);
  border-radius: 8px;
  padding: 0.75rem 1rem;
  margin-top: 0.75rem;
}
.yaml-preview__title {
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--text-secondary);
  margin-bottom: 0.5rem;
}
.yaml-preview__grid {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
}
.yaml-preview__tag {
  display: inline-block;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 4px;
  padding: 0.2rem 0.5rem;
  font-size: 0.78rem;
  color: var(--text-primary);
}
.yaml-preview__tag--flag {
  border-color: rgba(34, 197, 94, 0.3);
  color: var(--success);
}
.yaml-preview__tag--test {
  border-color: rgba(99, 102, 241, 0.3);
  color: var(--accent);
}

.modal-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 0.25rem 0;
}

.modal-subtitle {
  font-size: 0.875rem;
  color: var(--text-muted);
  margin: 0 0 1rem 0;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
  margin-top: 1.5rem;
}

/* Spinner */
.spinner-icon {
  width: 16px;
  height: 16px;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Transitions */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.slide-enter-active,
.slide-leave-active {
  transition: all 0.3s ease;
  overflow: hidden;
}

.slide-enter-from,
.slide-leave-to {
  opacity: 0;
  max-height: 0;
}

.slide-enter-to,
.slide-leave-from {
  max-height: 300px;
}

/* Responsive */
@media (max-width: 768px) {
  .admin-page {
    padding: 1rem;
  }

  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .form-grid {
    grid-template-columns: 1fr;
  }

  .lab-item {
    flex-direction: column;
    gap: 1rem;
    align-items: flex-start;
  }

  .lab-actions {
    width: 100%;
  }

  .lab-actions .btn {
    flex: 1;
  }

  .vpn-stats {
    grid-template-columns: 1fr;
  }
}

/* Course Management Styles */
.invite-code-admin {
  font-size: 0.8rem;
  color: var(--warning);
  background: rgba(245, 158, 11, 0.1);
  font-family: 'JetBrains Mono', monospace;
}

.invite-code-admin:hover {
  background: rgba(245, 158, 11, 0.2);
}

.course-manage-section {
  margin-top: 1.5rem;
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 12px;
  padding: 1.25rem;
}

.retention-panel {
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid var(--border-color);
}

.course-staff-panel {
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid var(--border-color);
}

.course-staff-panel__row {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  flex-wrap: wrap;
  margin-bottom: 0.5rem;
}

.course-staff-panel__row .form-input {
  min-width: 10rem;
  flex: 1 1 12rem;
}

.retention-panel__title {
  margin: 0 0 0.25rem;
  font-size: 0.9rem;
}

.retention-panel__lead {
  margin: 0 0 0.75rem;
  color: var(--text-muted);
  font-size: 0.78rem;
  line-height: 1.5;
  max-width: 72ch;
}

.retention-panel__row {
  display: flex;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.retention-panel__field {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  font-size: 0.72rem;
  color: var(--text-secondary);
}

.retention-panel__field--grow {
  flex: 1 1 260px;
}

.retention-panel__actions {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
  margin-top: 0.75rem;
}

.retention-panel__message {
  margin: 0.6rem 0 0;
  color: var(--text-secondary);
  font-size: 0.78rem;
}

.retention-panel__counts {
  margin: 0.6rem 0 0;
  padding: 0.6rem;
  background: var(--bg-primary);
  border-radius: 6px;
  font-size: 0.72rem;
  overflow-x: auto;
}

.retention-panel__runs {
  margin: 0.6rem 0 0;
  padding-left: 1.1rem;
  color: var(--text-secondary);
  font-size: 0.75rem;
}

.assign-instructor-row {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 1rem;
  padding: 0.5rem 0;
}

.assign-instructor-label {
  font-size: 0.85rem;
  color: var(--text-secondary);
  white-space: nowrap;
}

.assign-instructor-select {
  max-width: 300px;
}

.sub-tabs {
  display: flex;
  gap: 0.25rem;
  margin-bottom: 1rem;
  border-bottom: 1px solid var(--border-color);
}

.sub-tab {
  background: none;
  border: none;
  color: var(--text-muted);
  padding: 0.6rem 1rem;
  font-size: 0.85rem;
  font-weight: 500;
  cursor: pointer;
  border-bottom: 2px solid transparent;
  transition: all 0.2s;
}

.sub-tab:hover {
  color: var(--text-primary);
}

.sub-tab.active {
  color: var(--accent);
  border-bottom-color: var(--accent);
}

.sub-tab-content {
  padding: 0.5rem 0;
}

.enroll-form {
  display: flex;
  gap: 0.75rem;
  margin-bottom: 1rem;
  align-items: center;
}

.enroll-form .form-input {
  flex: 1;
  max-width: 400px;
}

.form-input--sm {
  padding: 0.45rem 0.75rem;
  font-size: 0.85rem;
}

.settings-textarea {
  width: 100%;
  min-height: 10rem;
  resize: vertical;
  font-family: 'JetBrains Mono', ui-monospace, monospace;
  font-size: 0.8rem;
  line-height: 1.5;
}

.assign-labs-form h4 {
  color: var(--text-primary);
  margin: 0;
}

.assign-labs-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 0.75rem;
}

.assign-selected-btn {
  margin-top: 1rem;
  padding: 0.5rem 1.25rem;
  font-size: 0.8125rem;
}

.btn--outline {
  background: transparent;
  border: 1px solid var(--border-color);
  color: var(--text-muted);
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.15s;
}

.btn--outline:hover {
  color: var(--text-primary);
  border-color: var(--text-secondary);
}

.btn--xs {
  padding: 0.25rem 0.625rem;
  font-size: 0.7rem;
  font-weight: 500;
}

/* Lab Assignment Accordion */
.assign-accordion {
  max-height: 450px;
  overflow-y: auto;
  background: var(--bg-primary);
  border-radius: 8px;
  padding: 0.25rem;
}

.assign-group {
  margin-bottom: 0.125rem;
}

.assign-group__header-row {
  display: flex;
  align-items: center;
  gap: 0.375rem;
}

.assign-group__header {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  flex: 1;
  min-width: 0;
  padding: 0.5rem 0.75rem;
  background: var(--bg-tertiary);
  border: none;
  border-radius: 6px 0 0 6px;
  color: var(--text-primary);
  cursor: pointer;
  font-size: 0.8125rem;
  font-weight: 600;
  transition: background 0.15s;
}

.assign-group__add-all {
  flex-shrink: 0;
  border-radius: 0 6px 6px 0 !important;
  padding: 0.5rem 0.625rem !important;
  font-size: 0.7rem !important;
  letter-spacing: 0.02em;
  height: auto;
  align-self: stretch;
}

.assign-group__header:hover {
  background: #3b4f6b;
}

.assign-group__chevron {
  width: 14px;
  height: 14px;
  flex-shrink: 0;
  transition: transform 0.2s;
  color: var(--text-muted);
}

.assign-group__chevron--open {
  transform: rotate(90deg);
}

.assign-group__track {
  color: var(--accent);
}

.assign-group__sep {
  color: var(--text-muted);
  font-weight: 400;
}

.assign-group__level {
  color: var(--text-secondary);
  font-weight: 500;
}

.assign-group__count {
  color: var(--text-muted);
  font-size: 0.75rem;
  margin-left: auto;
}

.assign-group__body {
  padding: 0.25rem 0 0.25rem 1.75rem;
}

.lab-checkbox-label {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.35rem 0.5rem;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.85rem;
  color: var(--text-secondary);
  transition: background 0.15s;
}

.lab-checkbox-label:hover {
  background: var(--bg-tertiary);
}

.lab-checkbox-label input[type="checkbox"] {
  accent-color: var(--accent);
}

.lab-checkbox-name {
  flex: 1;
}

.lab-checkbox-diff {
  font-size: 0.7rem;
  color: var(--text-muted);
  text-transform: capitalize;
}

.exclusive-badge {
  font-size: 0.6rem;
  padding: 0.1rem 0.35rem;
  border-radius: 3px;
  border: 1px solid rgba(167, 139, 250, 0.4);
  background: rgba(167, 139, 250, 0.12);
  color: var(--purple);
  white-space: nowrap;
}

.visibility-toggle {
  font-size: 0.7rem;
  padding: 0.2rem 0.5rem;
  border-radius: 4px;
  border: 1px solid var(--nav-label);
  background: transparent;
  cursor: pointer;
  transition: all 0.15s;
  white-space: nowrap;
  font-weight: 500;
}

.visibility-toggle--public {
  color: var(--badge-green);
  border-color: rgba(34, 197, 94, 0.3);
  background: rgba(34, 197, 94, 0.1);
}

.visibility-toggle--public:hover {
  border-color: rgba(34, 197, 94, 0.5);
  background: rgba(34, 197, 94, 0.2);
}

.visibility-toggle--exclusive {
  color: var(--badge-purple);
  border-color: rgba(167, 139, 250, 0.3);
  background: rgba(167, 139, 250, 0.1);
}

.visibility-toggle--exclusive:hover {
  border-color: rgba(167, 139, 250, 0.5);
  background: rgba(167, 139, 250, 0.2);
}

.visibility-toggle--off {
  color: var(--text-muted);
  border-color: rgba(100, 116, 139, 0.2);
  background: transparent;
}

.visibility-toggle--off:hover {
  border-color: rgba(100, 116, 139, 0.4);
  background: rgba(100, 116, 139, 0.1);
}

.visibility-group {
  display: inline-flex;
  gap: 0.25rem;
}

.status-badge--exclusive {
  color: var(--purple);
  background: rgba(167, 139, 250, 0.15);
}

/* Course Controls */
.course-controls {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 1rem;
  gap: 1rem;
  flex-wrap: wrap;
}

.course-filters {
  display: flex;
  gap: 0.5rem;
}

.filter-btn {
  padding: 0.375rem 0.875rem;
  border: 1px solid var(--border-color);
  background: transparent;
  color: var(--text-muted);
  border-radius: 6px;
  font-size: 0.75rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.15s;
}

.filter-btn:hover {
  color: var(--text-primary);
  border-color: var(--text-secondary);
}

.filter-btn--active {
  background: var(--accent);
  color: white;
  border-color: var(--accent);
}

.course-sort {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.course-sort .form-input--sm {
  max-width: 160px;
}

.sort-dir-btn {
  display: flex;
  align-items: center;
  padding: 0.375rem;
  background: transparent;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  color: var(--text-muted);
  cursor: pointer;
  transition: all 0.15s;
}

.sort-dir-btn:hover {
  color: var(--text-primary);
  border-color: var(--text-secondary);
}

.action-btn--archive {
  background: rgba(148, 163, 184, 0.15);
  color: var(--text-secondary);
}

.action-btn--archive:hover {
  background: var(--text-secondary);
  color: white;
}

.student-labs-row td {
  padding: 0 !important;
  background: var(--bg-secondary);
}

.student-labs-detail {
  padding: 0.75rem 1rem;
}

.data-table--nested {
  margin: 0;
  font-size: 0.8125rem;
}

.data-table--nested th {
  background: var(--bg-tertiary);
  padding: 0.375rem 0.5rem;
}

.data-table--nested td {
  padding: 0.375rem 0.5rem;
}

.status-badge--success {
  color: var(--success);
  background: rgba(34, 197, 94, 0.15);
}

.status-badge--warning {
  color: var(--warning);
  background: rgba(245, 158, 11, 0.15);
}

.status-badge--danger {
  color: var(--danger);
  background: rgba(239, 68, 68, 0.15);
}

.status-badge--muted {
  color: var(--text-secondary);
  background: rgba(148, 163, 184, 0.15);
}

.report-actions {
  margin-bottom: 1rem;
}

.report-description {
  color: var(--text-muted);
  font-size: 0.85rem;
}

.empty-state {
  color: var(--text-muted);
  text-align: center;
  padding: 2rem;
  font-size: 0.9rem;
}

.empty-state--error {
  color: var(--danger);
}

/* === Exercises Catalog Layout (sidebar + table) === */
.catalog-layout { display: flex; gap: 1rem; }

.topic-sidebar {
  width: 240px;
  min-width: 240px;
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 8px;
  padding: 1rem;
  height: fit-content;
  position: sticky;
  top: 1rem;
}

.sidebar-title {
  font-size: 0.625rem;
  font-weight: 700;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.1em;
  padding: 0 0.5rem 0.75rem;
}

.topic-item {
  display: flex;
  align-items: center;
  gap: 0.625rem;
  width: 100%;
  padding: 0.5rem 0.625rem;
  background: transparent;
  border: none;
  color: var(--text-secondary);
  font-size: 0.8125rem;
  font-weight: 500;
  cursor: pointer;
  border-radius: 6px;
  transition: all 0.15s ease;
  text-align: left;
}
.topic-item:hover { background: var(--hover-bg); color: var(--hover-text); }
.topic-item--active { background: var(--accent-bg, rgba(59, 130, 246, 0.1)); color: var(--accent); }

.topic-item__dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
.topic-item__name { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.topic-item__count {
  font-size: 0.6875rem;
  color: var(--text-muted);
  background: var(--bg-tertiary);
  padding: 0.0625rem 0.4375rem;
  border-radius: 9999px;
  flex-shrink: 0;
}
.topic-item--active .topic-item__count { background: rgba(59, 130, 246, 0.2); color: var(--accent); }

.labs-panel { flex: 1; min-width: 0; }

.filter-bar { display: flex; flex-wrap: wrap; gap: 0.75rem; margin-bottom: 1rem; }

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
.search-input::placeholder { color: var(--text-muted); }

.filter-select {
  padding: 0.5rem 0.75rem;
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 6px;
  color: var(--text-primary);
  font-size: 0.8125rem;
}

.results-count { font-size: 0.75rem; color: var(--text-muted); margin-bottom: 0.75rem; }

.table-wrapper {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 8px;
  overflow: hidden;
}

.lab-name { font-weight: 500; color: var(--text-primary); }
.lab-desc { font-size: 0.75rem; color: var(--text-muted); margin-top: 0.125rem; }

.difficulty-badge {
  font-size: 0.6875rem;
  font-weight: 600;
  padding: 0.125rem 0.5rem;
  border-radius: 9999px;
  text-transform: capitalize;
}
.difficulty-beginner { background: rgba(34, 197, 94, 0.15); color: var(--success); }
.difficulty-intermediate { background: rgba(234, 179, 8, 0.15); color: var(--warning); }
.difficulty-advanced { background: rgba(239, 68, 68, 0.15); color: var(--danger); }

.track-badge {
  display: inline-block;
  padding: 0.125rem 0.5rem;
  border-radius: 9999px;
  font-size: 0.6875rem;
  font-weight: 600;
  white-space: nowrap;
}

.empty-row { text-align: center; color: var(--text-muted); padding: 2rem 1rem !important; }
.sidebar-divider { border-top: 1px solid var(--border-color); margin: 0.75rem 0; }
.row--inactive { opacity: 0.65; }

@media (max-width: 768px) {
  .catalog-layout { flex-direction: column; }
  .topic-sidebar { width: 100%; min-width: unset; position: static; display: flex; flex-wrap: wrap; gap: 0.5rem; padding: 0.75rem; }
  .sidebar-title { width: 100%; padding-bottom: 0.5rem; }
  .topic-item { width: auto; padding: 0.375rem 0.75rem; }
}

/* Global modal styles (not scoped to work with CSS variables) */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.8) !important;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal {
  background: var(--bg-secondary) !important;
  border-radius: 12px;
  padding: 1.5rem;
  width: 100%;
  max-width: 400px;
  border: 1px solid var(--border-color) !important;
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
}

.modal-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--hover-text) !important;
  margin: 0 0 0.25rem 0;
}

.modal-subtitle {
  font-size: 0.875rem;
  color: var(--text-muted) !important;
  margin: 0 0 1rem 0;
}

.modal .form-input {
  background: var(--bg-tertiary) !important;
  border: 1px solid var(--nav-label) !important;
  border-radius: 6px;
  padding: 0.75rem 1rem;
  color: var(--hover-text) !important;
  font-size: 1rem;
  width: 100%;
}

.modal .form-input:focus {
  border-color: var(--accent) !important;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
  margin-top: 1.5rem;
}

.modal-actions .btn {
  padding: 0.625rem 1.25rem;
  border-radius: 6px;
  font-weight: 500;
  cursor: pointer;
  border: none;
}

.modal-actions .btn--secondary {
  background: var(--bg-tertiary) !important;
  color: var(--hover-text) !important;
}

.modal-actions .btn--secondary:hover {
  background: var(--nav-label) !important;
}

.modal-actions .btn--primary {
  background: var(--accent) !important;
  color: white !important;
}

.modal-actions .btn--primary:hover {
  background: var(--accent) !important;
}

/* Edit User Form */
.edit-user-form {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.form-section {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.edit-user-form .section-title {
  font-size: 1rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
  padding-bottom: 0.5rem;
  border-bottom: 1px solid var(--border-color);
}

.edit-user-form .form-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.edit-user-form .form-group label {
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--text-secondary);
}

.edit-user-form .form-input {
  width: 100%;
  padding: 0.75rem;
  background: var(--bg-tertiary);
  border: 1px solid var(--border-color);
  border-radius: 6px;
  color: var(--text-primary);
  font-size: 0.9375rem;
}

.edit-user-form .form-input:focus {
  border-color: var(--accent);
  box-shadow: 0 0 0 3px var(--accent-bg);
}

.edit-user-form .form-input.error {
  border-color: var(--error);
}

.edit-user-form .checkbox-group {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.edit-user-form .checkbox-label {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  cursor: pointer;
  font-size: 0.9375rem;
  color: var(--text-primary);
}

.edit-user-form .checkbox-label input[type="checkbox"] {
  width: 1.125rem;
  height: 1.125rem;
  cursor: pointer;
}

.edit-user-form .error-text {
  font-size: 0.8125rem;
  color: var(--error);
  margin-top: 0.25rem;
}

.edit-user-form .error-message {
  font-size: 0.875rem;
  color: var(--error);
  padding: 0.75rem;
  background: rgba(220, 38, 38, 0.1);
  border-radius: 6px;
  border: 1px solid var(--error);
}

.edit-user-form .success-message {
  font-size: 0.875rem;
  color: var(--success);
  padding: 0.75rem;
  background: rgba(34, 197, 94, 0.1);
  border-radius: 6px;
  border: 1px solid var(--success);
}

.password-change-badge {
  margin-left: 0.5rem;
  font-size: 0.875rem;
  opacity: 0.8;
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

/* User Details Modal */
.user-details-content {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.loading-state {
  text-align: center;
  padding: 2rem;
  color: var(--text-muted);
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1rem;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.info-label {
  font-size: 0.8125rem;
  color: var(--text-muted);
  font-weight: 500;
}

.info-value {
  font-size: 0.9375rem;
  color: var(--text-primary);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
}

.stat-item {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  padding: 1rem;
  background: var(--bg-primary);
  border-radius: 8px;
  border: 1px solid var(--border-color);
}

.stat-label {
  font-size: 0.8125rem;
  color: var(--text-muted);
  font-weight: 500;
}

.stat-value {
  font-size: 1.5rem;
  font-weight: 600;
  color: var(--text-primary);
}

.action-btn--view {
  background: rgba(59, 130, 246, 0.15);
  color: var(--accent);
}

.action-btn--view:hover {
  background: var(--accent);
  color: white;
}

@media (max-width: 768px) {
  .info-grid,
  .stats-grid {
    grid-template-columns: 1fr;
  }
}

/* Settings */
.settings-categories {
  display: flex;
  gap: 0.25rem;
  margin-bottom: 1rem;
  flex-wrap: wrap;
}

.settings-panel {
  display: grid;
  gap: 1rem;
}

.change-control {
  display: grid;
  gap: 1rem;
  margin-bottom: 1.25rem;
  padding: 1rem;
  border: 1px solid var(--border-color);
  border-radius: 12px;
  background: var(--bg-secondary);
}
.change-control--attention {
  border-color: var(--warning, #d97706);
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--warning, #d97706) 22%, transparent);
  scroll-margin: 5rem;
}
.change-control__header {
  display: flex;
  justify-content: space-between;
  gap: 1rem;
  align-items: flex-start;
}
.change-control__header h3 { margin: 0; }
.change-control__sub { margin: 0.25rem 0 0; color: var(--text-secondary); font-size: 0.85rem; }
.change-mode {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  padding: 0.25rem 0.6rem;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 600;
  white-space: nowrap;
}
.change-mode--prod { background: var(--danger-bg); color: var(--danger); border: 1px solid var(--danger); }
.change-mode--dev { background: var(--warning-bg); color: var(--warning); border: 1px solid var(--warning); }
.change-control__error { margin: 0; color: var(--danger); }
.change-warning {
  border: 1px solid var(--warning);
  border-left-width: 4px;
  border-radius: 8px;
  background: var(--warning-bg);
  padding: 0.75rem 0.9rem;
  color: var(--text-primary);
}
.change-warning strong { display: block; margin-bottom: 0.35rem; color: var(--warning); }
.change-warning p { margin: 0 0 0.45rem; color: var(--text-secondary); font-size: 0.85rem; }
.change-warning ul { margin: 0.25rem 0 0; padding-left: 1.25rem; color: var(--text-secondary); font-size: 0.82rem; line-height: 1.5; }
.change-fields { display: grid; grid-template-columns: minmax(0, 0.7fr) minmax(0, 1.3fr); gap: 0.75rem; }
.change-fields label { display: grid; gap: 0.3rem; color: var(--text-secondary); font-size: 0.82rem; }
.change-fields small { color: var(--text-muted); }
.change-fields input, .change-fields textarea, .cutover__fields input, .cutover__fields textarea {
  width: 100%;
  padding: 0.45rem 0.55rem;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  background: var(--bg-primary);
  color: var(--text-primary);
}
.change-summary { border: 1px solid var(--border-color); border-radius: 8px; padding: 0.65rem 0.8rem; background: var(--bg-primary); }
.change-summary h4 { margin: 0 0 0.4rem; font-size: 0.85rem; }
.change-summary ul { margin: 0; padding: 0; list-style: none; display: grid; gap: 0.35rem; }
.change-summary li { display: flex; flex-wrap: wrap; gap: 0.4rem; align-items: baseline; font-size: 0.8rem; }
.change-summary code { font-family: "JetBrains Mono", ui-monospace, monospace; color: var(--text-secondary); }
.change-summary__arrow { color: var(--text-muted); }
.change-summary__before { color: var(--text-muted); font-size: 0.75rem; }
.change-history summary { cursor: pointer; color: var(--accent-text); font-weight: 600; }
.change-history__note { color: var(--text-muted); font-size: 0.78rem; }
.change-status { display: inline-block; padding: 0.1rem 0.45rem; border-radius: 999px; font-size: 0.72rem; background: var(--bg-tertiary); color: var(--text-secondary); }
.change-status--applied { background: var(--success-bg); color: var(--success); }
.change-status--reverted { background: var(--warning-bg); color: var(--warning); }
.cutover { display: grid; gap: 0.75rem; border: 1px solid var(--danger); border-radius: 10px; padding: 0.9rem; background: var(--danger-bg); }
.cutover h3 { margin: 0; color: var(--danger); }
.cutover__warning strong { display: block; margin-bottom: 0.35rem; color: var(--danger); }
.cutover__warning ul { margin: 0; padding-left: 1.25rem; color: var(--text-secondary); font-size: 0.82rem; line-height: 1.55; }
.cutover__fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0.65rem; }
.cutover__fields label { display: grid; gap: 0.3rem; color: var(--text-secondary); font-size: 0.82rem; }
.cutover__check { display: flex; align-items: flex-start; gap: 0.5rem; color: var(--text-secondary); font-size: 0.82rem; }
.cutover__check input { margin-top: 0.2rem; }
.cutover__hint { margin: 0; color: var(--text-muted); font-size: 0.78rem; }
.cutover--locked { background: var(--bg-primary); border-color: var(--border-color); }
.cutover--locked strong { color: var(--success); }
.cutover--locked p { margin: 0; color: var(--text-secondary); font-size: 0.85rem; }

@media (max-width: 768px) {
  .change-control__header { flex-direction: column; }
  .change-fields, .cutover__fields { grid-template-columns: 1fr; }
}

.settings-form {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

/* RangeBox capacity policy */
.capacity-card {
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
  padding: 1rem;
  margin-bottom: 0.75rem;
  background: var(--bg-primary);
  border: 1px solid var(--bg-secondary);
  border-radius: 10px;
}

.capacity-card__header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
}

.capacity-card__title {
  margin: 0 0 0.3rem;
  font-size: 1rem;
  color: var(--text-primary);
}

.capacity-card__desc {
  margin: 0;
  max-width: 70ch;
  color: var(--text-secondary);
  line-height: 1.55;
}

.capacity-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 0.6rem;
}

.capacity-stat {
  display: flex;
  flex-direction: column;
  gap: 0.15rem;
  padding: 0.7rem 0.8rem;
  border-radius: 8px;
  background: var(--bg-secondary);
}

.capacity-stat span {
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--text-muted);
}

.capacity-stat strong {
  font-size: 1.4rem;
  color: var(--text-primary);
}

.capacity-stat small {
  color: var(--text-secondary);
}

.capacity-note {
  margin: 0;
  color: var(--text-secondary);
  line-height: 1.55;
}

.capacity-actions {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  flex-wrap: wrap;
}

.capacity-ticket-hint {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  flex-wrap: wrap;
  margin: 0;
  padding: 0.6rem 0.75rem;
  border: 1px solid var(--warning, #d97706);
  border-radius: 8px;
  background: color-mix(in srgb, var(--warning, #d97706) 10%, transparent);
  color: var(--text-primary);
  font-size: 0.85rem;
  line-height: 1.5;
}

.capacity-ticket-hint__action {
  padding: 0;
  border: 0;
  background: none;
  color: var(--accent, #2563eb);
  font: inherit;
  font-weight: 600;
  text-decoration: underline;
  cursor: pointer;
}

.capacity-ticket-hint__action:focus-visible {
  outline: 2px solid var(--accent, #2563eb);
  outline-offset: 2px;
}

.capacity-last {
  color: var(--text-muted);
  font-size: 0.8rem;
}

/* Custom achievements */
.custom-ach-create,
.custom-ach-row {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.6rem 0.75rem;
  background: var(--bg-primary);
  border: 1px solid var(--bg-secondary);
  border-radius: 6px;
  flex-wrap: wrap;
}

.custom-ach-create {
  border-style: dashed;
}

.custom-ach-row--inactive {
  opacity: 0.6;
}

.custom-ach-create__icon {
  width: 3rem;
  text-align: center;
  flex: 0 0 auto;
}

.custom-ach-create__desc {
  flex: 1 1 220px;
  min-width: 160px;
}

.custom-ach-create__threshold {
  width: 4.5rem;
  flex: 0 0 auto;
}

.custom-ach-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.setting-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 0.75rem 1rem;
  background: var(--bg-primary);
  border-radius: 6px;
  border: 1px solid var(--bg-secondary);
}

.settings-group__header {
  margin: 1.35rem 0 0.1rem;
  padding: 0 0.15rem 0.55rem;
  border-bottom: 1px solid var(--border-color);
}
.settings-group__header:first-of-type { margin-top: 0; }
.settings-group__title {
  margin: 0;
  font-size: 0.95rem;
  font-weight: 650;
  color: var(--text-primary);
}
.settings-group__desc {
  margin: 0.2rem 0 0;
  font-size: 0.78rem;
  line-height: 1.45;
  color: var(--text-muted);
}
.setting-row--browser {
  border-style: dashed;
}

@media (max-width: 768px) {
  .settings-group__header { margin-top: 1rem; }
}

.setting-info {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  min-width: 0;
}

.setting-key {
  font-size: 0.8125rem;
  font-weight: 500;
  color: var(--text-secondary);
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.setting-info-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 16px;
  height: 16px;
  font-size: 0.625rem;
  font-weight: 700;
  font-style: italic;
  color: var(--text-secondary);
  border: 1px solid var(--nav-label);
  border-radius: 50%;
  cursor: help;
  flex-shrink: 0;
  position: relative;
}

.setting-info-icon:hover,
.setting-info-icon:focus {
  color: var(--text-primary);
  border-color: var(--text-secondary);
}

.setting-tooltip {
  display: none;
  position: absolute;
  left: 50%;
  bottom: calc(100% + 8px);
  transform: translateX(-50%);
  background: var(--bg-secondary);
  color: var(--text-primary);
  font-size: 0.75rem;
  font-weight: 400;
  font-style: normal;
  line-height: 1.45;
  padding: 0.5rem 0.75rem;
  border-radius: 6px;
  border: 1px solid var(--border-color);
  white-space: normal;
  width: 260px;
  text-align: left;
  z-index: 100;
  box-shadow: 0 4px 12px rgba(0,0,0,0.4);
  pointer-events: none;
}

.setting-tooltip::after {
  content: '';
  position: absolute;
  top: 100%;
  left: 50%;
  transform: translateX(-50%);
  border: 6px solid transparent;
  border-top-color: #334155;
}

.setting-info-icon:hover .setting-tooltip,
.setting-info-icon:focus .setting-tooltip {
  display: block;
}

.setting-input-group {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.setting-unit {
  font-size: 0.75rem;
  color: var(--text-muted, #64748b);
  white-space: nowrap;
}

.settings-readonly {
  display: inline-flex;
  align-items: center;
  min-height: 1.9rem;
  padding: 0.2rem 0.6rem;
  border: 1px solid var(--border-color);
  border-radius: 999px;
  background: var(--bg-secondary);
  color: var(--text-secondary);
  font-size: 0.78rem;
  font-weight: 600;
  text-transform: lowercase;
}

.setting-control {
  flex-shrink: 0;
  min-width: 280px;
}

.setting-control .form-input--sm {
  width: 100%;
  min-width: 280px;
}

.color-input {
  width: 48px;
  height: 32px;
  border: 1px solid var(--nav-label);
  border-radius: 4px;
  background: transparent;
  cursor: pointer;
}

/* Curriculum */
.curriculum-list {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

/* Compose textarea */
.compose-textarea {
  font-family: 'Courier New', monospace;
  font-size: 0.8125rem;
  line-height: 1.5;
  tab-size: 2;
  resize: vertical;
}

.flag-reveal {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.flag-reveal__value {
  font-family: 'Courier New', monospace;
  font-size: 0.875rem;
  color: var(--success);
  background: rgba(34, 197, 94, 0.12);
  border: 1px solid rgba(34, 197, 94, 0.3);
  border-radius: 4px;
  padding: 0.35rem 0.6rem;
  user-select: all;
  word-break: break-all;
}

.flag-reveal__note {
  margin: 0.4rem 0 0;
  font-size: 0.8125rem;
  color: var(--warning);
}

.flag-reveal__note--error {
  color: var(--danger);
}

/* Extra button styles */
.btn--outline {
  background: transparent;
  color: var(--text-secondary);
  border: 1px solid var(--nav-label);
}

.btn--outline:hover {
  background: var(--hover-bg);
  color: var(--hover-text);
}

.btn--xs {
  padding: 0.25rem 0.5rem;
  font-size: 0.6875rem;
}

.system-health-overall {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.875rem 1.25rem;
  border-radius: 8px;
  margin-bottom: 1rem;
  font-weight: 600;
  font-size: 0.9375rem;
}

.system-health-overall--healthy {
  background: rgba(22, 101, 52, 0.15);
  border: 1px solid #166534;
  color: var(--success);
}

.system-health-overall--warning {
  background: rgba(133, 77, 14, 0.15);
  border: 1px solid #854d0e;
  color: var(--warning);
}

.system-health-overall--error {
  background: rgba(153, 27, 27, 0.15);
  border: 1px solid #991b1b;
  color: var(--danger);
}

.system-health-overall-icon {
  font-size: 1.25rem;
}

.system-health-overall-text {
  flex: 1;
}

.system-health-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 1rem;
}

.system-health-card {
  background: var(--bg-primary);
  border: 1px solid var(--bg-secondary);
  border-radius: 8px;
  padding: 1rem;
}

.system-health-card--healthy {
  border-color: #166534;
}

.system-health-card--warning {
  border-color: #854d0e;
}

.system-health-card--error,
.system-health-card--unreachable {
  border-color: #991b1b;
}

.system-health-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.75rem;
}

.system-health-name {
  font-weight: 600;
  color: var(--text-primary);
}

.system-health-details {
  font-size: 0.8125rem;
  color: var(--text-secondary);
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  overflow-wrap: break-word;
  word-break: break-word;
  min-width: 0;
}

.status-badge--healthy { color: var(--success); }
.status-badge--warning { color: var(--warning); }
.status-badge--error { color: var(--danger); }
.status-badge--unreachable { color: var(--danger); }
.status-badge--unknown { color: var(--text-muted); }
.status-badge--running { color: var(--success); }
.status-badge--exited { color: var(--danger); }

/* Security Audit */
.security-overall {
  padding: 0.75rem 1rem;
  border-radius: 0.5rem;
  margin-bottom: 1rem;
  font-size: 0.875rem;
}

.security-overall--ok {
  background: rgba(34, 197, 94, 0.1);
  border: 1px solid #166534;
  color: var(--success);
}

.security-overall--warning {
  background: rgba(245, 158, 11, 0.1);
  border: 1px solid #854d0e;
  color: var(--warning);
}

.security-overall--error {
  background: var(--danger-bg);
  border: 1px solid #991b1b;
  color: var(--danger);
}

/* Health Status Card (in stats grid) */
.stat-card--health {
  transition: border-color 0.3s ease;
}

.stat-card--health:hover {
  border-color: var(--accent) !important;
}

.stat-card--health-healthy {
  border-color: rgba(22, 101, 52, 0.4);
}

.stat-card--health-warning {
  border-color: #854d0e;
}

.stat-card--health-error {
  border-color: #991b1b;
}

.stat-card__icon--health {
  color: var(--text-muted);
}

.stat-card__icon--health-healthy {
  background: rgba(22, 101, 52, 0.15);
  color: var(--success);
}

.stat-card__icon--health-warning {
  background: rgba(133, 77, 14, 0.15);
  color: var(--warning);
}

.stat-card__icon--health-error {
  background: rgba(153, 27, 27, 0.15);
  color: var(--danger);
}

.health-card-indicators {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.health-card-row {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.health-card-label {
  font-size: 0.75rem;
  color: var(--text-secondary);
  font-weight: 500;
}

/* Health dots (shared) */
.health-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: inline-block;
  flex-shrink: 0;
}

.health-dot--green {
  background: var(--success);
  box-shadow: 0 0 4px rgba(74, 222, 128, 0.4);
}

.health-dot--amber {
  background: var(--warning);
  box-shadow: 0 0 4px rgba(251, 191, 36, 0.4);
  animation: pulse-amber 2s ease-in-out infinite;
}

.health-dot--red {
  background: var(--danger);
  box-shadow: 0 0 6px rgba(248, 113, 113, 0.5);
  animation: pulse-red 1.5s ease-in-out infinite;
}

@keyframes pulse-amber {
  0%, 100% { box-shadow: 0 0 4px rgba(251, 191, 36, 0.4); }
  50% { box-shadow: 0 0 8px rgba(251, 191, 36, 0.7); }
}

@keyframes pulse-red {
  0%, 100% { box-shadow: 0 0 6px rgba(248, 113, 113, 0.5); }
  50% { box-shadow: 0 0 12px rgba(248, 113, 113, 0.8); }
}

/* Compact inline health indicator (replaces big green banners when OK) */
.health-inline {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.375rem 0;
  margin-bottom: 0.75rem;
}

.health-inline__text {
  font-size: 0.8125rem;
  color: var(--text-muted);
  font-weight: 500;
}

.security-checks-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 0.75rem;
}

.security-check-card {
  background: var(--bg-secondary, #1e293b);
  border: 1px solid var(--border-color, #334155);
  border-radius: 0.5rem;
  padding: 1rem;
  border-left: 3px solid;
}

.security-check-card--ok {
  border-left-color: var(--success);
}

.security-check-card--warning {
  border-left-color: var(--warning);
}

.security-check-card--error {
  border-left-color: var(--danger);
}

.security-check-card--info {
  border-left-color: var(--accent);
}

.security-check-header {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.5rem;
}

.security-check-icon {
  font-size: 1rem;
  width: 1.25rem;
  text-align: center;
}

.security-check-card--ok .security-check-icon { color: var(--success); }
.security-check-card--warning .security-check-icon { color: var(--warning); }
.security-check-card--error .security-check-icon { color: var(--danger); }
.security-check-card--info .security-check-icon { color: var(--accent-text); }

.security-check-name {
  font-weight: 600;
  color: var(--text-primary);
  font-size: 0.875rem;
}

.security-check-detail {
  font-size: 0.8125rem;
  color: var(--text-secondary);
  line-height: 1.4;
}

.security-check-commands {
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
  margin-top: 0.6rem;
}

.security-check-commands code {
  display: block;
  padding: 0.4rem 0.55rem;
  border: 1px solid var(--border-color, #334155);
  border-radius: 0.35rem;
  background: var(--bg-primary, #0f172a);
  color: var(--text-primary);
  font-size: 0.75rem;
  line-height: 1.35;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.security-check-action {
  margin-top: 0.6rem;
}

.security-note {
  margin-top: 1rem;
  font-size: 0.8125rem;
  color: var(--text-muted);
}

.security-note code {
  background: var(--bg-tertiary, #334155);
  padding: 0.15rem 0.4rem;
  border-radius: 0.25rem;
  font-family: monospace;
  color: var(--text-primary);
}

/* Disk usage bar */
.disk-bar-container {
  width: 100%;
  height: 8px;
  background: var(--bg-tertiary, #1e293b);
  border-radius: 4px;
  margin-top: 0.5rem;
  overflow: hidden;
}

.disk-bar {
  height: 100%;
  border-radius: 4px;
  transition: width 0.6s ease;
}

.disk-bar--healthy { background: var(--success); }
.disk-bar--warning { background: var(--warning); }
.disk-bar--critical { background: var(--danger); }

/* Backup actions */
.backup-actions {
  display: flex;
  gap: 0.4rem;
  justify-content: flex-end;
  flex-wrap: wrap;
}

/* User import/export */
.user-transfer-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 1rem;
  align-items: start;
}

.user-transfer-card {
  display: flex;
  flex-direction: column;
  gap: 0.6rem;
  padding: 0.9rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-secondary);
}

.user-transfer-card .section-title {
  margin: 0;
}

.user-import-result {
  margin-top: 0.35rem;
  padding: 0.6rem 0.75rem;
  border-radius: 6px;
  background: var(--bg-tertiary);
  font-size: 0.8125rem;
  line-height: 1.5;
}

.user-import-result ul {
  margin: 0.4rem 0 0;
  padding-left: 1.1rem;
  color: var(--text-muted);
}

.user-import-result li {
  margin-bottom: 0.2rem;
}

.file-name {
  margin: 0;
  word-break: break-all;
  font-size: 0.75rem;
}

.btn--xs {
  font-size: 0.7rem;
  padding: 0.25rem 0.5rem;
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
}

.btn--warning {
  background: rgba(251, 191, 36, 0.15);
  color: var(--warning);
  border: 1px solid rgba(251, 191, 36, 0.3);
}

.btn--warning:hover {
  background: rgba(251, 191, 36, 0.25);
  border-color: var(--warning);
}

.integrity-summary {
  display: flex;
  gap: 0.75rem;
  align-items: flex-start;
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-left: 3px solid var(--accent);
  border-radius: 0.5rem;
  padding: 1rem;
  margin-bottom: 1rem;
}

.integrity-summary--ok {
  border-left-color: var(--success);
  background: var(--success-bg);
}

.integrity-summary--warning {
  border-left-color: var(--warning);
  background: var(--warning-bg);
}

.integrity-summary--error {
  border-left-color: var(--danger);
  background: var(--danger-bg);
}

.integrity-summary__icon {
  font-size: 1rem;
  line-height: 1.4;
  width: 1.25rem;
  text-align: center;
  flex-shrink: 0;
}

.integrity-summary--ok .integrity-summary__icon { color: var(--success); }
.integrity-summary--warning .integrity-summary__icon { color: var(--warning); }
.integrity-summary--error .integrity-summary__icon { color: var(--danger); }

.integrity-summary__title {
  display: block;
  font-size: 0.9rem;
  color: var(--text-primary);
  margin-bottom: 0.2rem;
}

.integrity-summary__text {
  margin: 0;
  font-size: 0.8125rem;
  line-height: 1.5;
  color: var(--text-secondary);
}

.integrity-metrics {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 0.75rem;
  margin-bottom: 1.25rem;
}

.integrity-metric {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 0.5rem;
  padding: 0.9rem 1rem;
  min-width: 0;
}

.integrity-metric__label {
  font-size: 0.7rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--text-muted);
}

.integrity-metric__value {
  font-size: 1.15rem;
  font-weight: 700;
  color: var(--text-primary);
  overflow-wrap: anywhere;
}

.integrity-metric__hint {
  font-size: 0.72rem;
  color: var(--text-muted);
}

.integrity-subtitle {
  font-size: 0.95rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 0.35rem;
}

.integrity-unattributed {
  margin-bottom: 1.25rem;
}

.integrity-table-wrap {
  overflow-x: auto;
  border: 1px solid var(--border-color);
  border-radius: 0.5rem;
}

.integrity-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.8125rem;
}

.integrity-table th,
.integrity-table td {
  text-align: left;
  padding: 0.5rem 0.75rem;
  border-bottom: 1px solid var(--border-color);
  color: var(--text-secondary);
}

.integrity-table th {
  font-size: 0.7rem;
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--text-muted);
  background: var(--bg-primary);
}

.integrity-table tbody tr:last-child td {
  border-bottom: none;
}

.integrity-table__mono {
  font-family: "JetBrains Mono", ui-monospace, monospace;
  overflow-wrap: anywhere;
}

.integrity-authority {
  margin: 0 0 1rem;
  padding: 0.85rem 1rem;
  border: 1px solid var(--border-color);
  border-left: 3px solid var(--accent);
  border-radius: 0.5rem;
  background: var(--bg-secondary);
  font-size: 0.8125rem;
  color: var(--text-secondary);
}

.integrity-authority strong {
  display: block;
  margin-bottom: 0.2rem;
  color: var(--text-primary);
}

.integrity-authority p {
  margin: 0;
  line-height: 1.55;
}

.integrity-review-cell {
  min-width: 260px;
  vertical-align: top;
}

.integrity-badge {
  display: inline-block;
  padding: 0.15rem 0.45rem;
  border-radius: 999px;
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
}

.integrity-badge--expected {
  border: 1px solid color-mix(in srgb, var(--success) 40%, transparent);
  background: var(--success-bg);
  color: var(--success);
}

.integrity-badge--investigated {
  border: 1px solid color-mix(in srgb, var(--accent) 40%, transparent);
  background: var(--accent-bg);
  color: var(--accent);
}

.integrity-badge--escalated {
  border: 1px solid color-mix(in srgb, var(--danger) 45%, transparent);
  background: var(--danger-bg);
  color: var(--danger);
}

.integrity-review-meta {
  margin-top: 0.35rem;
  font-size: 0.72rem;
  color: var(--text-secondary);
  line-height: 1.45;
}

.integrity-review-note {
  margin: 0.35rem 0 0;
  font-size: 0.78rem;
  line-height: 1.5;
  color: var(--text-primary);
  overflow-wrap: anywhere;
}

.integrity-review-form {
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
  min-width: 240px;
}

.integrity-review-form label {
  font-size: 0.7rem;
  font-weight: 600;
  color: var(--text-muted);
}

.integrity-review-form .form-input {
  width: 100%;
}

.integrity-confirm {
  display: flex;
  align-items: flex-start;
  gap: 0.4rem;
  font-size: 0.72rem !important;
  font-weight: 400 !important;
  line-height: 1.4;
  color: var(--text-secondary) !important;
}

.integrity-confirm input {
  margin-top: 0.15rem;
  accent-color: var(--accent);
}

.integrity-schedule {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 0.5rem;
  padding: 1rem;
  margin-bottom: 0.75rem;
}

.integrity-schedule__list {
  margin: 0.25rem 0 0.5rem;
  padding-left: 1.15rem;
  color: var(--text-secondary);
  font-size: 0.8125rem;
  line-height: 1.6;
}

.integrity-schedule__list strong {
  color: var(--text-primary);
}

.integrity-note {
  margin: 0;
  font-size: 0.78rem;
  line-height: 1.5;
  color: var(--text-muted);
}

@media (max-width: 640px) {
  .integrity-metrics {
    grid-template-columns: 1fr;
  }
}

.section-desc {
  font-size: 0.8125rem;
  color: var(--text-muted);
  margin-bottom: 1.25rem;
  line-height: 1.5;
}

.export-label-preview {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  padding: 0.9rem 1rem;
  border: 1px solid var(--border-color);
  border-left: 3px solid var(--accent);
  border-radius: 8px;
  background: var(--bg-secondary);
  margin-bottom: 0.75rem;
}

.export-label-preview__eyebrow {
  font-size: 0.66rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--text-muted);
}

.export-label-preview strong {
  font-size: 0.95rem;
}

.export-label-preview p {
  margin: 0.2rem 0 0;
  color: var(--text-secondary);
  font-size: 0.8rem;
  line-height: 1.45;
}

.section-divider {
  border: none;
  border-top: 1px solid var(--border-color, #1e293b);
  margin: 1.75rem 0;
  position: relative;
}

.section-divider::after {
  content: '';
  display: block;
  width: 48px;
  height: 3px;
  background: var(--accent, #38bdf8);
  border-radius: 2px;
  margin: -2px auto 0;
}

/* Restore overlay */
.restore-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.75);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.restore-overlay-content {
  text-align: center;
  color: var(--text-primary, #e2e8f0);
  background: var(--bg-secondary, #1e293b);
  padding: 2.5rem 3rem;
  border-radius: 12px;
  border: 1px solid var(--border-color, #334155);
}

.restore-overlay-content p {
  margin-top: 1rem;
  font-size: 1rem;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 3px solid var(--border-color, #334155);
  border-top-color: var(--accent, #38bdf8);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
  margin: 0 auto;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Backup Heatmap */
.backup-heatmap-card {
  background: var(--bg-tertiary, #0f172a);
  border: 1px solid var(--border-color, #1e293b);
  border-radius: 8px;
  padding: 1rem 1.25rem;
  margin-bottom: 1.25rem;
}

.backup-heatmap-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.75rem;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.backup-heatmap-title {
  font-size: 0.8125rem;
  color: var(--text-secondary, #94a3b8);
}

.backup-heatmap-legend {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 0.6875rem;
}

.heatmap-swatch {
  width: 10px;
  height: 10px;
  border-radius: 2px;
}

.heatmap-swatch--green { background: #39d353; }
.heatmap-swatch--yellow { background: #d4a017; }
.heatmap-swatch--split {
  background: linear-gradient(135deg, #39d353 45%, #d4a017 55%);
}

.backup-heatmap-scroll {
  overflow-x: auto;
  overflow-y: visible;
  padding-bottom: 4px;
}

.backup-heatmap-grid {
  display: inline-flex;
  gap: 4px;
  min-width: min-content;
}

.heatmap-day-labels {
  display: flex;
  flex-direction: column;
  gap: 3px;
  padding-top: 22px;
  flex-shrink: 0;
}

.heatmap-day-labels span {
  height: 11px;
  font-size: 0.5625rem;
  line-height: 11px;
  color: var(--text-muted, #64748b);
  text-align: right;
  padding-right: 6px;
  min-width: 26px;
}

.heatmap-columns {
  min-width: 0;
}

.heatmap-month-labels {
  display: grid;
  grid-auto-columns: 14px;
  grid-auto-flow: column;
  height: 18px;
  margin-bottom: 3px;
  font-size: 0.625rem;
  color: var(--text-muted, #64748b);
  white-space: nowrap;
  overflow: visible;
}

.heatmap-cells {
  display: flex;
  gap: 3px;
}

.heatmap-week {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.heatmap-cell {
  width: 11px;
  height: 11px;
  border-radius: 2px;
  cursor: default;
}

.heatmap-cell--empty {
  visibility: hidden;
}

.heatmap-cell--none { background: #161b22; }
.heatmap-cell--green { background: #39d353; }
.heatmap-cell--yellow { background: #d4a017; }
.heatmap-cell--split {
  background: linear-gradient(135deg, #39d353 45%, #d4a017 55%);
}

.heatmap-cell:not(.heatmap-cell--empty):not(.heatmap-cell--none):hover {
  outline: 1px solid rgba(255,255,255,0.5);
  outline-offset: -1px;
}

/* â”€â”€ Diagnostics Terminal â”€â”€ */
.vm-terminals-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(420px, 1fr));
  gap: 0.75rem;
}
.vm-terminal-panel {
  min-width: 0;
}
.vm-terminal-body {
  max-height: 250px;
}
.vm-terminal-close {
  background: none;
  border: none;
  color: var(--text-muted);
  font-size: 1.1rem;
  cursor: pointer;
  padding: 0 0.3rem;
  margin-left: 0.5rem;
  line-height: 1;
}
.vm-terminal-close:hover {
  color: var(--danger);
}
.diagnostics-terminal {
  border: 1px solid var(--border-color);
  border-radius: 0.5rem;
  overflow: hidden;
  background: var(--bg-primary);
}

.diagnostics-terminal-header {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 0.75rem;
  background: var(--bg-primary);
  border-bottom: 1px solid #1e293b;
  font-family: 'JetBrains Mono', 'Fira Code', 'Consolas', monospace;
  font-size: 0.7rem;
  color: var(--text-secondary);
}

.diagnostics-terminal-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #475569;
  flex-shrink: 0;
}

.diagnostics-terminal-dot--active {
  background: #6aaa64;
  box-shadow: 0 0 6px rgba(106, 170, 100, 0.6);
}

.diagnostics-terminal-label {
  font-weight: 600;
  color: var(--text-primary);
}

/* Tester progress bar */
.tester-progress-text {
  color: var(--text-secondary);
  font-size: 0.65rem;
  margin-left: 0.5rem;
}
.tester-progress-bar {
  width: 120px;
  height: 6px;
  background: var(--bg-secondary);
  border-radius: 3px;
  overflow: hidden;
  flex-shrink: 0;
}
.tester-progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #22c55e, #4ade80);
  border-radius: 3px;
  transition: width 0.4s ease;
}
.tester-progress-pct {
  color: var(--success);
  font-weight: 600;
  font-size: 0.65rem;
  min-width: 32px;
}
.diagnostics-terminal-time {
  margin-left: auto;
  color: var(--text-muted);
}

.diagnostics-terminal-body {
  padding: 0.75rem;
  max-height: 500px;
  overflow-y: auto;
  font-family: 'JetBrains Mono', 'Fira Code', 'Consolas', monospace;
  font-size: 0.75rem;
  line-height: 1.6;
}

.diagnostics-terminal-body::-webkit-scrollbar {
  width: 6px;
}
.diagnostics-terminal-body::-webkit-scrollbar-track {
  background: var(--bg-primary);
}
.diagnostics-terminal-body::-webkit-scrollbar-thumb {
  background: var(--bg-tertiary);
  border-radius: 3px;
}

.diagnostics-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
  padding: 3rem 1rem;
  color: var(--text-muted);
  text-align: center;
}

.diagnostics-empty p {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  font-size: 0.85rem;
  margin: 0;
}

.diagnostics-section-header {
  color: var(--accent-text);
  padding: 0.5rem 0 0.25rem 0;
  font-weight: 600;
  letter-spacing: 0.5px;
}

.diagnostics-line {
  display: flex;
  gap: 0.75rem;
  padding: 1px 0;
  white-space: nowrap;
}

.diagnostics-line-time {
  color: var(--text-muted);
  flex-shrink: 0;
}

.diagnostics-line-level {
  flex-shrink: 0;
  font-weight: 700;
  min-width: 48px;
}

.diagnostics-level--ok { color: #6aaa64; }
.diagnostics-level--info { color: var(--accent-text); }
.diagnostics-level--warning { color: #e8a735; }
.diagnostics-level--error { color: #d9534f; }

.diagnostics-line-msg {
  color: #cbd5e1;
  white-space: pre-wrap;
  word-break: break-word;
}

.diagnostics-cursor {
  color: #6aaa64;
  font-weight: 700;
  animation: diagnostics-blink 1s step-end infinite;
}

@keyframes diagnostics-blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
}

/* â”€â”€ Exercise Tester â”€â”€ */
.tester-controls {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.tester-filters {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.tester-filter-row {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.tester-track-select,
.tester-category-select,
.tester-status-select {
  width: 160px;
  flex-shrink: 0;
}

.tester-search {
  flex: 1;
  max-width: 300px;
  padding: 0.5rem 0.75rem !important;
  font-size: 0.8125rem !important;
}

.tester-selection-count {
  font-size: 0.75rem;
  color: var(--text-muted);
  white-space: nowrap;
  margin-left: 0.25rem;
}

/* Results summary bar */
.tester-results-summary {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 0.5rem 0.75rem;
  margin-bottom: 0.375rem;
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 6px;
  font-size: 0.75rem;
  color: var(--text-secondary);
}
.tester-summary-item {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  font-weight: 500;
}
.tester-summary-item--ok { color: var(--success); }
.tester-summary-item--warning { color: var(--warning); }
.tester-summary-item--error { color: var(--danger); }
.tester-summary-item--total {
  margin-left: auto;
  color: var(--text-muted);
  font-weight: 400;
}

.tester-lab-picker {
  max-height: 300px;
  overflow-y: auto;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  background: var(--bg-primary);
}

.tester-lab-picker::-webkit-scrollbar {
  width: 6px;
}
.tester-lab-picker::-webkit-scrollbar-track {
  background: var(--bg-primary);
}
.tester-lab-picker::-webkit-scrollbar-thumb {
  background: var(--bg-tertiary);
  border-radius: 3px;
}

.tester-week-divider {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.375rem 0.625rem;
  font-size: 0.7rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--accent-blue, #60a5fa);
  background: rgba(96, 165, 250, 0.08);
  border-bottom: 1px solid rgba(96, 165, 250, 0.2);
}

.tester-week-divider::before,
.tester-week-divider::after {
  content: '';
  flex: 1;
  height: 1px;
  background: rgba(96, 165, 250, 0.25);
}

.tester-course-select {
  min-width: 160px;
}

.tester-lab-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.375rem 0.625rem;
  cursor: pointer;
  font-size: 0.8125rem;
  color: var(--text-secondary);
  border-bottom: 1px solid rgba(51, 65, 85, 0.4);
  transition: background 0.15s ease;
}

.tester-lab-item:last-child {
  border-bottom: none;
}

.tester-lab-item:hover {
  background: var(--hover-bg);
}

.tester-lab-item--selected {
  background: rgba(59, 130, 246, 0.08);
  color: var(--text-primary);
}

.tester-lab-item--ok {
  border-left: 3px solid #22c55e;
}
.tester-lab-item--warning {
  border-left: 3px solid #f59e0b;
}
.tester-lab-item--error {
  border-left: 3px solid #ef4444;
}
.tester-lab-item--cancelled {
  border-left: 3px solid #6b7280;
}

.tester-lab-checkbox {
  accent-color: var(--accent);
  flex-shrink: 0;
  width: 14px;
  height: 14px;
}

/* Status dot indicator */
.tester-status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}
.tester-status-dot--ok {
  background: var(--success);
  box-shadow: 0 0 4px rgba(34, 197, 94, 0.5);
}
.tester-status-dot--warning {
  background: var(--warning);
  box-shadow: 0 0 4px rgba(245, 158, 11, 0.5);
}
.tester-status-dot--error {
  background: var(--danger);
  box-shadow: 0 0 4px rgba(239, 68, 68, 0.5);
}
.tester-status-dot--cancelled {
  background: var(--text-muted);
  box-shadow: 0 0 4px rgba(107, 114, 128, 0.3);
}

.tester-lab-name {
  flex: 1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.tester-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-family: inherit;
  line-height: 1;
  width: 18px;
  height: 18px;
  border-radius: 3px;
  font-size: 0.625rem;
  font-weight: 700;
  flex-shrink: 0;
  line-height: 1;
}

.tester-badge--test {
  background: rgba(34, 197, 94, 0.15);
  color: var(--success);
  border: 1px solid rgba(34, 197, 94, 0.3);
}

.tester-badge--flag {
  background: rgba(59, 130, 246, 0.15);
  color: var(--accent-text);
  border: 1px solid rgba(59, 130, 246, 0.3);
}

.tester-badge--report {
  width: auto;
  padding: 0 0.375rem;
  cursor: pointer;
  transition: background 0.15s ease, border-color 0.15s ease;
  background: rgba(100, 116, 139, 0.15);
  color: var(--text-secondary);
  border: 1px solid rgba(100, 116, 139, 0.3);
}
.tester-badge--report:hover {
  filter: brightness(1.2);
}
.tester-badge--report-ok {
  background: rgba(34, 197, 94, 0.15);
  color: var(--success);
  border-color: rgba(34, 197, 94, 0.4);
}
.tester-badge--report-ok:hover {
  background: rgba(34, 197, 94, 0.25);
}
.tester-badge--report-warning {
  background: rgba(245, 158, 11, 0.15);
  color: var(--warning);
  border-color: rgba(245, 158, 11, 0.4);
}
.tester-badge--report-warning:hover {
  background: rgba(245, 158, 11, 0.25);
}
.tester-badge--report-error {
  background: rgba(239, 68, 68, 0.15);
  color: var(--danger);
  border-color: rgba(239, 68, 68, 0.4);
}
.tester-badge--report-error:hover {
  background: rgba(239, 68, 68, 0.25);
}
.tester-badge--report-cancelled {
  background: rgba(107, 114, 128, 0.15);
  color: #9ca3af;
  border-color: rgba(107, 114, 128, 0.4);
}

.tester-lab-track {
  font-size: 0.6875rem;
  color: var(--text-muted);
  background: var(--bg-tertiary);
  padding: 0.125rem 0.375rem;
  border-radius: 3px;
  flex-shrink: 0;
  text-transform: capitalize;
}

.tester-lab-empty {
  padding: 1.5rem;
  text-align: center;
  color: var(--text-muted);
  font-size: 0.8125rem;
}

.tester-actions {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

/* Module Cards */
.module-card {
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 10px;
  overflow: hidden;
  transition: border-color 0.25s;
  margin-bottom: 1rem;
}

.module-card--enabled {
  border-color: var(--success);
}

.module-card__header {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1.25rem 1.5rem;
}

.module-card__icon {
  flex-shrink: 0;
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg-tertiary);
  color: var(--text-secondary);
}

.module-card--enabled .module-card__icon {
  background: var(--success-bg);
  color: var(--success);
}

.module-card__icon svg {
  width: 22px;
  height: 22px;
}

.module-card__info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 0.15rem;
}

.module-card__name {
  font-size: 0.9375rem;
  font-weight: 600;
  color: var(--text-primary);
}

.module-card__desc {
  font-size: 0.8125rem;
  color: var(--text-muted);
}

.module-card__toggle {
  flex-shrink: 0;
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  padding: 0.5rem 1.125rem;
  border-radius: 6px;
  font-size: 0.8125rem;
  font-weight: 600;
  border: 1px solid;
  cursor: pointer;
  min-width: 90px;
  justify-content: center;
  transition: all 0.2s;
}

.module-card__toggle--on {
  background: var(--success-bg);
  color: var(--success);
  border-color: var(--success);
}

.module-card__toggle--off {
  background: rgba(100, 116, 139, 0.12);
  color: var(--text-secondary);
  border-color: var(--nav-label);
}

.module-card__actions {
  display: flex;
  align-items: center;
  gap: 0.625rem;
  flex-shrink: 0;
}

.module-card__toggle:hover:not(:disabled) {
  filter: brightness(1.15);
}

.module-card__toggle:disabled {
  opacity: 0.65;
  cursor: not-allowed;
}

.module-card__save {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  padding: 0.5rem 1.125rem;
  border-radius: 6px;
  font-size: 0.8125rem;
  font-weight: 600;
  border: none;
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.2s;
  background: var(--accent);
  color: #fff;
}

.module-card__save:hover:not(:disabled) {
  background: var(--accent);
}

.module-card__save:disabled {
  opacity: 0.65;
  cursor: not-allowed;
}

.module-toggle-spinner {
  display: inline-block;
  width: 12px;
  height: 12px;
  border: 2px solid currentColor;
  border-right-color: transparent;
  border-radius: 50%;
  animation: module-spin 0.6s linear infinite;
}

@keyframes module-spin {
  to { transform: rotate(360deg); }
}

/* Module Log (terminal-style) */
.module-card__log {
  border-top: 1px solid var(--border-color);
  background: #0c0c0c;
}

.module-log-header {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 1rem;
  border-bottom: 1px solid #1e293b;
}

.module-log-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--success);
}

.module-log-dot--active {
  animation: module-dot-pulse 1s ease-in-out infinite;
}

@keyframes module-dot-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.3; }
}

.module-log-label {
  font-family: 'JetBrains Mono', 'Fira Code', monospace;
  font-size: 0.6875rem;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

.module-log-body {
  padding: 0.625rem 1rem;
  max-height: 180px;
  overflow-y: auto;
}

.module-log-line {
  font-family: 'JetBrains Mono', 'Fira Code', monospace;
  font-size: 0.8125rem;
  line-height: 1.7;
  display: flex;
  gap: 0.75rem;
}

.module-log-time {
  color: var(--text-muted);
  flex-shrink: 0;
}

.module-log-line--info .module-log-msg { color: var(--text-secondary); }
.module-log-line--success .module-log-msg { color: var(--success); }
.module-log-line--warn .module-log-msg { color: var(--warning); }
.module-log-line--error .module-log-msg { color: var(--danger); }

.resource-summary {
  background: rgba(30, 41, 59, 0.5);
  border: 1px solid rgba(71, 85, 105, 0.3);
  border-radius: 0.5rem;
  padding: 0.75rem 1rem;
  margin-top: 0.75rem;
}
.resource-summary__row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.5rem;
}
.resource-summary__item {
  display: flex;
  align-items: center;
  gap: 0.6rem;
}
.resource-summary__label {
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--text-muted);
  min-width: 70px;
}
.resource-summary__bar-wrap {
  flex: 1;
  height: 8px;
  background: rgba(51, 65, 85, 0.6);
  border-radius: 4px;
  overflow: hidden;
  position: relative;
}
.resource-summary__bar {
  height: 100%;
  border-radius: 4px;
  transition: width 0.4s ease;
}
.resource-summary__bar--ok { background: var(--success); }
.resource-summary__bar--mid { background: #facc15; }
.resource-summary__bar--warn { background: var(--danger); }
.resource-summary__values {
  font-size: 0.7rem;
  color: var(--text-muted);
  white-space: nowrap;
  min-width: 140px;
}
.resource-summary__load {
  color: rgba(148, 163, 184, 0.6);
}
.resource-summary__legend {
  display: flex;
  gap: 1rem;
  margin-top: 0.5rem;
}
.resource-summary__legend-item {
  display: flex;
  align-items: center;
  gap: 0.35rem;
  font-size: 0.65rem;
  color: var(--text-muted);
}
.resource-summary__dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: inline-block;
}
.resource-summary__dot--running { background: var(--success); }
.resource-summary__dot--defined { background: rgba(148, 163, 184, 0.35); }
.resource-summary__warning {
  margin: 0.5rem 0 0;
  font-size: 0.75rem;
  color: var(--danger);
  line-height: 1.4;
}
.resource-summary__warning--mild {
  color: var(--warning);
}

/* Provision step indicators */
.provision-steps {
  display: flex;
  gap: 0.25rem;
}

.provision-step {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.6rem;
  font-weight: 700;
  border: 1.5px solid #475569;
  color: var(--text-muted);
  background: transparent;
  transition: all 0.3s ease;
}

.provision-step--done {
  background: rgba(34, 197, 94, 0.2);
  border-color: var(--success);
  color: var(--success);
}

.provision-step--active {
  background: rgba(59, 130, 246, 0.2);
  border-color: var(--accent-text);
  color: var(--accent-text);
  animation: provision-pulse 1.5s ease-in-out infinite;
}

.provision-step--pending {
  opacity: 0.4;
}

@keyframes provision-pulse {
  0%, 100% { box-shadow: 0 0 0 0 rgba(59, 130, 246, 0.3); }
  50% { box-shadow: 0 0 0 4px rgba(59, 130, 246, 0); }
}

/* â”€â”€ VM Definition Slide Panel â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ */

.vm-def-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  z-index: 1000;
  display: flex;
  justify-content: flex-end;
}

.vm-def-panel {
  width: 480px;
  max-width: 90vw;
  background: var(--card-bg, #1e293b);
  border-left: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  height: 100vh;
  box-shadow: -8px 0 30px rgba(0, 0, 0, 0.3);
}

.vm-def-panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.25rem 1.5rem;
  border-bottom: 1px solid var(--border-color);
  flex-shrink: 0;
}

.vm-def-panel-header h3 {
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--text-primary, #e2e8f0);
  margin: 0;
}

.vm-def-close-btn {
  background: none;
  border: none;
  color: var(--text-muted, #64748b);
  cursor: pointer;
  padding: 0.25rem;
  border-radius: 0.25rem;
  transition: color 0.2s;
}

.vm-def-close-btn:hover {
  color: var(--text-primary, #e2e8f0);
}

.vm-def-panel-body {
  flex: 1;
  overflow-y: auto;
  padding: 1.25rem 1.5rem;
}

.vm-def-panel-footer {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 0.5rem;
  padding: 1rem 1.5rem;
  border-top: 1px solid var(--border-color);
  flex-shrink: 0;
}

.vm-def-section-title {
  font-size: 0.75rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--text-muted, #64748b);
  margin: 1.25rem 0 0.75rem;
  padding-bottom: 0.35rem;
  border-bottom: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  gap: 0.4rem;
}

.vm-type-toggle {
  display: flex;
  gap: 0;
  border: 1px solid var(--border-color);
  border-radius: 0.5rem;
  overflow: hidden;
}

.vm-type-toggle button {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.4rem;
  padding: 0.5rem 1rem;
  background: transparent;
  border: none;
  color: var(--text-muted, #64748b);
  font-size: 0.8rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.vm-type-toggle button:first-child {
  border-right: 1px solid var(--border-color);
}

.vm-type-toggle button.active {
  background: rgba(59, 130, 246, 0.15);
  color: var(--accent-text);
}

.vm-type-toggle button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.vm-def-edit-btn {
  background: none;
  border: 1px solid transparent;
  color: var(--text-muted, #64748b);
  cursor: pointer;
  padding: 0.3rem;
  border-radius: 0.25rem;
  transition: all 0.2s;
  display: flex;
  align-items: center;
}

.vm-def-edit-btn:hover {
  color: var(--accent-text);
  border-color: rgba(59, 130, 246, 0.3);
  background: rgba(59, 130, 246, 0.1);
}

.vm-def-type-label {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.85rem;
  font-weight: 600;
  color: var(--text-muted, #94a3b8);
  padding: 0.5rem 0;
}

.vm-def-active-banner {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.6rem 0.75rem;
  margin-bottom: 0.75rem;
  font-size: 0.75rem;
  color: var(--accent-text);
  background: rgba(59, 130, 246, 0.1);
  border: 1px solid rgba(59, 130, 246, 0.2);
  border-radius: 0.5rem;
}

.vm-def-edit-warning {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.6rem 0.75rem;
  margin-top: 1rem;
  font-size: 0.75rem;
  color: var(--warning);
  background: rgba(234, 179, 8, 0.1);
  border: 1px solid rgba(234, 179, 8, 0.2);
  border-radius: 0.5rem;
}

.form-hint {
  font-size: 0.65rem;
  color: var(--text-muted, #64748b);
  font-weight: 400;
}

.upload-preview {
  padding: 0.45rem 0.6rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-primary);
  color: var(--text-secondary);
  font-size: 0.78rem;
}

.import-toggle {
  display: flex;
  align-items: flex-start;
  gap: 0.5rem;
  color: var(--text-secondary);
  font-size: 0.78rem;
  line-height: 1.45;
}

.import-toggle input {
  margin-top: 0.15rem;
  accent-color: var(--accent);
}

.import-result {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  padding: 0.75rem;
  border: 1px solid color-mix(in srgb, var(--success, #10b981) 35%, var(--border-color));
  border-radius: 10px;
  background: var(--bg-primary);
}

.import-result__flag {
  margin: 0;
  color: var(--text-primary);
  font-size: 0.8rem;
  overflow-wrap: anywhere;
}

.import-result__flag code {
  padding: 0.1rem 0.3rem;
  border-radius: 4px;
  background: var(--bg-tertiary, rgba(148, 163, 184, 0.15));
}

.import-result__hint {
  display: block;
  margin-top: 0.25rem;
  color: var(--text-muted);
  font-size: 0.68rem;
}

.import-result__warnings {
  color: var(--text-secondary);
  font-size: 0.75rem;
}

.import-result__warnings ul {
  margin: 0.3rem 0 0;
  padding-left: 1.1rem;
}

.import-result__files {
  margin: 0;
  color: var(--text-muted);
  font-size: 0.7rem;
}

.form-row {
  display: flex;
  gap: 0.75rem;
}

.form-row .form-group {
  flex: 1;
}

/* Slide-right transition */
.slide-right-enter-active,
.slide-right-leave-active {
  transition: opacity 0.25s ease;
}

.slide-right-enter-active .vm-def-panel,
.slide-right-leave-active .vm-def-panel {
  transition: transform 0.3s cubic-bezier(0.16, 1, 0.3, 1);
}

.slide-right-enter-from {
  opacity: 0;
}

.slide-right-enter-from .vm-def-panel {
  transform: translateX(100%);
}

.slide-right-leave-to {
  opacity: 0;
}

.slide-right-leave-to .vm-def-panel {
  transform: translateX(100%);
}

/* Disk Management Modal */
.disk-loading {
  text-align: center;
  padding: 2rem;
  color: var(--text-muted);
}

.disk-usage-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.75rem;
  margin-top: 0.5rem;
}

.disk-card {
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 0.5rem;
  padding: 0.75rem 1rem;
}

.disk-card__label {
  font-size: 0.75rem;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-bottom: 0.25rem;
}

.disk-card__value {
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--text-primary);
}

.disk-card__detail {
  font-size: 0.75rem;
  color: var(--text-secondary);
  margin-top: 0.25rem;
}

.disk-action-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  padding: 0.75rem 1rem;
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 0.5rem;
}

.disk-action-row strong {
  font-size: 0.875rem;
  color: var(--text-primary);
}

.disk-action-desc {
  font-size: 0.75rem;
  color: var(--text-secondary);
  margin-top: 0.125rem;
}

/* Live build status: a long background build must never read as hung. */
.build-status { margin-top: 0.8rem; padding: 0.6rem 0.7rem; border-radius: 8px;
  background: rgba(245,165,36,.06); border: 1px solid rgba(245,165,36,.22); }
.build-status__row { display: flex; align-items: center; gap: 0.5rem; font-size: 0.8rem; }
.build-status__dot { width: 8px; height: 8px; border-radius: 50%; background: #f5a524; flex: none;
  animation: bs-pulse 1.4s ease-in-out infinite; }
@keyframes bs-pulse { 0%,100% { opacity: 1; transform: scale(1); } 50% { opacity: .35; transform: scale(.72); } }
.build-status__phase { font-weight: 600; color: var(--text, #e5e7eb); }
.build-status__time { margin-left: auto; color: var(--text-muted); font-size: 0.72rem; font-variant-numeric: tabular-nums; white-space: nowrap; }
.build-status__track { height: 5px; border-radius: 3px; background: rgba(255,255,255,.08); overflow: hidden; margin: 0.5rem 0 0.45rem; }
.build-status__fill { height: 100%; border-radius: 3px; transition: width .6s ease;
  background: linear-gradient(90deg,#f5a524,#fbbf24); }
.build-status__note { font-size: 0.7rem; color: var(--text-muted); line-height: 1.4; }

/* Activity log archive/clear controls */
.activity-header-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
  justify-content: flex-end;
}
.audit-toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
  margin: 0.75rem 0 1rem;
}
.audit-toolbar .form-input {
  width: 260px;
}
.audit-live {
  margin-top: 1rem;
}
.audit-live h4 {
  margin: 0 0 0.5rem;
  font-size: 0.9rem;
}
.metrics-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
}
.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 1rem;
  margin: 1rem 0;
}
.metric-card {
  border: 1px solid var(--border-color);
  border-radius: 10px;
  padding: 0.85rem;
  background: var(--bg-secondary);
}
.metric-card__head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 0.5rem;
}
.metric-card__label {
  color: var(--text-muted);
  font-size: 0.72rem;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}
.metric-card__value {
  font-size: 1.35rem;
}
.metric-card__chart {
  width: 100%;
  height: 56px;
  margin: 0.5rem 0 0.25rem;
  color: var(--accent);
}
.metric-card__sub {
  margin: 0;
  color: var(--text-muted);
  font-size: 0.72rem;
}
.activity-clear-panel {
  margin: 0.75rem 0 1rem;
  padding: 1rem;
  border: 1px solid color-mix(in srgb, var(--danger) 45%, var(--border-color));
  border-radius: 10px;
  background: var(--danger-bg);
}
.activity-clear-panel h3 {
  margin: 0 0 0.4rem;
  font-size: 0.95rem;
  color: var(--text-primary);
}
.activity-clear-panel p {
  margin: 0 0 0.65rem;
  color: var(--text-secondary);
  font-size: 0.82rem;
  line-height: 1.5;
}
.activity-clear-options {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  margin-bottom: 0.65rem;
  color: var(--text-secondary);
  font-size: 0.82rem;
}
.activity-clear-options label {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
}
.activity-clear-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}
@media (max-width: 720px) {
  .activity-header-actions {
    width: 100%;
    justify-content: flex-start;
  }
}

/* Admin user preview and edit */
.user-modal {
  display: flex;
  flex-direction: column;
  max-width: 1040px;
  max-height: 92vh;
  padding: 0;
  overflow: hidden;
}

.user-modal--edit {
  max-width: 820px;
}

.user-modal__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
  padding: 1.25rem 1.5rem;
  border-bottom: 1px solid var(--border-color);
  background:
    radial-gradient(circle at 0% 0%, color-mix(in srgb, var(--accent) 14%, transparent), transparent 42%),
    var(--bg-secondary);
}

.user-modal__head--compact {
  padding: 1.1rem 1.35rem;
}

.user-modal__identity {
  display: flex;
  align-items: flex-start;
  gap: 0.9rem;
  min-width: 0;
}

.user-avatar {
  display: grid;
  place-items: center;
  width: 54px;
  height: 54px;
  flex-shrink: 0;
  border-radius: 14px;
  border: 1px solid color-mix(in srgb, var(--accent) 34%, var(--border-color));
  background: color-mix(in srgb, var(--accent) 16%, var(--bg-tertiary));
  color: var(--accent);
  font-size: 1.1rem;
  font-weight: 800;
  letter-spacing: 0.04em;
}

.user-avatar--sm {
  width: 42px;
  height: 42px;
  border-radius: 11px;
  font-size: 0.9rem;
}

.user-modal__identity-text {
  min-width: 0;
}

.user-modal__eyebrow {
  margin: 0 0 0.2rem;
  color: var(--accent);
  font-size: 0.64rem;
  font-weight: 800;
  letter-spacing: 0.14em;
  text-transform: uppercase;
}

.user-modal__title {
  margin: 0;
  color: var(--text-primary);
  font-size: 1.35rem;
  line-height: 1.2;
  overflow-wrap: anywhere;
}

.user-modal__handle {
  margin: 0.25rem 0 0;
  color: var(--text-muted);
  font-size: 0.8rem;
  overflow-wrap: anywhere;
}

.user-modal__badges {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
  margin-top: 0.55rem;
}

.user-modal__head-actions {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  flex-shrink: 0;
}

.user-modal__close {
  display: grid;
  place-items: center;
  width: 32px;
  height: 32px;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-tertiary);
  color: var(--text-secondary);
  cursor: pointer;
}

.user-modal__close:hover {
  border-color: var(--accent);
  color: var(--text-primary);
}

.user-modal__close svg {
  width: 16px;
  height: 16px;
}

.user-modal__close:focus-visible,
.user-link-btn:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.user-details-content {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: 1rem;
  min-height: 0;
  padding: 1.25rem 1.5rem;
  overflow-y: auto;
}

.user-stat-row {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 0.65rem;
}

.user-stat {
  display: flex;
  align-items: flex-start;
  gap: 0.65rem;
  min-width: 0;
  padding: 0.8rem 0.85rem;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  background: var(--bg-primary);
}

.user-stat__icon {
  display: grid;
  place-items: center;
  width: 34px;
  height: 34px;
  flex-shrink: 0;
  border-radius: 9px;
  background: var(--bg-tertiary);
}

.user-stat__icon svg {
  width: 17px;
  height: 17px;
}

.user-stat__icon--accent {
  color: var(--accent);
  background: color-mix(in srgb, var(--accent) 14%, var(--bg-tertiary));
}

.user-stat__icon--warning {
  color: var(--warning);
  background: color-mix(in srgb, var(--warning) 14%, var(--bg-tertiary));
}

.user-stat__icon--success {
  color: var(--success);
  background: color-mix(in srgb, var(--success) 14%, var(--bg-tertiary));
}

.user-stat__icon--purple {
  color: var(--purple);
  background: color-mix(in srgb, var(--purple) 14%, var(--bg-tertiary));
}

.user-stat__label {
  display: block;
  color: var(--text-muted);
  font-size: 0.7rem;
}

.user-stat__value {
  display: block;
  margin: 0.1rem 0;
  color: var(--text-primary);
  font-size: 1.3rem;
  line-height: 1.1;
}

.user-stat__hint {
  display: block;
  color: var(--text-muted);
  font-size: 0.64rem;
}

.user-details-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr);
  gap: 1rem;
}

.user-panel {
  overflow: hidden;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  background: var(--bg-primary);
}

.user-panel__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 0.8rem 0.95rem;
  border-bottom: 1px solid var(--border-color);
  background: var(--bg-secondary);
}

.user-panel__head h4 {
  margin: 0;
  color: var(--text-primary);
  font-size: 0.82rem;
}

.user-panel__head p {
  margin: 0.15rem 0 0;
  color: var(--text-muted);
  font-size: 0.68rem;
}

.user-panel__head--stack {
  align-items: center;
}

.user-panel__count {
  display: inline-grid;
  place-items: center;
  min-width: 24px;
  height: 24px;
  padding: 0 0.4rem;
  border-radius: 999px;
  background: var(--bg-tertiary);
  color: var(--text-secondary);
  font-size: 0.68rem;
  font-weight: 700;
}

.user-facts {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0 1rem;
  margin: 0;
  padding: 0.35rem 0.95rem 0.55rem;
}

.user-fact {
  min-width: 0;
  padding: 0.45rem 0;
  border-bottom: 1px solid color-mix(in srgb, var(--border-color) 70%, transparent);
}

.user-fact dt {
  color: var(--text-muted);
  font-size: 0.62rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

.user-fact dd {
  margin: 0.12rem 0 0;
  color: var(--text-primary);
  font-size: 0.8rem;
  overflow-wrap: anywhere;
}

.user-session-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  padding: 0.75rem 0.95rem;
}

.user-session {
  padding: 0.6rem 0.65rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-secondary);
}

.user-session__top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.5rem;
}

.user-session__top strong {
  color: var(--text-primary);
  font-size: 0.78rem;
}

.user-session__meta {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem 0.7rem;
  margin-top: 0.3rem;
  color: var(--text-muted);
  font-size: 0.66rem;
}

.user-panel__empty {
  padding: 0.9rem 0.95rem;
}

.user-panel__empty p {
  margin: 0;
  color: var(--text-secondary);
  font-size: 0.78rem;
}

.user-panel__empty span {
  display: block;
  margin-top: 0.2rem;
  color: var(--text-muted);
  font-size: 0.68rem;
}

.user-search {
  display: flex;
  align-items: center;
  gap: 0.35rem;
  min-width: 210px;
  padding: 0.3rem 0.5rem;
  border: 1px solid var(--border-color);
  border-radius: 7px;
  background: var(--bg-primary);
}

.user-search svg {
  width: 13px;
  height: 13px;
  flex-shrink: 0;
  color: var(--text-muted);
}

.user-search input {
  width: 100%;
  border: 0;
  background: transparent;
  color: var(--text-primary);
  font-size: 0.72rem;
}

.user-search input::placeholder {
  color: var(--text-muted);
}

.user-completions-table {
  width: 100%;
}

.user-track {
  display: block;
  color: var(--text-primary);
  font-size: 0.74rem;
}

.user-level {
  display: block;
  margin-top: 0.1rem;
  color: var(--text-muted);
  font-size: 0.62rem;
}

.user-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.35rem;
  padding: 1.4rem;
  text-align: center;
}

.user-empty p {
  margin: 0;
  color: var(--text-secondary);
  font-size: 0.82rem;
}

.user-empty span {
  color: var(--text-muted);
  font-size: 0.7rem;
}

.user-empty--inline {
  padding: 1.2rem;
}

.user-link-btn {
  padding: 0;
  border: 0;
  background: none;
  color: var(--accent);
  font-size: 0.72rem;
  text-decoration: underline;
  cursor: pointer;
}

.user-modal__foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 0.8rem 1.5rem;
  border-top: 1px solid var(--border-color);
  background: var(--bg-secondary);
}

.user-modal__foot p {
  margin: 0;
  color: var(--text-muted);
  font-size: 0.68rem;
}

.user-modal__foot--sticky {
  position: sticky;
  bottom: 0;
  margin: 0 -1.5rem -1.25rem;
}

.user-modal__foot-actions {
  display: flex;
  flex-shrink: 0;
  align-items: center;
  gap: 0.5rem;
}

.user-modal__loading {
  display: flex;
  flex-direction: column;
  gap: 0.7rem;
  padding: 1.25rem 1.5rem;
}

.user-skeleton {
  height: 54px;
  border-radius: 8px;
  background: linear-gradient(
    90deg,
    var(--bg-tertiary) 25%,
    color-mix(in srgb, var(--bg-tertiary) 55%, var(--bg-secondary)) 37%,
    var(--bg-tertiary) 63%
  );
  background-size: 400% 100%;
  animation: user-shimmer 1.4s ease infinite;
}

.user-skeleton--hero {
  height: 74px;
}

.user-skeleton-row {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 0.65rem;
}

.user-skeleton-row .user-skeleton {
  height: 72px;
}

.user-skeleton--table {
  height: 180px;
}

@keyframes user-shimmer {
  0% { background-position: 100% 0; }
  100% { background-position: -100% 0; }
}

.edit-user-form {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: 1rem;
  min-height: 0;
  padding: 1.25rem 1.5rem;
  overflow-y: auto;
}

.user-form-section {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.user-form-section__head {
  padding-bottom: 0.5rem;
  border-bottom: 1px solid var(--border-color);
}

.user-form-section__head h4 {
  margin: 0;
  color: var(--text-primary);
  font-size: 0.9rem;
}

.user-form-section__head p {
  margin: 0.2rem 0 0;
  color: var(--text-muted);
  font-size: 0.7rem;
}

.user-form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.85rem 1rem;
}

.user-form-grid--access {
  align-items: start;
}

.user-form-hint {
  margin: 0.3rem 0 0;
  color: var(--text-muted);
  font-size: 0.66rem;
  line-height: 1.4;
}

.user-form-note {
  display: flex;
  flex-direction: column;
  gap: 0.15rem;
  padding: 0.65rem 0.75rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-primary);
}

.user-form-note__label {
  color: var(--text-muted);
  font-size: 0.62rem;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.user-form-note strong {
  color: var(--text-primary);
  font-size: 0.8rem;
}

.user-form-note span:last-child {
  color: var(--text-muted);
  font-size: 0.66rem;
}

.user-toggle-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.6rem;
}

.user-toggle {
  display: flex;
  align-items: flex-start;
  gap: 0.5rem;
  padding: 0.65rem 0.7rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-primary);
  cursor: pointer;
}

.user-toggle:has(input:checked) {
  border-color: color-mix(in srgb, var(--accent) 50%, var(--border-color));
  background: color-mix(in srgb, var(--accent) 8%, var(--bg-primary));
}

.user-toggle input {
  flex-shrink: 0;
  margin-top: 0.15rem;
}

.user-toggle span {
  display: flex;
  flex-direction: column;
  gap: 0.1rem;
  min-width: 0;
}

.user-toggle strong {
  color: var(--text-primary);
  font-size: 0.74rem;
}

.user-toggle small {
  color: var(--text-muted);
  font-size: 0.64rem;
  line-height: 1.35;
}

.user-password {
  position: relative;
  display: flex;
  align-items: center;
}

.user-password .form-input {
  padding-right: 4.2rem;
}

.user-password__toggle {
  position: absolute;
  right: 0.55rem;
  padding: 0.2rem;
  border: 0;
  border-radius: 4px;
  background: transparent;
  color: var(--accent);
  font-size: 0.68rem;
  font-weight: 700;
  cursor: pointer;
}

.user-password__toggle:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.user-form-section--danger {
  padding: 0.9rem;
  border: 1px solid color-mix(in srgb, var(--danger) 30%, var(--border-color));
  border-radius: 10px;
  background: color-mix(in srgb, var(--danger) 4%, var(--bg-primary));
}

.user-form-section--danger .user-form-section__head {
  border-bottom-color: color-mix(in srgb, var(--danger) 22%, var(--border-color));
}

.user-form-section__tag {
  flex-shrink: 0;
  padding: 0.18rem 0.45rem;
  border: 1px solid color-mix(in srgb, var(--danger) 35%, var(--border-color));
  border-radius: 999px;
  color: var(--danger);
  font-size: 0.6rem;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.user-security-note {
  padding: 0.7rem 0.8rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-primary);
  color: var(--text-secondary);
  font-size: 0.76rem;
  line-height: 1.45;
}

.user-security-note strong {
  color: var(--text-primary);
}

.user-reset-warning {
  display: flex;
  align-items: flex-start;
  gap: 0.55rem;
  padding: 0.7rem 0.8rem;
  border: 1px solid color-mix(in srgb, var(--warning) 38%, var(--border-color));
  border-radius: 8px;
  background: color-mix(in srgb, var(--warning) 8%, var(--bg-primary));
}

.user-reset-warning svg {
  width: 17px;
  height: 17px;
  flex-shrink: 0;
  margin-top: 0.1rem;
  color: var(--warning);
}

.user-reset-warning div {
  display: flex;
  flex-direction: column;
  gap: 0.15rem;
}

.user-reset-warning strong {
  color: var(--text-primary);
  font-size: 0.76rem;
}

.user-reset-warning span {
  color: var(--text-secondary);
  font-size: 0.7rem;
  line-height: 1.45;
}

.user-reset-open {
  align-self: flex-start;
}

.user-reset-panel {
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
  padding-top: 0.25rem;
}

.user-reset-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.5rem;
  padding-top: 0.5rem;
  border-top: 1px solid color-mix(in srgb, var(--danger) 16%, var(--border-color));
}

.user-toggle--wide {
  width: 100%;
}

@media (max-width: 900px) {
  .user-stat-row {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .user-details-grid {
    grid-template-columns: 1fr;
  }

  .user-toggle-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 640px) {
  .user-modal {
    max-height: 96vh;
    border-radius: 10px;
  }

  .user-modal__head,
  .user-details-content,
  .edit-user-form,
  .user-modal__loading {
    padding: 1rem;
  }

  .user-modal__head {
    flex-direction: column;
  }

  .user-modal__head-actions {
    width: 100%;
    justify-content: flex-end;
  }

  .user-stat-row,
  .user-facts,
  .user-form-grid,
  .user-form-grid--access {
    grid-template-columns: 1fr;
  }

  .user-skeleton-row {
    grid-template-columns: 1fr 1fr;
  }

  .user-panel__head--stack {
    flex-direction: column;
    align-items: stretch;
  }

  .user-search {
    width: 100%;
    min-width: 0;
  }

  .user-modal__foot {
    flex-direction: column;
    align-items: stretch;
    padding: 0.8rem 1rem;
  }

  .user-modal__foot-actions {
    justify-content: flex-end;
  }

  .user-modal__foot--sticky {
    margin: 0 -1rem -1rem;
  }
}

@media (max-width: 640px) {
  .admin-header {
    padding: 1rem;
  }
}

@media (prefers-reduced-motion: reduce) {
  .user-skeleton {
    animation: none;
  }
}
</style>
