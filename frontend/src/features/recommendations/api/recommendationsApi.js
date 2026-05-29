import { http } from '@/shared/api/http'

const RECOMMENDATION_SOURCES = Object.freeze(['collaborative', 'content_based', 'relations'])
const RECOMMENDATION_STATUSES = Object.freeze(['ready', 'empty', 'not_enough_data'])

function normalizeContentCard(input) {
  if (!input || typeof input !== 'object') {
    return null
  }

  const id = Number(input.id)
  if (!Number.isInteger(id) || id <= 0) {
    return null
  }

  return {
    id,
    title: typeof input.title === 'string' ? input.title : `Произведение #${id}`,
    type: typeof input.type === 'string' ? input.type : '',
    release_date: input.release_date || null,
    average_rating: typeof input.average_rating === 'number' ? input.average_rating : 0,
    ratings_count: Number(input.ratings_count) || 0,
    cover_url: input.cover_url || null,
  }
}

function normalizeRecommendationItem(item, fallbackSource) {
  if (!item || typeof item !== 'object') {
    return null
  }

  const content = normalizeContentCard(item.content)
  if (!content) {
    return null
  }

  const source = RECOMMENDATION_SOURCES.includes(item.source) ? item.source : fallbackSource

  return {
    content,
    score: typeof item.score === 'number' ? item.score : 0,
    reason: typeof item.reason === 'string' ? item.reason : '',
    source,
  }
}

function normalizeRecommendationBlock(block, source) {
  const input = block && typeof block === 'object' ? block : {}
  const status = RECOMMENDATION_STATUSES.includes(input.status) ? input.status : 'empty'
  const items = Array.isArray(input.items)
    ? input.items.map((item) => normalizeRecommendationItem(item, source)).filter(Boolean)
    : []

  return {
    title: typeof input.title === 'string' && input.title.trim() ? input.title : source,
    status,
    items,
  }
}

export function normalizeRecommendationsResponse(payload) {
  const data = payload && typeof payload === 'object' ? payload : {}

  return {
    collaborative: normalizeRecommendationBlock(data.collaborative, 'collaborative'),
    content_based: normalizeRecommendationBlock(data.content_based, 'content_based'),
    relations: normalizeRecommendationBlock(data.relations, 'relations'),
  }
}

export function isPremiumRequiredError(error) {
  return Number(error?.status) === 403 && String(error?.details?.code || '') === 'PREMIUM_REQUIRED'
}

export async function fetchMyRecommendations() {
  const response = await http.get('/recommendations/me/')
  return normalizeRecommendationsResponse(response.data)
}
