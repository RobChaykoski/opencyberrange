// Display helpers shared by the admin user panels.

export function displayName(user) {
  if (!user) return 'Loading account.'
  const fullName = [user.first_name, user.last_name].filter(Boolean).join(' ').trim()
  return fullName || user.username || 'User'
}

export function userInitials(user) {
  if (!user) return '?'
  const parts = [user.first_name, user.last_name].filter(Boolean)
  if (parts.length) {
    return parts.map((part) => part[0]).join('').slice(0, 2).toUpperCase()
  }
  return (user.username || '?').slice(0, 2).toUpperCase()
}

export function userAccountStatusLabel(user) {
  if (!user) return 'Loading'
  if (user.is_locked) return 'Locked'
  if (!user.is_approved) return 'Pending approval'
  if (user.is_active === false) return 'Disabled'
  return 'Active'
}
