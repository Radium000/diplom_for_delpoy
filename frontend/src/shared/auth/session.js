import { computed, reactive } from 'vue'
import { ROLES, isKnownRole } from '@/shared/auth/roles'

const STORAGE_KEYS = Object.freeze({
  accessToken: 'auth.access_token',
  refreshToken: 'auth.refresh_token',
  role: 'auth.role',
})

function readStorage(key) {
  return window.localStorage.getItem(key)
}

function writeStorage(key, value) {
  if (value) {
    window.localStorage.setItem(key, value)
    return
  }

  window.localStorage.removeItem(key)
}

const state = reactive({
  accessToken: readStorage(STORAGE_KEYS.accessToken),
  refreshToken: readStorage(STORAGE_KEYS.refreshToken),
  role: readStorage(STORAGE_KEYS.role) || ROLES.GUEST,
})

const isAuthenticated = computed(() => Boolean(state.accessToken))
const currentRole = computed(() => {
  if (!isAuthenticated.value) {
    return ROLES.GUEST
  }

  return isKnownRole(state.role) ? state.role : ROLES.USER
})

export function setSession({ accessToken, refreshToken, role }) {
  state.accessToken = accessToken || null
  state.refreshToken = refreshToken || null
  state.role = isKnownRole(role) ? role : ROLES.USER

  writeStorage(STORAGE_KEYS.accessToken, state.accessToken)
  writeStorage(STORAGE_KEYS.refreshToken, state.refreshToken)
  writeStorage(STORAGE_KEYS.role, state.role)
}

export function setRole(role) {
  if (!isKnownRole(role)) {
    return
  }

  state.role = role
  writeStorage(STORAGE_KEYS.role, role)
}

export function clearSession() {
  state.accessToken = null
  state.refreshToken = null
  state.role = ROLES.GUEST

  writeStorage(STORAGE_KEYS.accessToken, null)
  writeStorage(STORAGE_KEYS.refreshToken, null)
  writeStorage(STORAGE_KEYS.role, ROLES.GUEST)
}

export function useSession() {
  return {
    state,
    isAuthenticated,
    currentRole,
    setSession,
    setRole,
    clearSession,
  }
}
