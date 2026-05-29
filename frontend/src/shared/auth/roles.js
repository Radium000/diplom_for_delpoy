export const ROLES = Object.freeze({
  GUEST: 'guest',
  USER: 'user',
  EDITOR: 'editor',
  ADMIN: 'admin',
})

export const AUTHENTICATED_ROLES = Object.freeze([
  ROLES.USER,
  ROLES.EDITOR,
  ROLES.ADMIN,
])

export function isKnownRole(role) {
  return Object.values(ROLES).includes(role)
}
