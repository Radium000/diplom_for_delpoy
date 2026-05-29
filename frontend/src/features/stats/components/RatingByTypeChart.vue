<script setup>
import { computed } from 'vue'

const props = defineProps({
  data: {
    type: Object,
    default: () => ({}),
  },
  ratingsCounts: {
    type: Object,
    default: () => ({}),
  },
})

const typeOrder = Object.freeze(['movie', 'book', 'game', 'season'])
const maxRating = 10
const typeIcons = Object.freeze({
  book: 'mdi-book-open-page-variant',
  game: 'mdi-gamepad-variant',
  movie: 'mdi-movie-open',
  season: 'mdi-television-play',
})

const rows = computed(() => {
  const source = props.data || {}
  const countsSource = props.ratingsCounts || {}
  const keys = Array.from(new Set([...Object.keys(source), ...Object.keys(countsSource)]))
  const extra = keys.filter((key) => !typeOrder.includes(key)).sort()
  const ordered = [...typeOrder, ...extra]

  return ordered
    .filter(
      (key) =>
        Object.prototype.hasOwnProperty.call(source, key) ||
        Object.prototype.hasOwnProperty.call(countsSource, key),
    )
    .map((key) => {
      const value = Number(source[key])
      const ratingsCount = Number(countsSource[key]) || 0
      const rating = Number.isFinite(value) ? Math.max(0, Math.min(maxRating, value)) : null
      return {
        key,
        title: typeLabel(key),
        rating,
        ratingsCount,
        color: typeColor(key),
        icon: typeIcons[key] || 'mdi-shape-outline',
      }
    })
})

const ratedRows = computed(() => rows.value.filter((row) => row.ratingsCount > 0 && row.rating !== null))

const overallAverage = computed(() => {
  if (!ratedRows.value.length) {
    return null
  }

  const weightedTotal = ratedRows.value.reduce((sum, row) => sum + row.rating * row.ratingsCount, 0)
  const ratingsTotal = ratedRows.value.reduce((sum, row) => sum + row.ratingsCount, 0)

  if (ratingsTotal <= 0) {
    return null
  }

  return weightedTotal / ratingsTotal
})

const overallAverageDisplay = computed(() =>
  overallAverage.value === null ? '0.0' : overallAverage.value.toFixed(1),
)

function typeLabel(value) {
  const map = {
    game: 'Игры',
    movie: 'Фильмы',
    book: 'Книги',
    season: 'Сериалы',
  }

  return map[value] || value
}

function formatRating(value) {
  if (typeof value !== 'number' || Number.isNaN(value)) {
    return 'Нет оценки'
  }

  return value.toFixed(2)
}

function typeColor(value) {
  const map = {
    movie: '#2b59ff',
    book: '#00a884',
    game: '#ff6b00',
    season: '#8c4bff',
  }

  return map[value] || '#00a6c8'
}
</script>

<template>
  <v-card border rounded="lg">
    <v-card-title class="d-flex align-center justify-space-between ga-3 flex-wrap">
      <span>Средняя оценка по типам</span>

      <v-sheet border class="rating-by-type-chart__overall" rounded="lg">
        <p class="text-body-small text-medium-emphasis mb-1">Общая средняя оценка</p>
        <div class="rating-by-type-chart__overall-line">
          <v-icon color="yellow-darken-3" icon="mdi-star" size="25" />
          <div class="text-headline-small font-weight-bold">
            {{ overallAverageDisplay }}
            <span class="text-body-large text-medium-emphasis">/10</span>
          </div>
        </div>
      </v-sheet>
    </v-card-title>

    <v-divider class="mx-4" />

    <v-card-text class="mx-16">
      <div v-if="rows.length" class="rating-by-type-chart__list">
        <div v-for="(row, index) in rows" :key="`rating-${row.key}`" class="rating-by-type-chart__item">
          <div class="rating-by-type-chart__row mb-3 ga-3">
            <div class="d-flex align-center ga-3 rating-by-type-chart__label-col">
              <v-sheet border class="rating-by-type-chart__type-icon" rounded="lg">
                <v-icon :color="row.color" :icon="row.icon" size="22" />
              </v-sheet>

              <div class="d-flex flex-column justify-center">
                <span class="text-h6 font-weight-medium text-no-wrap">{{ row.title }}</span>
                <v-chip color="secondary" size="small" variant="text" class="px-0">
                  Оценок: {{ row.ratingsCount }}
                </v-chip>
              </div>
            </div>

            <div class="rating-by-type-chart__progress-col me-5">
              <v-progress-linear
                :color="row.color"
                :model-value="row.rating === null ? 0 : (row.rating / maxRating) * 100"
                bg-color="surface-variant"
                height="25"
                rounded
              />
            </div>


            <div class="text-title-large font-weight-semibold">
              {{ formatRating(row.rating) }}
              <span class="text-body-large text-medium-emphasis">/10</span>
            </div>
          </div>

          <v-divider v-if="index < rows.length - 1" class="mt-5" />
        </div>
      </div>

      <p v-else class="text-body-2 text-medium-emphasis">Нет данных</p>


    </v-card-text>
  </v-card>
</template>

<style scoped>
.rating-by-type-chart__list {
  display: grid;
  gap: var(--app-space-3);
}

.rating-by-type-chart__item {
  padding: var(--app-space-2) 0 0;
}

.rating-by-type-chart__overall {
  padding: 10px 14px;
  min-width: 170px;
  text-align: center;
}

.rating-by-type-chart__type-icon {
  width: 52px;
  height: 52px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.rating-by-type-chart__row {
  display: grid;
  grid-template-columns: 150px minmax(0, 1fr) auto;
  align-items: center;
}

.rating-by-type-chart__label-col {
  min-width: 0;
}

.rating-by-type-chart__progress-col {
  min-width: 0;
}

.rating-by-type-chart__overall-line {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}



@media (max-width: 960px) {
  .rating-by-type-chart__row {
    grid-template-columns: 1fr;
    gap: 10px;
  }
}
</style>
