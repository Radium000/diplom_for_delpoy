import { http } from '@/shared/api/http'

const REFERENCE_PAGE_SIZE = 200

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

function normalizeTags(tags) {
  if (!Array.isArray(tags)) {
    return []
  }

  return tags.map((tag) => normalizeTag(tag)).filter(Boolean)
}

function normalizeContentItemTags(item) {
  if (!item || typeof item !== 'object') {
    return item
  }

  return {
    ...item,
    tags: normalizeTags(item.tags),
  }
}

function parseNextPage(nextUrl) {
  if (!nextUrl) {
    return null
  }

  try {
    const url = new URL(nextUrl, window.location.origin)
    const pageParam = Number(url.searchParams.get('page'))
    return Number.isFinite(pageParam) && pageParam > 0 ? pageParam : null
  } catch {
    return null
  }
}

async function fetchAllReferenceItems(path) {
  let page = 1
  const results = []

  while (page) {
    const response = await http.get(path, {
      params: {
        page,
        page_size: REFERENCE_PAGE_SIZE,
      },
    })

    const data = response.data
    const items = Array.isArray(data?.results) ? data.results : []
    results.push(...items)
    page = parseNextPage(data?.next)
  }

  return results
}

function serializeIds(values) {
  if (!Array.isArray(values) || values.length === 0) {
    return undefined
  }

  const ids = values
    .map((value) => Number(value))
    .filter((value) => Number.isFinite(value))

  return ids.length > 0 ? ids.join(',') : undefined
}

function toOptionalNumber(value) {
  if (value === '' || value === null || value === undefined) {
    return undefined
  }

  const parsed = Number(value)
  return Number.isFinite(parsed) ? parsed : undefined
}

export async function fetchCatalogContentItems({
  ordering,
  page,
  pageSize,
  q,
  type,
  genreIds,
  tagIds,
  gameGenreIds,
  modeIds,
  platformId,
  countryId,
  developerId,
  ratingMin,
  ratingMax,
  durationMinutesMin,
  durationMinutesMax,
  pagesMin,
  pagesMax,
  episodesCountMin,
  episodesCountMax,
  episodeDurationAvgMin,
  episodeDurationAvgMax,
}) {
  const normalizedPlatform = toOptionalNumber(platformId)
  const normalizedCountry = toOptionalNumber(countryId)
  const normalizedDeveloper = toOptionalNumber(developerId)
  const normalizedRatingMin = toOptionalNumber(ratingMin)
  const normalizedRatingMax = toOptionalNumber(ratingMax)
  const normalizedDurationMinutesMin = toOptionalNumber(durationMinutesMin)
  const normalizedDurationMinutesMax = toOptionalNumber(durationMinutesMax)
  const normalizedPagesMin = toOptionalNumber(pagesMin)
  const normalizedPagesMax = toOptionalNumber(pagesMax)
  const normalizedEpisodesCountMin = toOptionalNumber(episodesCountMin)
  const normalizedEpisodesCountMax = toOptionalNumber(episodesCountMax)
  const normalizedEpisodeDurationAvgMin = toOptionalNumber(episodeDurationAvgMin)
  const normalizedEpisodeDurationAvgMax = toOptionalNumber(episodeDurationAvgMax)

  const response = await http.get('/catalog/content-items/', {
    params: {
      ordering,
      page,
      page_size: pageSize,
      q,
      type,
      genre: serializeIds(genreIds),
      tag: serializeIds(tagIds),
      game_genre: serializeIds(gameGenreIds),
      mode: serializeIds(modeIds),
      platform: normalizedPlatform,
      country: normalizedCountry,
      developer: normalizedDeveloper,
      rating_min: normalizedRatingMin,
      rating_max: normalizedRatingMax,
      duration_minutes_min: normalizedDurationMinutesMin,
      duration_minutes_max: normalizedDurationMinutesMax,
      pages_min: normalizedPagesMin,
      pages_max: normalizedPagesMax,
      episodes_count_min: normalizedEpisodesCountMin,
      episodes_count_max: normalizedEpisodesCountMax,
      episode_duration_avg_min: normalizedEpisodeDurationAvgMin,
      episode_duration_avg_max: normalizedEpisodeDurationAvgMax,
    },
  })

  const data = response.data
  if (!Array.isArray(data?.results)) {
    return data
  }

  return {
    ...data,
    results: data.results.map((item) => normalizeContentItemTags(item)),
  }
}

export async function fetchCatalogGenres() {
  return fetchAllReferenceItems('/catalog/genres/')
}

export async function fetchCatalogTags() {
  return fetchAllReferenceItems('/catalog/tags/')
}

export async function fetchCatalogGameGenres() {
  return fetchAllReferenceItems('/catalog/game-genres/')
}

export async function fetchCatalogPlatforms() {
  return fetchAllReferenceItems('/catalog/platforms/')
}

export async function fetchCatalogCreators() {
  return fetchAllReferenceItems('/catalog/creators/')
}

export async function fetchCatalogGameModes() {
  return fetchAllReferenceItems('/catalog/game-modes/')
}

export async function fetchCatalogCountries() {
  return fetchAllReferenceItems('/catalog/countries/')
}

export async function fetchCatalogSeries() {
  return fetchAllReferenceItems('/catalog/series/')
}

export async function fetchContentItemDetail(id) {
  const response = await http.get(`/catalog/content-items/${id}/`)
  return normalizeContentItemTags(response.data)
}

export async function fetchMyLibraryContentState(contentId) {
  const response = await http.get(`/library/me/content/${contentId}/`)
  return response.data
}

export async function addContentToMyLibrary({ contentId, status, rating, visibility }) {
  const response = await http.post('/library/items/', {
    content_id: contentId,
    status,
    rating,
    visibility,
  })

  return response.data
}

export async function createCatalogGame(payload) {
  const response = await http.post('/catalog/games/', payload)
  return response.data
}

export async function createCatalogMovie(payload) {
  const response = await http.post('/catalog/movies/', payload)
  return response.data
}

export async function createCatalogBook(payload) {
  const response = await http.post('/catalog/books/', payload)
  return response.data
}

export async function createCatalogSeason(payload) {
  const response = await http.post('/catalog/seasons/', payload)
  return response.data
}

export async function createCatalogSeries(payload) {
  return createCatalogSeason(payload)
}

export async function uploadCatalogContentCover({ type, contentId, file }) {
  const typeToPath = {
    game: 'games',
    movie: 'movies',
    book: 'books',
    season: 'seasons',
    series: 'seasons',
  }

  const pathPart = typeToPath[type]
  if (!pathPart) {
    throw new Error('Unsupported content type for cover upload')
  }

  const formData = new FormData()
  formData.append('cover', file)

  const response = await http.patch(`/catalog/${pathPart}/${contentId}/cover/`, formData)
  return response.data
}

export async function deleteCatalogContentCover({ type, contentId }) {
  const typeToPath = {
    game: 'games',
    movie: 'movies',
    book: 'books',
    season: 'seasons',
    series: 'seasons',
  }

  const pathPart = typeToPath[type]
  if (!pathPart) {
    throw new Error('Unsupported content type for cover deletion')
  }

  const response = await http.delete(`/catalog/${pathPart}/${contentId}/cover/`)
  return response.data
}

export async function updateCatalogGame(contentId, payload) {
  const response = await http.patch(`/catalog/games/${contentId}/`, payload)
  return response.data
}

export async function updateCatalogMovie(contentId, payload) {
  const response = await http.patch(`/catalog/movies/${contentId}/`, payload)
  return response.data
}

export async function updateCatalogBook(contentId, payload) {
  const response = await http.patch(`/catalog/books/${contentId}/`, payload)
  return response.data
}

export async function updateCatalogSeason(contentId, payload) {
  const response = await http.patch(`/catalog/seasons/${contentId}/`, payload)
  return response.data
}

export async function updateCatalogSeries(contentId, payload) {
  return updateCatalogSeason(contentId, payload)
}

export async function deleteCatalogGame(contentId) {
  await http.delete(`/catalog/games/${contentId}/`)
}

export async function deleteCatalogMovie(contentId) {
  await http.delete(`/catalog/movies/${contentId}/`)
}

export async function deleteCatalogBook(contentId) {
  await http.delete(`/catalog/books/${contentId}/`)
}

export async function deleteCatalogSeason(contentId) {
  await http.delete(`/catalog/seasons/${contentId}/`)
}

export async function deleteCatalogSeries(contentId) {
  return deleteCatalogSeason(contentId)
}

export async function createCatalogRelation(payload) {
  const response = await http.post('/catalog/relations/', payload)
  return response.data
}

export async function deleteCatalogRelation(relationId) {
  await http.delete(`/catalog/relations/${relationId}/`)
}

const REFERENCE_RESOURCE_PATHS = Object.freeze({
  genres: '/catalog/genres/',
  tags: '/catalog/tags/',
  platforms: '/catalog/platforms/',
  'game-genres': '/catalog/game-genres/',
  'game-modes': '/catalog/game-modes/',
  creators: '/catalog/creators/',
  countries: '/catalog/countries/',
  credits: '/catalog/credits/',
})

function resolveReferencePath(resource) {
  const path = REFERENCE_RESOURCE_PATHS[resource]
  if (!path) {
    throw new Error(`Unsupported reference resource: ${resource}`)
  }

  return path
}

export async function fetchCatalogReferencePage({ resource, page, pageSize }) {
  const response = await http.get(resolveReferencePath(resource), {
    params: {
      page,
      page_size: pageSize,
    },
  })

  return response.data
}

export async function createCatalogReferenceItem({ resource, payload }) {
  const response = await http.post(resolveReferencePath(resource), payload)
  return response.data
}

export async function updateCatalogReferenceItem({ resource, id, payload }) {
  const response = await http.patch(`${resolveReferencePath(resource)}${id}/`, payload)
  return response.data
}

export async function deleteCatalogReferenceItem({ resource, id }) {
  await http.delete(`${resolveReferencePath(resource)}${id}/`)
}
