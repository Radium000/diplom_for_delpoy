import { http } from '@/shared/api/http'

export async function fetchHomeData() {
  const response = await http.get('/home/')
  return response.data
}
