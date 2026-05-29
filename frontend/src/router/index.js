import { createRouter, createWebHistory } from 'vue-router'
import AppShell from '@/layouts/AppShell.vue'
import { appRoutes, notFoundRoute } from '@/router/routes'
import { useSession } from '@/shared/auth/session'

const APP_TITLE = 'MediaHub'

if (typeof window !== 'undefined' && 'scrollRestoration' in window.history) {
  window.history.scrollRestoration = 'manual'
}

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      component: AppShell,
      children: [...appRoutes, notFoundRoute],
    },
  ],
})

router.beforeEach((to) => {
  const { isAuthenticated, currentRole } = useSession()

  if (to.meta.requiresGuest && isAuthenticated.value) {
    return { path: '/catalog' }
  }

  if (to.meta.requiresAuth && !isAuthenticated.value) {
    return {
      path: '/auth/login',
      query: {
        redirect: to.fullPath,
      },
    }
  }

  if (Array.isArray(to.meta.roles) && to.meta.roles.length > 0) {
    if (!to.meta.roles.includes(currentRole.value)) {
      return { path: '/forbidden' }
    }
  }

  return true
})

router.afterEach((to) => {
  const routeTitle = typeof to.meta.title === 'string' ? to.meta.title.trim() : ''
  document.title = routeTitle ? `${routeTitle} | ${APP_TITLE}` : APP_TITLE
})

export default router
