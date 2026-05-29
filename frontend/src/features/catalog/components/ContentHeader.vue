<script setup>
import { computed } from 'vue'
import ContentCover from '@/features/catalog/components/ContentCover.vue'
import ContentMetaSection from '@/features/catalog/components/ContentMetaSection.vue'
import RatingInput from '@/features/library/components/RatingInput.vue'
import StatusSelect from '@/features/library/components/StatusSelect.vue'
import { useSession } from '@/shared/auth/session'

const TYPE_LABELS = Object.freeze({
  game: 'Игра',
  movie: 'Фильм',
  book: 'Книга',
  season: 'Сериал',
})

const props = defineProps({
  content: {
    type: Object,
    required: true,
  },
  libraryState: {
    type: Object,
    default: () => ({
      in_library: false,
      status: null,
      rating: null,
      visibility: null,
    }),
  },
  addStatus: {
    type: String,
    default: 'planned',
  },
  addingToLibrary: {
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
  deletingFromLibrary: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits([
  'addToLibrary',
  'goToLogin',
  'update:addStatus',
  'updateLibraryStatus',
  'updateLibraryRating',
  'removeFromLibrary',
])

const { isAuthenticated } = useSession()

const typeLabel = computed(() => TYPE_LABELS[props.content.type] || props.content.type || 'Неизвестно')
const countryLabel = computed(() => {
  const country = props.content?.country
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

const averageRatingValue = computed(() => {
  const rating = props.content.average_rating
  if (typeof rating !== 'number' || Number.isNaN(rating)) {
    return 0
  }

  return Math.max(0, Math.min(10, rating))
})
const averageRatingDisplay = computed(() => {
  if (averageRatingValue.value <= 0) {
    return '0.0'
  }

  return averageRatingValue.value.toFixed(1)
})
const ratingsCountText = computed(() => `${props.content.ratings_count || 0} оценок`)

const releaseDateLabel = computed(() => props.content.release_date || 'Дата релиза не указана')
const inLibrary = computed(() => Boolean(props.libraryState?.in_library))
const localAddStatus = computed({
  get() {
    return props.addStatus || 'planned'
  },
  set(value) {
    emit('update:addStatus', value)
  },
})

function onUserRatingUpdate(value) {
  const numeric = Number(value)
  if (!numeric || numeric <= 0) {
    emit('updateLibraryRating', null)
    return
  }

  emit('updateLibraryRating', Math.min(10, Math.max(1, Math.round(numeric))))
}
</script>

<template>
  <v-row align="start" class="content-header-row" density="comfortable">
    <v-col cols="12" md="4" lg="3">
      <div class="content-header__stack content-header__stack--lg">
        <ContentCover
          :cover-url="content.cover_url || ''"
          :title="content.title"
          :type="content.type"
          :ratio="0.68"
        />

        <div class="content-header__stack content-header__stack--sm">
          <template v-if="isAuthenticated">
            <template v-if="inLibrary">
              <div class="content-header__status-select">
                <StatusSelect
                  :disabled="statusLoading || ratingLoading || deletingFromLibrary"
                  :model-value="libraryState.status || null"
                  @update:model-value="emit('updateLibraryStatus', $event)"
                />
              </div>
              <v-chip
                class="content-header__library-chip"
                color="secondary"
                prepend-icon="mdi-check-circle-outline"
                label
                variant="tonal"
              >
                Уже в медиатеке
                <template #append>
                  <v-btn
                    color="grey-darken-1"
                    :disabled="statusLoading || ratingLoading"
                    :loading="deletingFromLibrary"
                    icon="mdi-delete-outline"
                    density="compact"
                    variant="text"
                    @click.stop="emit('removeFromLibrary')"
                  />
                </template>
              </v-chip>
              <RatingInput
                :disabled="statusLoading || ratingLoading || deletingFromLibrary"
                :model-value="libraryState.rating"
                @update:model-value="emit('updateLibraryRating', $event)"
              />
            </template>

            <template v-else>
              <div class="content-header__status-select">
                <StatusSelect v-model="localAddStatus" />
              </div>

              <v-btn
                color="primary"
                :loading="addingToLibrary"
                prepend-icon="mdi-bookmark-plus-outline"
                variant="elevated"
                @click="emit('addToLibrary')"
              >
                Добавить в медиатеку
              </v-btn>
            </template>
          </template>

          <v-btn
            v-else
            color="primary"
            prepend-icon="mdi-login"
            variant="outlined"
            @click="emit('goToLogin')"
          >
            Войти для добавления
          </v-btn>
        </div>
      </div>
    </v-col>

    <v-col cols="12" md="5" lg="6">
      <div class="content-header__stack content-header__stack--lg">
        <div class="content-header__stack content-header__stack--sm">
          <h2 class="text-h4 text-wrap font-weight-bold">{{ content.title }}</h2>
          <p class="text-body-2 text-medium-emphasis">{{ releaseDateLabel }}</p>
        </div>

        <div class="d-flex flex-wrap align-center ga-2">
          <v-chip color="primary" size="small" variant="outlined">
            {{ typeLabel }}
          </v-chip>
          <v-chip v-if="countryLabel" size="small" variant="text">
            Страна: {{ countryLabel }}
          </v-chip>
          <v-chip v-if="content.year" size="small" variant="text">
            Год: {{ content.year }}
          </v-chip>
        </div>

        <p v-if="content.description" class="text-body-1 content-header__description">
          {{ content.description }}
        </p>

        <ContentMetaSection :content="content" />
      </div>
    </v-col>

    <v-col cols="12" md="3" lg="3">
      <v-sheet
        border
        rounded="lg"
        class="content-header__rating-panel pa-4"
      >
        <div class="text-display-large">
          {{ averageRatingDisplay }}
          <span class="text-title-large ms-n3">/10</span>
        </div>
        <v-rating
          color="amber-darken-2"
          :length="10"
          :size="25"
          :model-value="averageRatingValue"
          half-increments
          readonly
        />
        <p class="text-caption text-medium-emphasis">{{ ratingsCountText }}</p>
      </v-sheet>
    </v-col>
  </v-row>
</template>

<style scoped>
.content-header-row {
  margin: 0;
}

.content-header__description {
  white-space: pre-wrap;
  line-height: 1.6;
}

.content-header__stack {
  display: flex;
  flex-direction: column;
}

.content-header__stack--lg {
  gap: 16px;
}

.content-header__stack--sm {
  gap: 8px;
}

.content-header__status-select {
  min-width: min(100%, 270px);
}

.content-header__library-chip {
  width: 100%;
}

.content-header__library-chip :deep(.v-chip__content) {
  width: 100%;
  justify-content: space-between;
}

.content-header__rating-panel {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  height: 100%;
}

@media (max-width: 960px) {
  .content-header__rating-panel {
    width: 100%;
    height: auto;
  }
}
</style>
