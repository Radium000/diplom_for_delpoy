<script setup>
import { computed } from 'vue'

const props = defineProps({
  content: {
    type: Object,
    required: true,
  },
})

const SPECIFIC_LABELS = Object.freeze({
  duration_minutes: 'Длительность (мин)',
  pages: 'Количество страниц',
  episodes_count: 'Количество эпизодов',
  episode_duration_avg: 'Средняя длительность эпизода (мин)',
  seasons_count: 'Количество сезонов',
  season_number: 'Номер сезона',
  developer: 'Разработчик',
  platforms: 'Платформы',
  platform_names: 'Платформы',
  game_genres: 'Жанры игры',
  game_modes: 'Режимы игры',
  modes: 'Режимы игры',
  mode_names: 'Режимы игры',
  developers: 'Разработчики',
  publishers: 'Издатели',
  directors: 'Режиссеры',
  authors: 'Авторы',
  series: 'Сериал',
  start_date: 'Дата начала',
  end_date: 'Дата окончания',
})

const genres = computed(() => (Array.isArray(props.content.genres) ? props.content.genres : []))
const tags = computed(() => (Array.isArray(props.content.tags) ? props.content.tags : []))
const credits = computed(() => (Array.isArray(props.content.credits) ? props.content.credits : []))
const HIDDEN_SPECIFIC_KEYS = new Set(['other_seasons', 'other seasons'])

const specificEntries = computed(() => {
  if (!props.content.specific || typeof props.content.specific !== 'object') {
    return []
  }

  return Object.entries(props.content.specific)
    .filter(([key]) => {
      const normalizedKey = String(key).toLowerCase()
      return !normalizedKey.endsWith('_id') && normalizedKey !== 'id' && !HIDDEN_SPECIFIC_KEYS.has(normalizedKey)
    })
    .map(([key, value]) => ({
      key,
      label: SPECIFIC_LABELS[String(key).toLowerCase()] || SPECIFIC_LABELS[key] || formatKeyLabel(key),
      value: formatValue(value),
    }))
})

function formatKeyLabel(key) {
  if (!key) {
    return 'Дополнительный параметр'
  }

  const normalized = String(key).replaceAll('_', ' ').trim()
  if (!normalized) {
    return 'Дополнительный параметр'
  }

  return normalized.slice(0, 1).toUpperCase() + normalized.slice(1)
}

function formatValue(value) {
  if (Array.isArray(value)) {
    if (!value.length) {
      return 'Не указано'
    }

    return value
      .map((item) => {
        if (item && typeof item === 'object') {
          return item.name || item.title || item.username || item.id || JSON.stringify(item)
        }

        return String(item)
      })
      .join(', ')
  }

  if (value && typeof value === 'object') {
    if (value.name || value.title) {
      return value.name || value.title
    }

    return JSON.stringify(value)
  }

  if (typeof value === 'boolean') {
    return value ? 'Да' : 'Нет'
  }

  if (value === null || value === undefined || value === '') {
    return 'Не указано'
  }

  return String(value)
}

function localizeCreditRole(role) {
  const map = {
    developer: 'Разработчик',
    publisher: 'Издатель',
    author: 'Автор',
    director: 'Режиссер',
    actor: 'Актер',
    composer: 'Композитор',
    producer: 'Продюсер',
    writer: 'Сценарист',
  }

  const normalized = String(role || '').trim().toLowerCase()
  return map[normalized] || role || 'Участник'
}

function creditLabel(credit) {
  return {
    creator: credit?.creator?.name || 'Неизвестный автор',
    role: localizeCreditRole(credit?.role || credit?.credit_type),
  }
}
</script>

<template>
  <div class="content-meta-section">
    <div class="content-meta-section__section">
      <p class="text-subtitle-1 font-weight-bold mb-2">Жанры</p>
      <div v-if="genres.length" class="d-flex flex-wrap ga-2 content-meta-section__section-body">
        <v-chip
          v-for="genre in genres"
          :key="genre.id || genre.name"
          size="small"
          variant="outlined"
        >
          {{ genre.name }}
        </v-chip>
      </div>
      <p v-else class="text-body-2 text-medium-emphasis content-meta-section__section-body">Жанры не указаны.</p>
    </div>

    <div class="content-meta-section__section">
      <p class="text-subtitle-1 font-weight-bold mb-2">Теги</p>
      <div v-if="tags.length" class="d-flex flex-wrap ga-2 content-meta-section__section-body">
        <v-chip
          v-for="tag in tags"
          :key="tag.id || tag.name"
          color="secondary"
          size="small"
          variant="outlined"
        >
          {{ tag.name }}
        </v-chip>
      </div>
      <p v-else class="text-body-2 text-medium-emphasis content-meta-section__section-body">Теги не указаны.</p>
    </div>

    <div class="content-meta-section__section">
      <p class="text-subtitle-1 font-weight-bold mb-2">Создатели и кредиты</p>
      <div v-if="credits.length" class="content-meta-section__credits-list content-meta-section__section-body">
        <div
          v-for="(credit, index) in credits"
          :key="credit.id || `${credit.creator?.id || 'creator'}-${index}`"
          class="content-meta-section__credit-row"
        >
          <span class="text-body-2 font-weight-medium">{{ creditLabel(credit).creator }}</span>
          <span class="text-caption text-medium-emphasis">{{ creditLabel(credit).role }}</span>
        </div>
      </div>
      <p v-else class="text-body-2 text-medium-emphasis content-meta-section__section-body">Кредиты не указаны.</p>
    </div>

    <div v-if="specificEntries.length" class="content-meta-section__specific-sections">
      <div
        v-for="entry in specificEntries"
        :key="entry.key"
        class="content-meta-section__specific-section content-meta-section__section"
      >
        <p class="text-subtitle-1 font-weight-bold mb-2">{{ entry.label }}</p>
        <p class="text-body-2 content-meta-section__section-body">{{ entry.value }}</p>
      </div>
    </div>
    <p v-else class="text-body-2 text-medium-emphasis content-meta-section__section-body">Дополнительные параметры не указаны.</p>
  </div>
</template>

<style scoped>
.content-meta-section {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.content-meta-section__section {
  padding-bottom: 10px;
  border-bottom: 1px solid rgba(var(--v-theme-on-surface), 0.08);
}

.content-meta-section__section:last-child {
  border-bottom: none;
  padding-bottom: 0;
}

.content-meta-section__section-body {
  padding-left: 8px;
}

.content-meta-section__specific-sections {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.content-meta-section__specific-section {
  display: flex;
  flex-direction: column;
}

.content-meta-section__credits-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.content-meta-section__credit-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--app-space-2);
  padding: 8px 0;
}
</style>
