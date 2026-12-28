/**
 * Role hierarchy helpers for the three-tier RBAC system.
 * Roles: student < instructor < admin
 */

const ROLE_HIERARCHY = { student: 0, institution_admin: 1, instructor: 1, admin: 2 }

export function getUserRole() {
  try {
    const user = JSON.parse(localStorage.getItem('user') || '{}')
    return user.role || 'student'
  } catch {
    return 'student'
  }
}

/**
 * Check if current user has at least the required role level.
 * hasRole('instructor') returns true for instructors and admins.
 */
export function hasRole(required) {
  if (!Object.prototype.hasOwnProperty.call(ROLE_HIERARCHY, required)) return false
  const role = getUserRole()
  const level = Object.prototype.hasOwnProperty.call(ROLE_HIERARCHY, role)
    ? ROLE_HIERARCHY[role]
    : 0
  return level >= ROLE_HIERARCHY[required]
}

export function isAdmin() {
  return getUserRole() === 'admin'
}

export function isInstructor() {
  return hasRole('instructor')
}

export function hasGovernanceRole() {
  return ['admin', 'institution_admin', 'privacy_officer', 'auditor'].includes(getUserRole())
}
