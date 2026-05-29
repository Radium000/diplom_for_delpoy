<script setup>
import { computed, nextTick, onActivated, onMounted, ref } from 'vue'
import { onBeforeRouteLeave, useRoute, useRouter } from 'vue-router'
import AppPage from '@/components/ui/AppPage.vue'
import SectionCard from '@/components/ui/SectionCard.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import { API_ERROR_KIND } from '@/shared/api/errors'
import {
  fetchCatalogCountries,
  fetchCatalogContentItems,
  fetchCatalogCreators,
  fetchCatalogGameGenres,
  fetchCatalogGameModes,
  fetchCatalogGenres,
  fetchCatalogPlatforms,
  fetchCatalogTags,
} from '@/features/catalog/api/catalogApi'
import CatalogToolbar from '@/features/catalog/components/CatalogToolbar.vue'
import ContentItemGrid from '@/features/catalog/components/ContentItemGrid.vue'

const PAGE_SIZE = 12
const ORDERING_OPTIONS = Object.freeze([
  { title: 'По дате релиза (новые)', value: '-release_date' },
  { title: 'По дате релиза (старые)', value: 'release_date' },
  { title: 'По рейтингу (высокий)', value: '-average_rating' },
  { title: 'По рейтингу (низкий)', value: 'average_rating' },
  { title: 'По количеству оценок (больше)', value: '-ratings_count' },
  { title: 'По количеству оценок (меньше)', value: 'ratings_count' },
])

const router = useRouter()
const route = useRoute()

defineOptions({
  name: 'CatalogListPage',
})

const DEFAULT_FILTERS = Object.freeze({
  ordering: '-release_date',
  type: 'all',
  q: '',
  genreIds: [],
  tagIds: [],
  gameGenreIds: [],
  modeIds: [],
  platformId: null,
  countryId: null,
  developerId: null,
  ratingMin: null,
  ratingMax: null,
  durationMinutesMin: null,
  durationMinutesMax: null,
  pagesMin: null,
  pagesMax: null,
  episodesCountMin: null,
  episodesCountMax: null,
  episodeDurationAvgMin: null,
  episodeDurationAvgMax: null,
})

const items = ref([])
const totalCount = ref(0)
const nextPage = ref(1)
const genres = ref([])
const tags = ref([])
const gameGenres = ref([])
const platforms = ref([])
const gameModes = ref([])
const creators = ref([])
const countries = ref([])

const initialLoading = ref(false)
const initialErrorText = ref('')
const filtersErrorText = ref('')
const loadMoreErrorText = ref('')
const loadingMore = ref(false)
const referencesLoading = ref(false)
const savedScrollY = ref(0)
const shouldRestoreScroll = ref(false)

function queryValue(value) {
  if (Array.isArray(value)) {
    return value[0] ?? ''
  }

  return value ?? ''
}

function parseStringParam(query, key, fallback = '') {
  const value = queryValue(query?.[key])
  return typeof value === 'string' ? value : fallback
}

function parseNumberParam(query, key) {
  const value = queryValue(query?.[key])

  if (value === '' || value === null || value === undefined) {
    return null
  }

  const parsed = Number(value)
  return Number.isFinite(parsed) ? parsed : null
}

function parseIdListParam(query, key) {
  const value = queryValue(query?.[key])

  if (typeof value !== 'string' || !value.trim()) {
    return []
  }

  return value
    .split(',')
    .map((item) => Number(item))
    .filter((item) => Number.isInteger(item) && item > 0)
}

function filtersFromQuery(query) {
  const ordering = parseStringParam(query, 'ordering', DEFAULT_FILTERS.ordering)
  const type = parseStringParam(query, 'type', DEFAULT_FILTERS.type)
  const allowedTypes = new Set(['all', 'game', 'movie', 'book', 'season'])
  const allowedOrderings = new Set(ORDERING_OPTIONS.map((item) => item.value))

  return {
    ...DEFAULT_FILTERS,
    ordering: allowedOrderings.has(ordering) ? ordering : DEFAULT_FILTERS.ordering,
    type: allowedTypes.has(type) ? type : DEFAULT_FILTERS.type,
    q: parseStringParam(query, 'q', DEFAULT_FILTERS.q).trim(),
    genreIds: parseIdListParam(query, 'genres'),
    tagIds: parseIdListParam(query, 'tags'),
    gameGenreIds: parseIdListParam(query, 'gameGenres'),
    modeIds: parseIdListParam(query, 'modes'),
    platformId: parseNumberParam(query, 'platform'),
    countryId: parseNumberParam(query, 'country'),
    developerId: parseNumberParam(query, 'developer'),
    ratingMin: parseNumberParam(query, 'ratingMin'),
    ratingMax: parseNumberParam(query, 'ratingMax'),
    durationMinutesMin: parseNumberParam(query, 'durationMinutesMin'),
    durationMinutesMax: parseNumberParam(query, 'durationMinutesMax'),
    pagesMin: parseNumberParam(query, 'pagesMin'),
    pagesMax: parseNumberParam(query, 'pagesMax'),
    episodesCountMin: parseNumberParam(query, 'episodesCountMin'),
    episodesCountMax: parseNumberParam(query, 'episodesCountMax'),
    episodeDurationAvgMin: parseNumberParam(query, 'episodeDurationAvgMin'),
    episodeDurationAvgMax: parseNumberParam(query, 'episodeDurationAvgMax'),
  }
}

const filters = ref(filtersFromQuery(route.query))

function appendQueryParam(query, key, value) {
  if (Array.isArray(value)) {
    if (value.length > 0) {
      query[key] = value.join(',')
    }
    return
  }

  if (value !== null && value !== undefined && value !== '') {
    query[key] = String(value)
  }
}

function filtersToQuery(value) {
  const query = {}

  if (value.ordering !== DEFAULT_FILTERS.ordering) {
    query.ordering = value.ordering
  }

  if (value.type !== DEFAULT_FILTERS.type) {
    query.type = value.type
  }

  appendQueryParam(query, 'q', value.q?.trim() || '')
  appendQueryParam(query, 'genres', value.genreIds)
  appendQueryParam(query, 'tags', value.tagIds)
  appendQueryParam(query, 'gameGenres', value.gameGenreIds)
  appendQueryParam(query, 'modes', value.modeIds)
  appendQueryParam(query, 'platform', value.platformId)
  appendQueryParam(query, 'country', value.countryId)
  appendQueryParam(query, 'developer', value.developerId)
  appendQueryParam(query, 'ratingMin', value.ratingMin)
  appendQueryParam(query, 'ratingMax', value.ratingMax)
  appendQueryParam(query, 'durationMinutesMin', value.durationMinutesMin)
  appendQueryParam(query, 'durationMinutesMax', value.durationMinutesMax)
  appendQueryParam(query, 'pagesMin', value.pagesMin)
  appendQueryParam(query, 'pagesMax', value.pagesMax)
  appendQueryParam(query, 'episodesCountMin', value.episodesCountMin)
  appendQueryParam(query, 'episodesCountMax', value.episodesCountMax)
  appendQueryParam(query, 'episodeDurationAvgMin', value.episodeDurationAvgMin)
  appendQueryParam(query, 'episodeDurationAvgMax', value.episodeDurationAvgMax)

  return query
}

function queriesEqual(left, right) {
  const leftKeys = Object.keys(left).sort()
  const rightKeys = Object.keys(right).sort()

  if (leftKeys.length !== rightKeys.length) {
    return false
  }

  return leftKeys.every((key, index) => key === rightKeys[index] && String(left[key]) === String(right[key]))
}

async function syncQueryWithFilters() {
  const nextQuery = filtersToQuery(filters.value)

  if (queriesEqual(nextQuery, route.query)) {
    return
  }

  await router.replace({ name: 'catalog', query: nextQuery })
}

const pageState = computed(() => {
  if (initialLoading.value) {
    return 'loading'
  }

  if (initialErrorText.value) {
    return 'error'
  }

  if (items.value.length === 0) {
    return 'empty'
  }

  return 'success'
})

const hasNext = computed(() => nextPage.value !== null)

const appliedCaption = computed(() => `Показано: ${items.value.length} из ${totalCount.value}`)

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

async function requestPage(page) {
  const query = filters.value.q?.trim() || undefined
  const type = filters.value.type === 'all' ? undefined : filters.value.type

  return fetchCatalogContentItems({
    ordering: filters.value.ordering,
    page,
    pageSize: PAGE_SIZE,
    q: query,
    type,
    genreIds: filters.value.genreIds,
    tagIds: filters.value.tagIds,
    gameGenreIds: filters.value.gameGenreIds,
    modeIds: filters.value.modeIds,
    platformId: filters.value.platformId,
    countryId: filters.value.countryId,
    developerId: filters.value.developerId,
    ratingMin: filters.value.ratingMin,
    ratingMax: filters.value.ratingMax,
    durationMinutesMin: filters.value.durationMinutesMin,
    durationMinutesMax: filters.value.durationMinutesMax,
    pagesMin: filters.value.pagesMin,
    pagesMax: filters.value.pagesMax,
    episodesCountMin: filters.value.episodesCountMin,
    episodesCountMax: filters.value.episodesCountMax,
    episodeDurationAvgMin: filters.value.episodeDurationAvgMin,
    episodeDurationAvgMax: filters.value.episodeDurationAvgMax,
  })
}

async function loadReferenceFilters() {
  referencesLoading.value = true

  try {
    const [genresData, tagsData, gameGenresData, platformsData, gameModesData, creatorsData, countriesData] = await Promise.all([
      fetchCatalogGenres(),
      fetchCatalogTags(),
      fetchCatalogGameGenres(),
      fetchCatalogPlatforms(),
      fetchCatalogGameModes(),
      fetchCatalogCreators(),
      fetchCatalogCountries(),
    ])

    genres.value = genresData
    tags.value = tagsData
    gameGenres.value = gameGenresData
    platforms.value = platformsData
    gameModes.value = gameModesData
    creators.value = creatorsData
    countries.value = countriesData
  } catch {
    genres.value = []
    tags.value = []
    gameGenres.value = []
    platforms.value = []
    gameModes.value = []
    creators.value = []
    countries.value = []
  } finally {
    referencesLoading.value = false
  }
}

async function loadFirstPage() {
  const previousItems = [...items.value]
  const previousTotal = totalCount.value
  const previousNext = nextPage.value

  initialLoading.value = true
  initialErrorText.value = ''
  filtersErrorText.value = ''
  loadMoreErrorText.value = ''

  try {
    const data = await requestPage(1)
    items.value = Array.isArray(data?.results) ? data.results : []
    totalCount.value = Number(data?.count) || items.value.length
    nextPage.value = parseNextPage(data?.next)
  } catch (error) {
    const isValidationError = error?.kind === API_ERROR_KIND.VALIDATION
    const fallbackMessage = isValidationError
      ? 'Некорректные значения фильтров. Исправьте поля или нажмите «Сбросить».'
      : 'Не удалось загрузить каталог.'
    const message = error?.message || fallbackMessage

    if (previousItems.length > 0) {
      items.value = previousItems
      totalCount.value = previousTotal
      nextPage.value = previousNext
      filtersErrorText.value = message
      return
    }

    initialErrorText.value = message
    items.value = []
    totalCount.value = 0
    nextPage.value = null
  } finally {
    initialLoading.value = false
  }
}

async function loadNextPage(done) {
  if (!hasNext.value) {
    done?.('empty')
    return
  }

  if (loadingMore.value || initialLoading.value) {
    done?.('ok')
    return
  }

  loadingMore.value = true
  loadMoreErrorText.value = ''

  try {
    const data = await requestPage(nextPage.value)
    const nextItems = Array.isArray(data?.results) ? data.results : []
    items.value = [...items.value, ...nextItems]
    totalCount.value = Number(data?.count) || totalCount.value
    nextPage.value = parseNextPage(data?.next)
    done?.(nextPage.value ? 'ok' : 'empty')
  } catch (error) {
    loadMoreErrorText.value = error?.message || 'Не удалось загрузить следующую страницу.'
    done?.('error')
  } finally {
    loadingMore.value = false
  }
}

function openItem(itemId) {
  router.push(`/catalog/${itemId}`)
}

async function applyFilters() {
  await syncQueryWithFilters()
  loadFirstPage()
}

async function resetFilters() {
  await syncQueryWithFilters()
  loadFirstPage()
}

function retryLoadMore() {
  loadNextPage()
}

function restoreSavedScroll() {
  if (!shouldRestoreScroll.value) {
    return
  }

  const targetScrollY = savedScrollY.value
  shouldRestoreScroll.value = false

  nextTick(() => {
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        window.scrollTo({ top: targetScrollY, behavior: 'auto' })
      })
    })
  })
}

async function syncStateFromRouteQuery() {
  const routeFilters = filtersFromQuery(route.query)

  if (queriesEqual(filtersToQuery(filters.value), filtersToQuery(routeFilters))) {
    return
  }

  filters.value = routeFilters
  await loadFirstPage()
}

onMounted(async () => {
  await Promise.all([loadReferenceFilters(), loadFirstPage()])
})

onActivated(async () => {
  if (shouldRestoreScroll.value) {
    restoreSavedScroll()
    return
  }

  await syncStateFromRouteQuery()
})

onBeforeRouteLeave((to) => {
  if (to.name === 'catalog-detail') {
    savedScrollY.value = window.scrollY
    shouldRestoreScroll.value = true
    return
  }

  savedScrollY.value = 0
  shouldRestoreScroll.value = false
})
</script>

<template>
  <AppPage title="Каталог" subtitle="Листинг произведений с сортировкой и поэтапной подгрузкой.">
    <SectionCard>
      <CatalogToolbar
        v-model="filters"
        :game-genres="gameGenres"
        :game-modes="gameModes"
        :genres="genres"
        :tags="tags"
        :loading="initialLoading || loadingMore"
        :platforms="platforms"
        :creators="creators"
        :countries="countries"
        :references-loading="referencesLoading"
        @apply="applyFilters"
        @reset="resetFilters"
      />
    </SectionCard>

    <StateBlock
      v-if="pageState !== 'success'"
      :message="initialErrorText"
      :state="pageState"
      title="Каталог"
      @retry="loadFirstPage"
    />

    <template v-else>
      <SectionCard>
        <v-alert v-if="filtersErrorText" class="mb-4" type="error" variant="tonal">
          {{ filtersErrorText }}
        </v-alert>

        <div class="catalog-page__summary d-flex flex-wrap align-center justify-space-between ga-3">
          <p class="text-body-2 catalog-page__caption">{{ appliedCaption }}</p>
          <v-select
            v-model="filters.ordering"
            :disabled="initialLoading || loadingMore"
            :items="ORDERING_OPTIONS"
            class="catalog-page__ordering"
            density="compact"
            hide-details
            item-title="title"
            item-value="value"
            label="Сортировка"
            variant="underlined"
            @update:model-value="applyFilters"
          />
        </div>

        <ContentItemGrid
          :has-next="hasNext"
          :items="items"
          :load-more-error="loadMoreErrorText"
          @load-more="loadNextPage"
          @open="openItem"
          @retry-load-more="retryLoadMore"
        />
      </SectionCard>
    </template>
  </AppPage>
</template>

<style scoped>
.catalog-page__caption {
  opacity: 0.8;
}

.catalog-page__summary {
  margin-bottom: var(--app-space-4);
}

.catalog-page__ordering {
  min-width: 220px;
  max-width: 280px;
}

.catalog-page__ordering :deep(.v-field__input),
.catalog-page__ordering :deep(.v-field-label) {
  font-size: 0.875rem;
}
</style>
