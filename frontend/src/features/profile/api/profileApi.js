import { http } from '@/shared/api/http'

export async function fetchUserPublicProfile(userId) {
  const response = await http.get(`/users/${userId}/profile/`)
  return response.data
}

export async function fetchMyProfile() {
  const response = await http.get('/users/me/')
  return response.data
}

export async function updateMyPrivacy(payload) {
  const response = await http.patch('/users/me/privacy/', payload)
  return response.data
}

export async function updateMyProfile(payload) {
  const response = await http.patch('/users/me/profile/', payload)
  return response.data
}

export async function activateMyPremium() {
  const response = await http.post('/users/me/premium/activate/', {})
  return response.data
}

export async function deactivateMyPremium() {
  const response = await http.post('/users/me/premium/deactivate/', {})
  return response.data
}

export async function uploadMyAvatar(file) {
  const formData = new FormData()
  formData.append('avatar', file)

  const response = await http.patch('/users/me/avatar/', formData)
  return response.data
}

export async function deleteMyAvatar() {
  const response = await http.delete('/users/me/avatar/')
  return response.data
}

export async function deleteMyAccount() {
  await http.delete('/users/me/')
}
