<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, onUpdated, ref } from 'vue'
import ContentCover from '@/features/catalog/components/ContentCover.vue'

const TYPE_LABELS = Object.freeze({
  game: 'Игра',
  movie: 'Фильм',
  book: 'Книга',
  season: 'Сериал',
})

const props = defineProps({
  item: {
    type: Object,
    required: true,
  },
  fullHeight: {
    type: Boolean,
    default: true,
  },
  reason: {
    type: String,
    default: '',
  },
})

const emit = defineEmits(['open'])
const titleTextElement = ref(null)
const isTitleTruncated = ref(false)
const genresSlideGroup = ref(null)
const TYPE_ICONS = Object.freeze({
  book: 'mdi-book-open-page-variant',
  game: 'mdi-gamepad-variant',
  movie: 'mdi-movie-open',
  season: 'mdi-television-play',
})
const TYPE_ICON_COLORS = Object.freeze({
  movie: '#2b59ff',
  book: '#00a884',
  game: '#ff6b00',
  season: '#8c4bff',
})

const typeLabel = computed(() => TYPE_LABELS[props.item.type] || props.item.type || 'Неизвестно')
const ratingsCount = computed(() => Number(props.item.ratings_count) || 0)
const countryLabel = computed(() => {
  const country = props.item?.country
  if (!country) {
    return ''
  }

  if (typeof country === 'string') {
    return country
  }

  if (typeof country === 'object') {
    return country.name || ''
  }

  return ''
})

const ratingValue = computed(() => {
  const rating = props.item.average_rating
  if (typeof rating !== 'number' || Number.isNaN(rating)) {
    return null
  }

  return Math.min(10, Math.max(0, rating))
})

const ratingBadgeText = computed(() => {
  if (ratingValue.value === null) {
    return ''
  }

  return ratingValue.value.toFixed(1)
})

const showRatingBadge = computed(() => ratingValue.value !== null && ratingsCount.value > 0)

const ratingBadgeStyle = computed(() => {
  if (ratingValue.value === null) {
    return {}
  }

  const hue = (ratingValue.value / 10) * 120

  return {
    backgroundColor: `hsl(${hue} 75% 42%)`,
  }
})

const ratingLabel = computed(() => {
  const rating = props.item.average_rating
  if (typeof rating !== 'number' || Number.isNaN(rating)) {
    return 'Без оценок'
  }

  return `${rating.toFixed(1)} (${props.item.ratings_count || 0})`
})

const releaseDateLabel = computed(() => props.item.release_date || 'Дата релиза не указана')

const visibleGenres = computed(() => (Array.isArray(props.item.genres) ? props.item.genres.slice(0, 3) : []))
const titleTooltip = computed(() => (isTitleTruncated.value ? props.item.title : false))
const typeIcon = computed(() => TYPE_ICONS[props.item.type] || 'mdi-shape-outline')
const typeIconColor = computed(() => TYPE_ICON_COLORS[props.item.type] || 'primary')
const relationLabel = computed(() => {
  const value = props.item?.relation_label
  return typeof value === 'string' && value.trim() ? value.trim() : ''
})

function updateTitleTruncation() {
  const element = titleTextElement.value
  if (!element) {
    isTitleTruncated.value = false
    return
  }

  isTitleTruncated.value = element.scrollWidth > element.clientWidth
}

function onWindowResize() {
  updateTitleTruncation()
}

function resolveGenresContainer() {
  const root = genresSlideGroup.value?.$el || genresSlideGroup.value
  if (!(root instanceof HTMLElement)) {
    return null
  }

  return root.querySelector('.v-slide-group__container')
}

function scrollGenres(delta) {
  const container = resolveGenresContainer()
  if (!container) {
    return
  }

  container.scrollBy({ left: delta, behavior: 'smooth' })
}

onMounted(async () => {
  await nextTick()
  updateTitleTruncation()
  window.addEventListener('resize', onWindowResize)
})

onUpdated(() => {
  nextTick(updateTitleTruncation)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', onWindowResize)
})
</script>

<template>
  <v-card :class="['d-flex flex-column', { 'h-100': fullHeight }]" border rounded="lg">
    <div
      class="content-item-card__cover-wrap content-item-card__cover-wrap--interactive pa-3 pb-0"
      role="button"
      tabindex="0"
      @click="emit('open', item.id)"
      @keydown.enter="emit('open', item.id)"
      @keydown.space.prevent="emit('open', item.id)"
    >
      <ContentCover :cover-url="item.cover_url" :title="item.title" :type="item.type" />

      <v-chip
        v-if="showRatingBadge"
        class="content-item-card__rating-badge"
        :style="ratingBadgeStyle"
        size="small"
      >
        {{ ratingBadgeText }}
      </v-chip>

      <v-chip
        v-if="relationLabel"
        class="content-item-card__relation-badge"
        color="secondary"
        size="small"
        variant="flat"
      >
        {{ relationLabel }}
      </v-chip>

      <v-tooltip
        v-if="props.reason"
        location="left"
        max-width="220"
      >
        <template #activator="{ props: tooltipProps }">
          <v-btn
            v-bind="tooltipProps"
            class="content-item-card__reason-btn"
            color="secondary"
            density="comfortable"
            icon="mdi-information-outline"
            size="small"
            variant="flat"
          />
        </template>
        <span class="text-body-2">{{ props.reason }}</span>
      </v-tooltip>
    </div>

    <v-card-title
      v-tooltip:top="titleTooltip"
      class="content-item-card__title-link content-item-card__title-ellipsis"
      role="button"
      tabindex="0"
      @click="emit('open', item.id)"
      @keydown.enter="emit('open', item.id)"
      @keydown.space.prevent="emit('open', item.id)"
    >
      <span ref="titleTextElement" class="content-item-card__title-text">{{ item.title }}</span>
    </v-card-title>
    <v-card-text class="d-flex flex-column ga-3">
      <div class="content-item-card__meta-row">
        <div class="content-item-card__meta-box">
          <p class="text-body-2 text-medium-emphasis">{{ releaseDateLabel }}</p>
          <div class="d-flex flex-wrap ga-2">
            <v-chip color="primary" size="small" variant="outlined">
              {{ typeLabel }}
            </v-chip>
            <v-chip color="secondary" size="small" variant="text">
              Оценок: {{ ratingsCount }}
            </v-chip>
            <v-chip v-if="countryLabel" size="small" variant="text">
              Страна: {{ countryLabel }}
            </v-chip>
          </div>
        </div>

        <div class="content-item-card__type-icon-wrap">
          <v-icon
            class="content-item-card__type-icon"
            :color="typeIconColor"
            :icon="typeIcon"
            :size="54"
          />
        </div>
      </div>

      <div v-if="visibleGenres.length" class="content-item-card__genres-wrap">
        <v-slide-group
          ref="genresSlideGroup"
          class="content-item-card__genres"
          show-arrows="never"
        >
          <v-chip
            v-for="genre in visibleGenres"
            :key="genre.id || genre.name"
            class="me-2"
            color="primary"
            size="small"
            variant="tonal"
          >
            {{ genre.name }}
          </v-chip>
        </v-slide-group>

        <button
          aria-label="Прокрутить жанры влево"
          class="content-item-card__genres-hitbox content-item-card__genres-hitbox--left"
          type="button"
          @click.stop="scrollGenres(-144)"
        />
        <button
          aria-label="Прокрутить жанры вправо"
          class="content-item-card__genres-hitbox content-item-card__genres-hitbox--right"
          type="button"
          @click.stop="scrollGenres(144)"
        />
      </div>
    </v-card-text>
  </v-card>
</template>

<style scoped>
.content-item-card__cover-wrap {
  position: relative;
  width: 100%;
  border-radius: var(--app-radius-md) var(--app-radius-md) 0 0;
  overflow: hidden;
}

.content-item-card__cover-wrap--interactive {
  cursor: pointer;
}

.content-item-card__title-link {
  cursor: pointer;
}

.content-item-card__title-ellipsis {
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.content-item-card__title-text {
  display: block;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.content-item-card__rating-badge {
  position: absolute;
  top: 25px;
  left: 6px;
  color: #fff;
  font-weight: 700;
  font-size: 0.85rem;
  letter-spacing: 0;
  min-width: 46px;
  height: 30px;
  justify-content: center;
  padding-inline: 12px;
  border-radius: 8px;
}

.content-item-card__relation-badge {
  position: absolute;
  right: 6px;
  bottom: 6px;
  max-width: calc(100% - 12px);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-weight: 600;
}

.content-item-card__reason-btn {
  position: absolute;
  top: 25px;
  right: 6px;
  z-index: 3;
}

.content-item-card__meta-row {
  display: flex;
  align-items: stretch;
  justify-content: space-between;
  gap: 12px;
}

.content-item-card__meta-box {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.content-item-card__type-icon-wrap {
  display: flex;
  align-items: center;
  justify-content: center;
  min-width: 62px;
}

.content-item-card__type-icon {
  opacity: 0.6;
}

.content-item-card__genres {
  width: 100%;
}

:deep(.content-item-card__genres .v-slide-group__next),
:deep(.content-item-card__genres .v-slide-group__prev) {
  display: none;
}

.content-item-card__genres-wrap {
  position: relative;
}

.content-item-card__genres-hitbox {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 22px;
  border: 0;
  background: transparent;
  cursor: pointer;
  z-index: 2;
}

.content-item-card__genres-hitbox--left {
  left: 0;
}

.content-item-card__genres-hitbox--right {
  right: 0;
}
</style>
