import { API_ERROR_KIND } from '@/shared/api/errors'

export function redirectIfManageForbidden({ error, router }) {
  if (!router) {
    return false
  }

  if (error?.kind !== API_ERROR_KIND.FORBIDDEN) {
    return false
  }

  router.replace('/forbidden')
  return true
}
