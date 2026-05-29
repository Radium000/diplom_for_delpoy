<script setup>
import { reactive, watch } from 'vue'

const DEFAULT_FILTERS = Object.freeze({
  q: '',
  type: 'all',
  ordering: '-release_date',
})

const props = defineProps({
  modelValue: {
    type: Object,
    required: true,
  },
  loading: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['update:modelValue', 'apply', 'reset'])

const draft = reactive({
  q: DEFAULT_FILTERS.q,
  type: DEFAULT_FILTERS.type,
  ordering: DEFAULT_FILTERS.ordering,
})

watch(
  () => props.modelValue,
  (value) => {
    draft.q = value?.q || DEFAULT_FILTERS.q
    draft.type = value?.type || DEFAULT_FILTERS.type
    draft.ordering = value?.ordering || DEFAULT_FILTERS.ordering
  },
  { immediate: true, deep: true },
)

const typeOptions = Object.freeze([
  { title: 'Все типы', value: 'all' },
  { title: 'Книги', value: 'book' },
  { title: 'Игры', value: 'game' },
  { title: 'Фильмы', value: 'movie' },
  { title: 'Сериалы', value: 'season' },
])

const orderingOptions = Object.freeze([
  { title: 'Сначала новые', value: '-release_date' },
  { title: 'Сначала старые', value: 'release_date' },
  { title: 'Рейтинг (по убыванию)', value: '-average_rating' },
  { title: 'Рейтинг (по возрастанию)', value: 'average_rating' },
  { title: 'Оценок (по убыванию)', value: '-ratings_count' },
  { title: 'Оценок (по возрастанию)', value: 'ratings_count' },
])

function emitState() {
  emit('update:modelValue', {
    q: typeof draft.q === 'string' ? draft.q : '',
    type: draft.type || 'all',
    ordering: draft.ordering || '-release_date',
  })
}

function applyFilters() {
  emitState()
  emit('apply')
}

function resetFilters() {
  draft.q = DEFAULT_FILTERS.q
  draft.type = DEFAULT_FILTERS.type
  draft.ordering = DEFAULT_FILTERS.ordering
  emitState()
  emit('reset')
}
</script>

<template>
  <div class="manage-content-toolbar">
    <v-text-field
      v-model="draft.q"
      clearable
      density="comfortable"
      hide-details
      label="Поиск по названию"
      prepend-inner-icon="mdi-magnify"
      variant="outlined"
      @keydown.enter="applyFilters"
    />

    <v-select
      v-model="draft.type"
      :items="typeOptions"
      density="comfortable"
      hide-details
      label="Тип"
      variant="outlined"
    />

    <v-select
      v-model="draft.ordering"
      :items="orderingOptions"
      density="comfortable"
      hide-details
      label="Сортировка"
      variant="outlined"
    />

    <div class="manage-content-toolbar__actions">
      <v-btn :loading="loading" color="primary" prepend-icon="mdi-filter-check" @click="applyFilters">
        Применить
      </v-btn>
      <v-btn :disabled="loading" prepend-icon="mdi-filter-off-outline" variant="outlined" @click="resetFilters">
        Сбросить
      </v-btn>
    </div>
  </div>
</template>

<style scoped>
.manage-content-toolbar {
  display: grid;
  gap: var(--app-space-3);
}

.manage-content-toolbar__actions {
  display: flex;
  flex-wrap: wrap;
  gap: var(--app-space-2);
}
</style>
