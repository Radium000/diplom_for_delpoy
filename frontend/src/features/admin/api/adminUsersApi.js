import { http } from '@/shared/api/http'
import { PAGINATION_QUERY } from '@/shared/api/types'

export async function fetchAdminUsers({ page = 1, pageSize = 20, q, role } = {}) {
  const params = {
    [PAGINATION_QUERY.PAGE]: page,
    [PAGINATION_QUERY.PAGE_SIZE]: pageSize,
  }

  if (q) {
    params.q = q
  }

  if (role) {
    params.role = role
  }

  const response = await http.get('/users/admin/users/', { params })
  return response.data
}

export async function fetchAdminUser(userId) {
  const response = await http.get(`/users/admin/users/${userId}/`)
  return response.data
}

export async function updateAdminUser(userId, payload) {
  const response = await http.patch(`/users/admin/users/${userId}/`, payload)
  return response.data
}

export async function deleteAdminUser(userId) {
  await http.delete(`/users/admin/users/${userId}/`)
}
