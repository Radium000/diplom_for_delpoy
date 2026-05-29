<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import SectionCard from '@/components/ui/SectionCard.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import ManageSectionIntro from '@/features/manage/components/ManageSectionIntro.vue'
import {
  createCatalogRelation,
  deleteCatalogRelation,
  fetchCatalogContentItems,
  fetchContentItemDetail,
} from '@/features/catalog/api/catalogApi'
import { useSnackbar } from '@/composables/useSnackbar'
import { redirectIfManageForbidden } from '@/features/manage/utils/accessGuard'

const { showSuccess } = useSnackbar()
const router = useRouter()

const relationTypes = Object.freeze([
  { title: 'Сиквел', value: 'sequel' },
  { title: 'Приквел', value: 'prequel' },
  { title: 'Одна вселенная', value: 'same_universe' },
  { title: 'Адаптация', value: 'adaptation' },
  { title: 'Часть франшизы', value: 'part_of_franchise' },
])

const createForm = reactive({
  fromContentId: null,
  toContentId: null,
  relationType: 'sequel',
})

const sourceSearch = ref('')
const targetSearch = ref('')
const sourceItems = ref([])
const targetItems = ref([])
const sourceLoading = ref(false)
const targetLoading = ref(false)

const pageLoading = ref(false)
const pageLoadedOnce = ref(false)
const pageError = ref('')
const relationsLoading = ref(false)
const relations = ref([])
const formError = ref('')
const submitting = ref(false)
const removingIds = ref([])

let sourceRequestId = 0
let targetRequestId = 0

const pageState = computed(() => {
  if (!pageLoadedOnce.value && pageLoading.value) {
    return 'loading'
  }

  if (!pageLoadedOnce.value && pageError.value) {
    return 'error'
  }

  return 'success'
})

const selectedSourceLabel = computed(() => {
  const current = sourceItems.value.find((item) => item.value === createForm.fromContentId)
  return current?.title || (createForm.fromContentId ? `Произведение #${createForm.fromContentId}` : '')
})

const normalizedRelations = computed(() =>
  relations.value.map((relation, index) => {
    const id =
      relation?.id ??
      relation?.relation_id ??
      relation?.pk ??
      `relation-${index}`

    const relatedId =
      relation?.related_content?.id ??
      relation?.related_content_id ??
      relation?.to_content?.id ??
      relation?.to_content_id ??
      relation?.content_id ??
      null

    const title =
      relation?.related_content?.title ??
      relation?.to_content?.title ??
      relation?.to_title ??
      relation?.title ??
      (relatedId ? `Произведение #${relatedId}` : 'Связанное произведение')

    const relationType = relation?.relation_type ?? relation?.type ?? 'unknown'
    const direction = relation?.direction ?? ''

    return {
      id,
      relatedId,
      title,
      relationType,
      direction,
    }
  }),
)

function relationTypeLabel(value) {
  const match = relationTypes.find((item) => item.value === value)
  return match?.title || value || 'Связь'
}

function relationTypeLabelForDirection(value, direction) {
  const normalizedType = String(value || '').trim().toLowerCase()
  const normalizedDirection = String(direction || '').trim().toLowerCase()

  if (normalizedType === 'sequel' && normalizedDirection === 'incoming') {
    return 'Приквел'
  }

  return relationTypeLabel(normalizedType)
}

function updateRemovingId(id, enabled) {
  if (enabled) {
    if (!removingIds.value.includes(id)) {
      removingIds.value = [...removingIds.value, id]
    }
    return
  }

  removingIds.value = removingIds.value.filter((item) => item !== id)
}

async function fetchContentOptions(query, target) {
  const normalized = typeof query === 'string' ? query.trim() : ''
  const requestId = target === 'source' ? ++sourceRequestId : ++targetRequestId

  if (target === 'source') {
    sourceLoading.value = true
  } else {
    targetLoading.value = true
  }

  try {
    const data = await fetchCatalogContentItems({
      page: 1,
      pageSize: 20,
      ordering: '-release_date',
      q: normalized || undefined,
    })

    const items = Array.isArray(data?.results)
      ? data.results.map((item) => ({
          title: `${item.title || 'Без названия'} (#${item.id})`,
          value: item.id,
          subtitle: `${item.type || 'type'}${item.release_date ? ` • ${item.release_date}` : ''}`,
        }))
      : []

    if (target === 'source') {
      if (requestId === sourceRequestId) {
        sourceItems.value = items
      }
    } else if (requestId === targetRequestId) {
      targetItems.value = items
    }
  } catch (error) {
    if (redirectIfManageForbidden({ error, router })) {
      return
    }

    pageError.value = error?.message || 'Не удалось загрузить список произведений.'
  } finally {
    if (target === 'source') {
      sourceLoading.value = false
    } else {
      targetLoading.value = false
    }
  }
}

async function loadRelationsForSource() {
  if (!createForm.fromContentId) {
    relations.value = []
    return
  }

  relationsLoading.value = true
  formError.value = ''

  try {
    const data = await fetchContentItemDetail(createForm.fromContentId)
    relations.value = Array.isArray(data?.relations) ? data.relations : []
  } catch (error) {
    if (redirectIfManageForbidden({ error, router })) {
      return
    }

    formError.value = error?.message || 'Не удалось загрузить связи выбранного произведения.'
    relations.value = []
  } finally {
    relationsLoading.value = false
  }
}

function validateCreateForm() {
  const fromId = Number(createForm.fromContentId)
  const toId = Number(createForm.toContentId)

  if (!Number.isInteger(fromId) || fromId <= 0) {
    return 'Выберите исходное произведение.'
  }

  if (!Number.isInteger(toId) || toId <= 0) {
    return 'Выберите связанное произведение.'
  }

  if (fromId === toId) {
    return 'Нельзя создавать связь произведения с самим собой.'
  }

  if (!relationTypes.some((item) => item.value === createForm.relationType)) {
    return 'Выберите корректный тип связи.'
  }

  return ''
}

async function submitCreateRelation() {
  if (submitting.value) {
    return
  }

  const validationError = validateCreateForm()
  if (validationError) {
    formError.value = validationError
    return
  }

  formError.value = ''
  submitting.value = true

  try {
    await createCatalogRelation({
      from_content_id: Number(createForm.fromContentId),
      to_content_id: Number(createForm.toContentId),
      relation_type: createForm.relationType,
    })

    showSuccess('Связь создана.')
    createForm.toContentId = null
    targetSearch.value = ''
    await loadRelationsForSource()
  } catch (error) {
    if (redirectIfManageForbidden({ error, router })) {
      return
    }

    formError.value = error?.message || 'Не удалось создать связь.'
  } finally {
    submitting.value = false
  }
}

async function removeRelation(relationId) {
  const parsed = Number(relationId)
  if (!Number.isInteger(parsed) || parsed <= 0) {
    formError.value = 'Не удалось определить идентификатор связи для удаления.'
    return
  }

  updateRemovingId(parsed, true)
  formError.value = ''

  try {
    await deleteCatalogRelation(parsed)
    showSuccess('Связь удалена.')
    await loadRelationsForSource()
  } catch (error) {
    if (redirectIfManageForbidden({ error, router })) {
      return
    }

    formError.value = error?.message || 'Не удалось удалить связь.'
  } finally {
    updateRemovingId(parsed, false)
  }
}

async function loadPage() {
  pageLoading.value = true
  pageError.value = ''

  try {
    await Promise.all([fetchContentOptions('', 'source'), fetchContentOptions('', 'target')])
    pageLoadedOnce.value = true
  } catch (error) {
    if (redirectIfManageForbidden({ error, router })) {
      return
    }

    pageError.value = error?.message || 'Не удалось загрузить страницу управления связями.'
  } finally {
    pageLoading.value = false
  }
}

watch(sourceSearch, (value) => {
  fetchContentOptions(value, 'source')
})

watch(targetSearch, (value) => {
  fetchContentOptions(value, 'target')
})

watch(
  () => createForm.fromContentId,
  () => {
    loadRelationsForSource()
  },
)

onMounted(loadPage)
</script>

<template>
  <SectionCard>
    <ManageSectionIntro
      subtitle="Создавайте и удаляйте связи (`sequel`, `prequel`, `same_universe`, `adaptation`, `part_of_franchise`)."
      title="Управление связями произведений"
    />
  </SectionCard>

  <SectionCard>
    <StateBlock
      v-if="pageState !== 'success'"
      :message="pageError"
      :state="pageState"
      title="Связи произведений"
      @retry="loadPage"
    />

    <div v-else class="manage-relations-page__body">
      <v-alert v-if="formError" type="error" variant="tonal">{{ formError }}</v-alert>

      <div class="manage-relations-page__grid">
        <v-autocomplete
          v-model="createForm.fromContentId"
          v-model:search="sourceSearch"
          :items="sourceItems"
          :loading="sourceLoading"
          clearable
          item-title="title"
          item-value="value"
          label="Исходное произведение"
          no-filter
          variant="outlined"
        />

        <v-autocomplete
          v-model="createForm.toContentId"
          v-model:search="targetSearch"
          :items="targetItems"
          :loading="targetLoading"
          clearable
          item-title="title"
          item-value="value"
          label="Связанное произведение"
          no-filter
          variant="outlined"
        />
      </div>

      <div class="manage-relations-page__grid manage-relations-page__grid--compact">
        <v-select
          v-model="createForm.relationType"
          :items="relationTypes"
          item-title="title"
          item-value="value"
          label="Тип связи"
          variant="outlined"
        />
      </div>

      <div class="manage-relations-page__actions">
        <v-btn :loading="submitting" color="primary" prepend-icon="mdi-link-plus" @click="submitCreateRelation">
          Создать связь
        </v-btn>
      </div>

      <v-divider />

      <div class="manage-relations-page__list-head">
        <h3 class="manage-relations-page__list-title">Текущие связи</h3>
        <p v-if="selectedSourceLabel" class="manage-relations-page__list-subtitle">{{ selectedSourceLabel }}</p>
      </div>

      <v-alert v-if="!createForm.fromContentId" type="info" variant="tonal">
        Выберите исходное произведение, чтобы увидеть текущие связи.
      </v-alert>

      <div v-else-if="relationsLoading" class="manage-relations-page__loading">
        <v-progress-circular color="primary" indeterminate />
      </div>

      <v-alert v-else-if="normalizedRelations.length === 0" type="info" variant="tonal">
        Для выбранного произведения пока нет связей.
      </v-alert>

      <v-list v-else lines="two" variant="text">
        <v-list-item
          v-for="relation in normalizedRelations"
          :key="relation.id"
          :subtitle="`Тип связи: ${relationTypeLabelForDirection(relation.relationType, relation.direction)}`"
          :title="relation.title"
        >
          <template #append>
            <v-btn
              :loading="removingIds.includes(Number(relation.id))"
              color="error"
              size="small"
              variant="text"
              @click="removeRelation(relation.id)"
            >
              Удалить
            </v-btn>
          </template>
        </v-list-item>
      </v-list>
    </div>
  </SectionCard>
</template>

<style scoped>
.manage-relations-page__body {
  display: grid;
  gap: var(--app-space-3);
}

.manage-relations-page__grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--app-space-3);
}

.manage-relations-page__grid--compact {
  align-items: center;
}

.manage-relations-page__actions {
  display: flex;
  justify-content: flex-start;
}

.manage-relations-page__list-head {
  display: grid;
  gap: var(--app-space-1);
}

.manage-relations-page__list-title {
  font-size: 1.05rem;
  font-weight: 700;
}

.manage-relations-page__list-subtitle {
  opacity: 0.8;
}

.manage-relations-page__loading {
  display: flex;
  justify-content: center;
  padding: var(--app-space-4) 0;
}

@media (max-width: 960px) {
  .manage-relations-page__grid {
    grid-template-columns: 1fr;
  }
}
</style>
