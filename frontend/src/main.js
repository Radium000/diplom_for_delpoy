import './assets/main.css'
import 'vuetify/styles'
import '@mdi/font/css/materialdesignicons.css'

import { createApp } from 'vue'
import App from './App.vue'
import { vuetify } from './plugins/vuetify'
import router from './router'
import { startBackendKeepalive } from '@/shared/api/backendWarmup'

const STALE_ASSET_RELOAD_KEY = 'mediahub:stale-asset-reload-at'

function isStaleAssetError(error) {
  const message = String(error?.message || error || '')

  return [
    'Unable to preload CSS',
    'Failed to fetch dynamically imported module',
    'error loading dynamically imported module',
    'Importing a module script failed',
  ].some((fragment) => message.includes(fragment))
}

function reloadAfterStaleAssetError() {
  const lastReloadAt = Number(window.sessionStorage.getItem(STALE_ASSET_RELOAD_KEY))
  const now = Date.now()

  if (Number.isFinite(lastReloadAt) && now - lastReloadAt < 30000) {
    return
  }

  window.sessionStorage.setItem(STALE_ASSET_RELOAD_KEY, String(now))
  window.location.reload()
}

window.addEventListener('vite:preloadError', (event) => {
  event.preventDefault()
  reloadAfterStaleAssetError()
})

window.addEventListener('error', (event) => {
  if (isStaleAssetError(event.error || event.message)) {
    reloadAfterStaleAssetError()
  }
})

window.addEventListener('unhandledrejection', (event) => {
  if (isStaleAssetError(event.reason)) {
    reloadAfterStaleAssetError()
  }
})

router.onError((error) => {
  if (isStaleAssetError(error)) {
    reloadAfterStaleAssetError()
  }
})

startBackendKeepalive()

createApp(App)
  .use(vuetify)
  .use(router)
  .mount('#app')
