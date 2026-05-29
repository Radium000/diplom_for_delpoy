import { http } from '@/shared/api/http'

export async function fetchCommentsByContent(contentId) {
  const response = await http.get(`/comments/content/${contentId}/`)
  return response.data
}

export async function createComment(payload) {
  const response = await http.post('/comments/', payload)
  return response.data
}

export async function deleteCommentById(commentId) {
  await http.delete(`/comments/${commentId}/`)
}

export async function likeCommentById(commentId) {
  const response = await http.post(`/comments/${commentId}/like/`, {})
  return response.data
}

export async function unlikeCommentById(commentId) {
  await http.delete(`/comments/${commentId}/like/`)
}
