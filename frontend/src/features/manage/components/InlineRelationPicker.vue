<script setup>
import { computed, ref, watch } from 'vue'
import { fetchCatalogContentItems } from '@/features/catalog/api/catalogApi'

const RELATION_TYPES = Object.freeze([
  { title: 'Сиквел', value: 'sequel' },
  { title: 'Приквел', value: 'prequel' },
  { title: 'Одна вселенная', value: 'same_universe' },
  { title: 'Адаптация', value: 'adaptation' },
  { title: 'Часть франшизы', value: 'part_of_franchise' },
])

const props = defineProps({
  modelValue: {
    type: Object,
    required: true,
  },
  disabled: {
    type: Boolean,
    default: false,
  },
  excludeContentId: {
    type: Number,
    default: null,
  },
  title: {
    type: String,
    default: 'Связанное произведение (опционально)',
  },
  subtitle: {
    type: String,
    default: '',
  },
})

const emit = defineEmits(['update:modelValue'])

const search = ref('')
const loading = ref(false)
const contentOptions = ref([])
let requestId = 0

const toContentIdModel = computed({
  get: () => props.modelValue?.toContentId ?? null,
  set: (value) => {
    const toContentId = value ?? null
    const found = contentOptions.value.find((item) => Number(item?.value) === Number(toContentId))
    updateModel({
      toContentId,
      toContentTitle: found?.title || '',
      toContentSubtitle: found?.subtitle || '',
    })
  },
})

const relationTypeModel = computed({
  get: () => props.modelValue?.relationType || 'sequel',
  set: (value) => updateModel({ relationType: value || 'sequel' }),
})

function updateModel(patch) {
  emit('update:modelValue', {
    toContentId: props.modelValue?.toContentId ?? null,
    relationType: props.modelValue?.relationType || 'sequel',
    toContentTitle: props.modelValue?.toContentTitle || '',
    toContentSubtitle: props.modelValue?.toContentSubtitle || '',
    ...patch,
  })
}

async function loadContentOptions(query) {
  const current = ++requestId
  loading.value = true

  try {
    const normalized = typeof query === 'string' ? query.trim() : ''
    const data = await fetchCatalogContentItems({
      page: 1,
      pageSize: 20,
      ordering: '-release_date',
      q: normalized || undefined,
    })

    const options = Array.isArray(data?.results)
      ? data.results
          .filter((item) => {
            const id = Number(item?.id)
            return !Number.isInteger(props.excludeContentId) || id !== props.excludeContentId
          })
          .map((item) => ({
            title: `${item.title || 'Без названия'} (#${item.id})`,
            value: item.id,
            subtitle: `${item.type || 'type'}${item.release_date ? ` • ${item.release_date}` : ''}`,
          }))
      : []

    if (current === requestId) {
      contentOptions.value = options
    }
  } catch {
    if (current === requestId) {
      contentOptions.value = []
    }
  } finally {
    loading.value = false
  }
}

watch(search, (value) => {
  loadContentOptions(value)
})

watch(
  () => props.excludeContentId,
  () => {
    loadContentOptions(search.value)
  },
)

loadContentOptions('')
</script>

<template>
  <v-sheet border rounded="lg" class="pa-3">
    <div class="inline-relation-picker__head">
      <p class="inline-relation-picker__title">{{ title }}</p>
      <p v-if="subtitle" class="inline-relation-picker__subtitle">{{ subtitle }}</p>
    </div>

    <div class="inline-relation-picker__grid">
      <v-autocomplete
        v-model="toContentIdModel"
        v-model:search="search"
        :disabled="disabled"
        :items="contentOptions"
        :loading="loading"
        :menu-props="{ contentClass: 'inline-relation-picker__menu', maxWidth: 760 }"
        clearable
        hide-no-data
        item-title="title"
        item-value="value"
        label="Произведение"
        no-filter
        variant="outlined"
      >
        <template #selection="{ item }">
          <span class="inline-relation-picker__ellipsis">
            {{ item?.raw?.title || item?.title || '' }}
          </span>
        </template>

        <template #item="{ props: itemProps }">
          <v-list-item v-bind="itemProps" class="inline-relation-picker__menu-item">
            <template #title>
              <span class="inline-relation-picker__menu-title">
                {{ itemProps.title }}
              </span>
            </template>
            <template #subtitle>
              <span class="inline-relation-picker__menu-subtitle">
                {{ itemProps.subtitle }}
              </span>
            </template>
          </v-list-item>
        </template>
      </v-autocomplete>

      <v-select
        v-model="relationTypeModel"
        :disabled="disabled"
        :items="RELATION_TYPES"
        item-title="title"
        item-value="value"
        label="Тип связи"
        variant="outlined"
      />
    </div>

  </v-sheet>
</template>

<style scoped>
.inline-relation-picker__head {
  display: grid;
  gap: var(--app-space-1);
  margin-bottom: var(--app-space-3);
}

.inline-relation-picker__title {
  font-weight: 600;
}

.inline-relation-picker__subtitle {
  opacity: 0.82;
}

.inline-relation-picker__grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: var(--app-space-3);
  margin-bottom: var(--app-space-2);
}

.inline-relation-picker__ellipsis {
  display: block;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

:deep(.inline-relation-picker__menu .inline-relation-picker__menu-item .v-list-item__content) {
  min-width: 0 !important;
}

:deep(.inline-relation-picker__menu-title) {
  display: block;
  white-space: normal !important;
  overflow-wrap: anywhere !important;
  word-break: break-word !important;
}

:deep(.inline-relation-picker__menu-subtitle) {
  display: block;
  white-space: normal !important;
  overflow-wrap: anywhere !important;
  word-break: break-word !important;
}

@media (max-width: 960px) {
  .inline-relation-picker__grid {
    grid-template-columns: 1fr;
  }
}
</style>
