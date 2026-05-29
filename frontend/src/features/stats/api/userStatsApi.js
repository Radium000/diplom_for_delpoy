import { http } from '@/shared/api/http'

export async function fetchUserStats(userId) {
  const response = await http.get(`/users/${userId}/stats/`)
  return response.data
}
