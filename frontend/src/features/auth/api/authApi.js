import { http } from '@/shared/api/http'

export async function loginUser(payload) {
  const response = await http.post('/users/login/', payload)
  return response.data
}

export async function registerUser(payload) {
  const response = await http.post('/users/register/', payload)
  return response.data
}

export async function fetchMe() {
  const response = await http.get('/users/me/')
  return response.data
}
