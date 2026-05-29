<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, onUpdated, ref } from 'vue'
import ContentCover from '@/features/catalog/components/ContentCover.vue'
import RatingInput from '@/features/library/components/RatingInput.vue'
import StatusSelect from '@/features/library/components/StatusSelect.vue'

const TYPE_LABELS = Object.freeze({
  game: 'Игра',
  movie: 'Фильм',
  book: 'Книга',
  season: 'Сериал',
  series: 'Сериал',
})

const props = defineProps({
  item: {
    type: Object,
    required: true,
  },
  readOnly: {
    type: Boolean,
    default: false,
  },
  statusLoading: {
    type: Boolean,
    default: false,
  },
  ratingLoading: {
    type: Boolean,
    default: false,
  },
  deleting: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['openContent', 'changeStatus', 'changeRating', 'remove'])
const titleTextElement = ref(null)
const isTitleTruncated = ref(false)

const fullTitle = computed(() => props.item?.content?.title || `Запись #${props.item?.id}`)
const titleTooltip = computed(() => (isTitleTruncated.value ? fullTitle.value : false))

function typeLabel(value) {
  return TYPE_LABELS[value] || value || 'Неизвестно'
}

function statusLabel(value) {
  const map = {
    planned: 'В планах',
    in_progress: 'В процессе',
    completed: 'Завершено',
    dropped: 'Брошено',
  }

  return map[value] || 'Не указан'
}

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
  <v-card border rounded="lg" class="pa-3">
    <div class="library-item-card">
      <div
        class="library-item-card__cover-link"
        role="button"
        tabindex="0"
        @click="emit('openContent', item.content?.id)"
        @keydown.enter="emit('openContent', item.content?.id)"
        @keydown.space.prevent="emit('openContent', item.content?.id)"
      >
        <ContentCover
          :cover-url="item.content?.cover_url || ''"
          :title="item.content?.title || ''"
          :type="item.content?.type || ''"
          :ratio="0.68"
        />
      </div>

      <div class="library-item-card__main">
        <div class="library-item-card__head">
          <div class="library-item-card__title-wrap">
            <v-card-title
              v-tooltip:top="titleTooltip"
              class="pa-0 library-item-card__title-link library-item-card__title-ellipsis"
              role="button"
              tabindex="0"
              @click="emit('openContent', item.content?.id)"
              @keydown.enter="emit('openContent', item.content?.id)"
              @keydown.space.prevent="emit('openContent', item.content?.id)"
            >
              <span ref="titleTextElement" class="library-item-card__title-text">
                {{ fullTitle }}
              </span>
            </v-card-title>

            <v-card-subtitle class="pa-0">
              {{ item.content?.release_date || 'Дата релиза не указана' }}
            </v-card-subtitle>
          </div>

          <v-btn
            v-if="!readOnly"
            color="error"
            :loading="deleting"
            icon="mdi-delete-outline"
            variant="text"
            size="small"
            @click="emit('remove', item.id)"
          />
        </div>

        <div class="d-flex flex-wrap ga-2 mb-3">
          <v-chip color="primary" size="small" variant="outlined">
            Тип: {{ typeLabel(item.content?.type) }}
          </v-chip>
          <v-chip size="small" variant="text">
            Видимость: {{ item.visibility === 'private' ? 'Только друзья' : 'Публично' }}
          </v-chip>
        </div>
        <div class="library-item-card__actions">
          <template v-if="!readOnly">
          <StatusSelect
            :disabled="statusLoading || deleting"
            :model-value="item.status || null"
            @update:model-value="emit('changeStatus', { id: item.id, status: $event })"
          />
          <RatingInput
            :disabled="ratingLoading || deleting"
            :model-value="item.rating"
            @update:model-value="emit('changeRating', { id: item.id, rating: $event })"
          />
          </template>

          <template v-else>
            <v-chip prepend-icon="mdi-bookmark-outline" size="small" variant="outlined">
              Статус: {{ statusLabel(item.status) }}
            </v-chip>
            <RatingInput :disabled="true" :model-value="item.rating" />
          </template>
        </div>
      </div>
    </div>
  </v-card>
</template>

<style scoped>
.library-item-card {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  justify-content: space-between;
}

.library-item-card__cover-link {
  width: 160px;
  min-width: 104px;
}

.library-item-card__main {
  min-width: 0;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.library-item-card__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8px;
}

.library-item-card__title-wrap {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.library-item-card__cover-link,
.library-item-card__title-link {
  cursor: pointer;
}

.library-item-card__title-ellipsis {
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.library-item-card__title-text {
  display: block;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.library-item-card__actions {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 10px;
}

@media (max-width: 600px) {
  .library-item-card {
    gap: 12px;
  }

  .library-item-card__cover-link {
    width: 88px;
    min-width: 88px;
  }
}
</style>
