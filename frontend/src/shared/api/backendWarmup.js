import { API_BASE_URL } from '@/config/env'

const BACKEND_KEEPALIVE_INTERVAL_MS = 4 * 60 * 1000

let keepaliveTimerId = null
let warmupPromise = null

function getBackendHealthUrl() {
  const apiUrl = new URL(API_BASE_URL, window.location.origin)
  const healthPath = apiUrl.pathname.replace(/\/api\/?$/, '/health/')

  apiUrl.pathname = healthPath === apiUrl.pathname ? '/health/' : healthPath
  apiUrl.search = ''
  apiUrl.hash = ''

  return apiUrl.toString()
}

export function warmBackend() {
  if (typeof window === 'undefined') {
    return Promise.resolve(false)
  }

  if (!warmupPromise) {
    warmupPromise = fetch(getBackendHealthUrl(), {
      cache: 'no-store',
      mode: 'cors',
    })
      .then((response) => response.ok)
      .catch(() => false)
      .finally(() => {
        warmupPromise = null
      })
  }

  return warmupPromise
}

export function startBackendKeepalive() {
  if (typeof window === 'undefined' || keepaliveTimerId) {
    return
  }

  window.setTimeout(() => {
    warmBackend()
  }, 1000)

  keepaliveTimerId = window.setInterval(() => {
    if (document.visibilityState === 'visible') {
      warmBackend()
    }
  }, BACKEND_KEEPALIVE_INTERVAL_MS)

  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible') {
      warmBackend()
    }
  })
}
