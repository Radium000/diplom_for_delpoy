import { http } from '@/shared/api/http'

export async function fetchFriendsList({ page, pageSize }) {
  const response = await http.get('/friends/list/', {
    params: {
      page,
      page_size: pageSize,
    },
  })

  return response.data
}

export async function fetchIncomingFriendRequests({ page, pageSize }) {
  const response = await http.get('/friends/requests/incoming/', {
    params: {
      page,
      page_size: pageSize,
    },
  })

  return response.data
}

export async function fetchOutgoingFriendRequests({ page, pageSize }) {
  const response = await http.get('/friends/requests/outgoing/', {
    params: {
      page,
      page_size: pageSize,
    },
  })

  return response.data
}

export async function fetchUsersSearch({ q, page, pageSize }) {
  const response = await http.get('/users/search/', {
    params: {
      q,
      page,
      page_size: pageSize,
    },
  })

  return response.data
}

export async function sendFriendRequest({ toUserId, toUsername }) {
  const payload = toUsername
    ? { to_username: toUsername }
    : { to_user_id: toUserId }

  const response = await http.post('/friends/requests/', payload)

  return response.data
}

export async function respondToFriendRequest(requestId, action) {
  const response = await http.patch(`/friends/requests/${requestId}/`, {
    action,
  })

  return response.data
}

export async function cancelOutgoingFriendRequest(requestId) {
  await http.delete(`/friends/requests/${requestId}/cancel/`)
}

export async function removeFriend(friendUserId) {
  await http.delete(`/friends/${friendUserId}/`)
}
