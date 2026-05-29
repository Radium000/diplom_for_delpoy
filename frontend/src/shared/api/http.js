import axios from 'axios'
import { API_BASE_URL, API_TIMEOUT_MS } from '@/config/env'
import { API_ERROR_KIND, normalizeApiError } from '@/shared/api/errors'
import { clearSession, setSession, useSession } from '@/shared/auth/session'
import { useSnackbar } from '@/composables/useSnackbar'
import { warmBackend } from '@/shared/api/backendWarmup'
import router from '@/router'

export const http = axios.create({
  baseURL: API_BASE_URL,
  timeout: API_TIMEOUT_MS,
})

const refreshClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: API_TIMEOUT_MS,
})

const AUTH_ENDPOINTS = Object.freeze([
  '/users/login/',
  '/users/register/',
  '/users/token/refresh/',
])

const TRANSIENT_RETRY_DELAYS_MS = Object.freeze([1500, 3000, 6000])

let refreshPromise = null

const SESSION_EXPIRED_MESSAGE = 'Сессия истекла. Войдите снова.'

function isAuthEndpoint(url) {
  if (!url) {
    return false
  }

  return AUTH_ENDPOINTS.some((path) => url.includes(path))
}

function delay(ms) {
  return new Promise((resolve) => {
    window.setTimeout(resolve, ms)
  })
}

function isRetryableTransientRequest(config) {
  const method = String(config?.method || 'get').toLowerCase()
  return ['get', 'head', 'options', 'delete'].includes(method)
}

function isTransientNetworkError(error) {
  if (!axios.isAxiosError(error) || error.response) {
    return false
  }

  return ['ERR_NETWORK', 'ECONNABORTED', 'ETIMEDOUT'].includes(error.code) || Boolean(error.request)
}

async function retryTransientRequest(error) {
  const originalRequest = error.config
  const retryCount = Number(originalRequest?.__transientRetryCount || 0)

  if (
    !originalRequest ||
    retryCount >= TRANSIENT_RETRY_DELAYS_MS.length ||
    !isRetryableTransientRequest(originalRequest) ||
    !isTransientNetworkError(error)
  ) {
    return null
  }

  originalRequest.__transientRetryCount = retryCount + 1
  await warmBackend()
  await delay(TRANSIENT_RETRY_DELAYS_MS[retryCount])
  return http(originalRequest)
}

async function refreshAccessToken() {
  const { state } = useSession()
  const refreshToken = state.refreshToken

  if (!refreshToken) {
    throw new Error('Missing refresh token')
  }

  const response = await refreshClient.post('/users/token/refresh/', {
    refresh: refreshToken,
  })

  const nextAccessToken = response.data?.access

  if (!nextAccessToken) {
    throw new Error('Refresh response does not contain access token')
  }

  setSession({
    accessToken: nextAccessToken,
    refreshToken,
    role: state.role,
  })

  return nextAccessToken
}

function requestAccessTokenRefresh() {
  if (!refreshPromise) {
    refreshPromise = refreshAccessToken().finally(() => {
      refreshPromise = null
    })
  }

  return refreshPromise
}

function isCurrentRouteAuthRequired() {
  return Boolean(router.currentRoute.value.meta?.requiresAuth)
}

function isCurrentRouteLogin() {
  return router.currentRoute.value.path === '/auth/login'
}

async function redirectToLoginIfCurrentRouteRequiresAuth() {
  if (!isCurrentRouteAuthRequired() || isCurrentRouteLogin()) {
    return false
  }

  await router.replace({
    path: '/auth/login',
    query: {
      redirect: router.currentRoute.value.fullPath,
    },
  })

  return true
}

http.interceptors.request.use((config) => {
  const { state } = useSession()

  if (state.accessToken) {
    config.headers = config.headers || {}
    config.headers.Authorization = `Bearer ${state.accessToken}`
  }

  return config
})

http.interceptors.response.use(
  (response) => response,
  async (error) => {
    const { showError } = useSnackbar()

    if (!axios.isAxiosError(error)) {
      const normalizedUnknown = normalizeApiError(error)
      showError(normalizedUnknown.message)
      return Promise.reject(normalizedUnknown)
    }

    const { state } = useSession()
    const status = error.response?.status
    const originalRequest = error.config

    const transientRetryResponse = await retryTransientRequest(error)
    if (transientRetryResponse) {
      return transientRetryResponse
    }

    const canRetryWithRefresh =
      status === 401 &&
      originalRequest &&
      !originalRequest.__isRetryRequest &&
      !isAuthEndpoint(originalRequest.url) &&
      Boolean(state.refreshToken)

    if (canRetryWithRefresh) {
      try {
        const nextAccessToken = await requestAccessTokenRefresh()
        originalRequest.__isRetryRequest = true
        originalRequest.headers = originalRequest.headers || {}
        originalRequest.headers.Authorization = `Bearer ${nextAccessToken}`

        return http(originalRequest)
      } catch (refreshError) {
        clearSession()
        const wasRedirected = await redirectToLoginIfCurrentRouteRequiresAuth()
        const normalizedRefreshError = normalizeApiError(refreshError)
        if (wasRedirected) {
          showError(SESSION_EXPIRED_MESSAGE)
        }
        return Promise.reject(normalizedRefreshError)
      }
    }

    if (status === 401 && !isAuthEndpoint(originalRequest?.url)) {
      clearSession()
      const wasRedirected = await redirectToLoginIfCurrentRouteRequiresAuth()
      const normalized = normalizeApiError(error)
      if (wasRedirected) {
        showError(SESSION_EXPIRED_MESSAGE)
      }
      return Promise.reject(normalized)
    }

    const normalized = normalizeApiError(error)
    const isPremiumRequiredGate =
      Number(normalized.status) === 403 && String(normalized.details?.code || '') === 'PREMIUM_REQUIRED'
    const isAuthEndpointError = isAuthEndpoint(originalRequest?.url)

    if (
      [
        API_ERROR_KIND.AUTH,
        API_ERROR_KIND.FORBIDDEN,
        API_ERROR_KIND.SERVER,
        API_ERROR_KIND.NETWORK,
      ].includes(normalized.kind)
      && !isPremiumRequiredGate
      && !isAuthEndpointError
    ) {
      showError(normalized.message)
    }

    return Promise.reject(normalized)
  },
)
