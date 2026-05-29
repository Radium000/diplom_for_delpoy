<script setup>
import { reactive, ref, watch } from 'vue'

const RATING_MIN = 0
const RATING_MAX = 10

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

const TYPE_OPTIONS = Object.freeze([
  { title: 'Все типы', value: 'all' },
  { title: 'Игры', value: 'game' },
  { title: 'Фильмы', value: 'movie' },
  { title: 'Книги', value: 'book' },
  { title: 'Сериалы', value: 'season' },
])

const props = defineProps({
  modelValue: {
    type: Object,
    required: true,
  },
  loading: {
    type: Boolean,
    default: false,
  },
  genres: {
    type: Array,
    default: () => [],
  },
  tags: {
    type: Array,
    default: () => [],
  },
  gameGenres: {
    type: Array,
    default: () => [],
  },
  platforms: {
    type: Array,
    default: () => [],
  },
  gameModes: {
    type: Array,
    default: () => [],
  },
  creators: {
    type: Array,
    default: () => [],
  },
  countries: {
    type: Array,
    default: () => [],
  },
  referencesLoading: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['update:modelValue', 'apply', 'reset'])
const filtersExpanded = ref(false)

const draft = reactive({
  ordering: DEFAULT_FILTERS.ordering,
  type: DEFAULT_FILTERS.type,
  q: DEFAULT_FILTERS.q,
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
  ratingRange: [RATING_MIN, RATING_MAX],
})

watch(
  () => props.modelValue,
  (value) => {
    draft.ordering = value?.ordering || DEFAULT_FILTERS.ordering
    draft.type = value?.type || DEFAULT_FILTERS.type
    draft.q = value?.q || DEFAULT_FILTERS.q
    draft.genreIds = Array.isArray(value?.genreIds) ? [...value.genreIds] : []
    draft.tagIds = Array.isArray(value?.tagIds) ? [...value.tagIds] : []
    draft.gameGenreIds = Array.isArray(value?.gameGenreIds) ? [...value.gameGenreIds] : []
    draft.modeIds = Array.isArray(value?.modeIds) ? [...value.modeIds] : []
    draft.platformId = value?.platformId ?? null
    draft.countryId = value?.countryId ?? null
    draft.developerId = value?.developerId ?? null
    draft.ratingMin = value?.ratingMin ?? null
    draft.ratingMax = value?.ratingMax ?? null
    draft.durationMinutesMin = value?.durationMinutesMin ?? null
    draft.durationMinutesMax = value?.durationMinutesMax ?? null
    draft.pagesMin = value?.pagesMin ?? null
    draft.pagesMax = value?.pagesMax ?? null
    draft.episodesCountMin = value?.episodesCountMin ?? null
    draft.episodesCountMax = value?.episodesCountMax ?? null
    draft.episodeDurationAvgMin = value?.episodeDurationAvgMin ?? null
    draft.episodeDurationAvgMax = value?.episodeDurationAvgMax ?? null

    const hasRatingFilter =
      value?.ratingMin !== null &&
      value?.ratingMin !== undefined &&
      value?.ratingMax !== null &&
      value?.ratingMax !== undefined &&
      Number.isFinite(Number(value?.ratingMin)) &&
      Number.isFinite(Number(value?.ratingMax))

    draft.ratingRange = hasRatingFilter
      ? [Number(value.ratingMin), Number(value.ratingMax)]
      : [RATING_MIN, RATING_MAX]
  },
  { deep: true, immediate: true },
)

watch(
  () => draft.type,
  (type) => {
    if (type !== 'game') {
      draft.gameGenreIds = []
      draft.platformId = null
      draft.modeIds = []
      draft.developerId = null
    }

    if (type !== 'movie') {
      draft.durationMinutesMin = null
      draft.durationMinutesMax = null
    }

    if (type !== 'book') {
      draft.pagesMin = null
      draft.pagesMax = null
    }

    if (type !== 'season') {
      draft.episodesCountMin = null
      draft.episodesCountMax = null
      draft.episodeDurationAvgMin = null
      draft.episodeDurationAvgMax = null
    }
  },
)

function normalizeIds(values) {
  if (!Array.isArray(values)) {
    return []
  }

  return values
    .map((value) => Number(value))
    .filter((value) => Number.isFinite(value))
}

function normalizeNumber(value) {
  if (value === '' || value === null || value === undefined) {
    return null
  }

  const parsed = Number(value)
  return Number.isFinite(parsed) ? parsed : null
}

function emitUpdate() {
  const normalizedQuery = typeof draft.q === 'string' ? draft.q.trim() : ''
  const normalizedRange = Array.isArray(draft.ratingRange) ? draft.ratingRange : [RATING_MIN, RATING_MAX]
  const rangeMin = Number(normalizedRange[0])
  const rangeMax = Number(normalizedRange[1])
  const useRatingFilter =
    Number.isFinite(rangeMin) &&
    Number.isFinite(rangeMax) &&
    !(rangeMin === RATING_MIN && rangeMax === RATING_MAX)

  emit('update:modelValue', {
    ordering: draft.ordering,
    type: draft.type,
    q: normalizedQuery,
    genreIds: normalizeIds(draft.genreIds),
    tagIds: normalizeIds(draft.tagIds),
    gameGenreIds: normalizeIds(draft.gameGenreIds),
    modeIds: normalizeIds(draft.modeIds),
    platformId: normalizeNumber(draft.platformId),
    countryId: normalizeNumber(draft.countryId),
    developerId: normalizeNumber(draft.developerId),
    ratingMin: useRatingFilter ? rangeMin : null,
    ratingMax: useRatingFilter ? rangeMax : null,
    durationMinutesMin: normalizeNumber(draft.durationMinutesMin),
    durationMinutesMax: normalizeNumber(draft.durationMinutesMax),
    pagesMin: normalizeNumber(draft.pagesMin),
    pagesMax: normalizeNumber(draft.pagesMax),
    episodesCountMin: normalizeNumber(draft.episodesCountMin),
    episodesCountMax: normalizeNumber(draft.episodesCountMax),
    episodeDurationAvgMin: normalizeNumber(draft.episodeDurationAvgMin),
    episodeDurationAvgMax: normalizeNumber(draft.episodeDurationAvgMax),
  })
}

function applyFilters() {
  emitUpdate()
  emit('apply')
  // filtersExpanded.value = false
}

function resetFilters() {
  draft.ordering = DEFAULT_FILTERS.ordering
  draft.type = DEFAULT_FILTERS.type
  draft.q = DEFAULT_FILTERS.q
  draft.genreIds = []
  draft.tagIds = []
  draft.gameGenreIds = []
  draft.modeIds = []
  draft.platformId = null
  draft.countryId = null
  draft.developerId = null
  draft.ratingMin = null
  draft.ratingMax = null
  draft.durationMinutesMin = null
  draft.durationMinutesMax = null
  draft.pagesMin = null
  draft.pagesMax = null
  draft.episodesCountMin = null
  draft.episodesCountMax = null
  draft.episodeDurationAvgMin = null
  draft.episodeDurationAvgMax = null
  draft.ratingRange = [RATING_MIN, RATING_MAX]
  emitUpdate()
  emit('reset')
}
</script>

<template>
  <div class="catalog-toolbar">
    <v-row class="align-center" density="comfortable">
      <v-col>
        <v-text-field
          v-model="draft.q"
          :disabled="loading"
          :append-icon="filtersExpanded ? 'mdi-filter-cog' : 'mdi-filter-menu'"
          clearable
          hide-details
          label="Поиск по названию"
          prepend-inner-icon="mdi-magnify"
          variant="outlined"
          @click:append="filtersExpanded = !filtersExpanded"
          @keydown.enter="applyFilters"
        />
      </v-col>
    </v-row>

    <v-expand-transition>
      <v-card
        v-if="filtersExpanded"
        class="mt-6"
        border
        rounded="lg"
        variant="elevated"
      >
        <v-card-text class="catalog-toolbar__stack">
          <v-row class="catalog-toolbar__main-row ma-0" density="comfortable">
            <v-col cols="12" md="4">
              <div class="catalog-toolbar__type">
                <p class="text-caption mb-2">Тип произведения</p>
                <v-btn-toggle
                  v-model="draft.type"
                  :disabled="loading"
                  color="primary"
                  density="comfortable"
                  divided
                  mandatory
                  variant="outlined"
                >
                  <v-btn
                    v-for="option in TYPE_OPTIONS"
                    :key="option.value"
                    :value="option.value"
                    size="small"
                  >
                    {{ option.title }}
                  </v-btn>
                </v-btn-toggle>
              </div>
            </v-col>

            <v-col cols="12" md="4">
              <div class="catalog-toolbar__type">
                <p class="text-caption mb-2">Жанры</p>
                <v-select
                  v-model="draft.genreIds"
                  :disabled="loading || referencesLoading"
                  :items="genres"
                  class="catalog-toolbar__genre-select"
                  clearable
                  hide-details
                  density="compact"
                  item-title="name"
                  item-value="id"
                  label="Выберите жанры"
                  multiple
                  variant="outlined"
                />
              </div>
            </v-col>

            <v-col cols="12" md="4">
              <div class="catalog-toolbar__type">
                <p class="text-caption mb-2">Теги</p>
                <v-select
                  v-model="draft.tagIds"
                  :disabled="loading || referencesLoading"
                  :items="tags"
                  clearable
                  hide-details
                  density="compact"
                  item-title="name"
                  item-value="id"
                  label="Выберите теги"
                  multiple
                  variant="outlined"
                />
              </div>
            </v-col>

            <v-col cols="12" md="6">
              <v-select
                v-model="draft.countryId"
                :disabled="loading || referencesLoading"
                :items="countries"
                clearable
                density="compact"
                item-title="name"
                item-value="id"
                label="Страна"
                variant="outlined"
              />
            </v-col>

            <v-col cols="12" md="6">
              <div class="catalog-toolbar__rating">
                <p class="text-caption mb-4 catalog-toolbar__rating-label">
                  Рейтинг: {{ draft.ratingRange[0] }} - {{ draft.ratingRange[1] }}
                </p>
                <v-range-slider
                  v-model="draft.ratingRange"
                  :disabled="loading"
                  :max="RATING_MAX"
                  :min="RATING_MIN"
                  color="primary"
                  hide-details
                  step="0.1"
                />
              </div>
            </v-col>
          </v-row>

          <v-row
            v-if="draft.type === 'game'"
            class="ma-0"
            density="comfortable"
          >
            <v-col cols="12" md="3">
              <v-select
                v-model="draft.gameGenreIds"
                :disabled="loading || referencesLoading"
                :items="gameGenres"
                clearable
                density="compact"
                item-title="name"
                item-value="id"
                label="Игровые жанры"
                multiple
                variant="outlined"
              />
            </v-col>

            <v-col cols="12" md="3">
              <v-select
                v-model="draft.platformId"
                :disabled="loading || referencesLoading"
                :items="platforms"
                clearable
                density="compact"
                item-title="name"
                item-value="id"
                label="Платформа"
                variant="outlined"
              />
            </v-col>

            <v-col cols="12" md="3">
              <v-select
                v-model="draft.modeIds"
                :disabled="loading || referencesLoading"
                :items="gameModes"
                clearable
                density="compact"
                item-title="name"
                item-value="id"
                label="Режимы игры"
                multiple
                variant="outlined"
              />
            </v-col>

            <v-col cols="12" md="3">
              <v-select
                v-model="draft.developerId"
                :disabled="loading || referencesLoading"
                :items="creators"
                clearable
                density="compact"
                item-title="name"
                item-value="id"
                label="Разработчик"
                variant="outlined"
              />
            </v-col>
          </v-row>

          <v-row v-if="draft.type === 'movie'" class="ma-0" density="comfortable">
            <v-col cols="12" md="6">
              <v-text-field
                v-model="draft.durationMinutesMin"
                :disabled="loading"
                clearable
                density="compact"
                label="Длительность от (мин)"
                type="number"
                variant="outlined"
              />
            </v-col>
            <v-col cols="12" md="6">
              <v-text-field
                v-model="draft.durationMinutesMax"
                :disabled="loading"
                clearable
                density="compact"
                label="Длительность до (мин)"
                type="number"
                variant="outlined"
              />
            </v-col>
          </v-row>

          <v-row v-if="draft.type === 'book'" class="ma-0" density="comfortable">
            <v-col cols="12" md="6">
              <v-text-field
                v-model="draft.pagesMin"
                :disabled="loading"
                clearable
                density="compact"
                label="Страниц от"
                type="number"
                variant="outlined"
              />
            </v-col>
            <v-col cols="12" md="6">
              <v-text-field
                v-model="draft.pagesMax"
                :disabled="loading"
                clearable
                density="compact"
                label="Страниц до"
                type="number"
                variant="outlined"
              />
            </v-col>
          </v-row>

          <v-row v-if="draft.type === 'season'" class="ma-0" density="comfortable">
            <v-col cols="12" md="3">
              <v-text-field
                v-model="draft.episodesCountMin"
                :disabled="loading"
                clearable
                density="compact"
                label="Эпизодов от"
                type="number"
                variant="outlined"
              />
            </v-col>
            <v-col cols="12" md="3">
              <v-text-field
                v-model="draft.episodesCountMax"
                :disabled="loading"
                clearable
                density="compact"
                label="Эпизодов до"
                type="number"
                variant="outlined"
              />
            </v-col>
            <v-col cols="12" md="3">
              <v-text-field
                v-model="draft.episodeDurationAvgMin"
                :disabled="loading"
                clearable
                density="compact"
                label="Длительность эпизода от"
                type="number"
                variant="outlined"
              />
            </v-col>
            <v-col cols="12" md="3">
              <v-text-field
                v-model="draft.episodeDurationAvgMax"
                :disabled="loading"
                clearable
                density="compact"
                label="Длительность эпизода до"
                type="number"
                variant="outlined"
              />
            </v-col>
          </v-row>
        </v-card-text>

        <v-card-actions>
          <v-btn :disabled="loading" variant="text" @click="resetFilters">
            Сбросить
          </v-btn>
          <v-spacer />
          <v-btn color="primary" :disabled="loading" prepend-icon="mdi-filter-check" @click="applyFilters">
            Применить
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-expand-transition>
  </div>
</template>

<style scoped>
.catalog-toolbar__stack {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.catalog-toolbar__main-row {
  margin-bottom: var(--app-space-2);
}

.catalog-toolbar__type {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-2);
}

.catalog-toolbar__rating {
  padding-top: 0;
}

.catalog-toolbar__rating-label {
  line-height: 1.2;
}
</style>
