import { http } from '@/shared/api/http'

export async function fetchNotifications({ page, pageSize }) {
  const response = await http.get('/notifications/', {
    params: {
      page,
      page_size: pageSize,
    },
  })

  return response.data
}

export async function markNotificationRead(notificationId) {
  const response = await http.patch(`/notifications/${notificationId}/read/`, {})
  return response.data
}

export async function markAllNotificationsRead() {
  const response = await http.patch('/notifications/read-all/', {})
  return response.data
}

export async function clearReadNotifications() {
  await http.delete('/notifications/read/')
}

export async function fetchUnreadNotificationsCount() {
  const response = await http.get('/notifications/unread-count/')
  return response.data
}
