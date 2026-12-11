// The fast, local half of the admin password rules: length and character
// classes. The backend enforces the full policy, including a dictionary and
// sequence check (see utils/passwordPolicy.js for the client mirror used by
// registration and self-service password changes).

export function validatePasswordComplexity(password) {
  const errors = []
  if (!password || password.length < 8) errors.push('Password must be at least 8 characters')
  if (password && !/[A-Z]/.test(password)) errors.push('Password must contain at least one uppercase letter')
  if (password && !/[a-z]/.test(password)) errors.push('Password must contain at least one lowercase letter')
  if (password && !/[0-9]/.test(password)) errors.push('Password must contain at least one number')
  return errors
}
