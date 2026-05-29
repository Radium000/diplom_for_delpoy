import { http } from '@/shared/api/http'

function normalizeTag(tag) {
  if (!tag || typeof tag !== 'object') {
    return null
  }

  const id = Number(tag.id)
  const name = typeof tag.name === 'string' ? tag.name.trim() : ''
  if (!Number.isInteger(id) || id <= 0 || !name) {
    return null
  }

  return { id, name }
}

function normalizeLibraryItem(item) {
  if (!item || typeof item !== 'object') {
    return item
  }

  const content = item.content && typeof item.content === 'object'
    ? {
      ...item.content,
      tags: Array.isArray(item.content.tags)
        ? item.content.tags.map((tag) => normalizeTag(tag)).filter(Boolean)
        : [],
    }
    : item.content

  return {
    ...item,
    content,
  }
}

export async function fetchUserLibraryItems({ userId, page, pageSize, status, type, q }) {
  const response = await http.get(`/library/users/${userId}/items/`, {
    params: {
      page,
      page_size: pageSize,
      status,
      type,
      q,
    },
  })

  const data = response.data
  if (!Array.isArray(data?.results)) {
    return data
  }

  return {
    ...data,
    results: data.results.map((item) => normalizeLibraryItem(item)),
  }
}

export async function updateUserItemStatus(itemId, status) {
  const response = await http.patch(`/library/items/${itemId}/status/`, {
    status,
  })

  return response.data
}

export async function updateUserItemRating(itemId, rating) {
  const response = await http.patch(`/library/items/${itemId}/rating/`, {
    rating,
  })

  return response.data
}

export async function deleteUserLibraryItem(itemId) {
  await http.delete(`/library/items/${itemId}/`)
}
