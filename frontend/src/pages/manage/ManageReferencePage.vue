<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import SectionCard from '@/components/ui/SectionCard.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import ConfirmDialog from '@/components/ui/ConfirmDialog.vue'
import ManageSectionIntro from '@/features/manage/components/ManageSectionIntro.vue'
import { redirectIfManageForbidden } from '@/features/manage/utils/accessGuard'
import {
  createCatalogReferenceItem,
  deleteCatalogReferenceItem,
  fetchCatalogContentItems,
  fetchCatalogCreators,
  fetchCatalogReferencePage,
  updateCatalogReferenceItem,
} from '@/features/catalog/api/catalogApi'

const PAGE_SIZE = 20

const CREATOR_TYPE_OPTIONS = Object.freeze([
  { title: 'Персона', value: 'person' },
  { title: 'Компания', value: 'company' },
])

const RESOURCE_CONFIG = Object.freeze({
  genres: {
    title: 'Жанры',
    subtitle: 'Справочник жанров для фильмов, сериалов, книг и игр.',
    columns: ['id', 'name'],
  },
  tags: {
    title: 'Теги',
    subtitle: 'Кросс-типовой справочник тегов для расширенной классификации контента.',
    columns: ['id', 'name'],
  },
  countries: {
    title: 'Страны',
    subtitle: 'Справочник стран происхождения произведений.',
    columns: ['id', 'name'],
  },
  platforms: {
    title: 'Платформы',
    subtitle: 'Справочник игровых платформ.',
    columns: ['id', 'name'],
  },
  'game-genres': {
    title: 'Игровые жанры',
    subtitle: 'Справочник жанров для игр.',
    columns: ['id', 'name'],
  },
  'game-modes': {
    title: 'Игровые режимы',
    subtitle: 'Справочник режимов для игр.',
    columns: ['id', 'name'],
  },
  creators: {
    title: 'Создатели',
    subtitle: 'Справочник авторов, студий и компаний.',
    columns: ['id', 'name', 'type'],
  },
  credits: {
    title: 'Кредиты',
    subtitle: 'Связи между контентом и создателями с ролью.',
    columns: ['id', 'content', 'creator', 'role'],
  },
})

const route = useRoute()
const router = useRouter()

const currentResource = computed(() => String(route.params.resource || ''))
const currentConfig = computed(() => RESOURCE_CONFIG[currentResource.value] || null)

const page = ref(1)
const items = ref([])
const totalCount = ref(0)
const listLoading = ref(false)
const loadedOnce = ref(false)
const listError = ref('')

const formDialogOpen = ref(false)
const formSaving = ref(false)
const editingItemId = ref(null)
const formError = ref('')

const deleteDialogOpen = ref(false)
const deleting = ref(false)
const deletingItem = ref(null)

const form = reactive({
  name: '',
  type: 'person',
  content: null,
  creator: null,
  role: '',
})

const creators = ref([])
const creatorsLoading = ref(false)
const contentSearch = ref('')
const contentSearchLoading = ref(false)
const contentOptions = ref([])

let contentSearchTimeoutId = null

const isCredits = computed(() => currentResource.value === 'credits')
const isCreators = computed(() => currentResource.value === 'creators')
const isSimpleNameResource = computed(
  () => !isCredits.value && !isCreators.value && Boolean(currentConfig.value),
)

const pageState = computed(() => {
  if (!currentConfig.value) {
    return 'error'
  }

  if (listLoading.value && !loadedOnce.value) {
    return 'loading'
  }

  if (listError.value && !loadedOnce.value) {
    return 'error'
  }

  if (loadedOnce.value && items.value.length === 0) {
    return 'empty'
  }

  return 'success'
})

const pageTitle = computed(() => currentConfig.value?.title || 'Справочник')
const pageSubtitle = computed(() => currentConfig.value?.subtitle || '')
const totalPages = computed(() => Math.max(1, Math.ceil((totalCount.value || 0) / PAGE_SIZE)))
const formDialogTitle = computed(() => (editingItemId.value ? 'Редактирование записи' : 'Новая запись'))

const creatorSelectItems = computed(() =>
  creators.value.map((item) => ({
    title: item.name,
    value: item.id,
  })),
)

const contentSelectItems = computed(() =>
  contentOptions.value.map((item) => ({
    title: item.title || `Произведение #${item.id}`,
    value: item.id,
    subtitle: item.type || '',
  })),
)

const tableHeaders = computed(() => {
  if (!currentConfig.value) {
    return []
  }

  const labels = {
    id: 'ID',
    name: 'Название',
    type: 'Тип',
    content: 'Контент',
    creator: 'Создатель',
    role: 'Роль',
  }

  return currentConfig.value.columns.map((column) => ({
    key: column,
    label: labels[column] || column,
  }))
})

watch(currentResource, async () => {
  page.value = 1
  resetForm()
  await Promise.all([loadItems(), loadResourceOptions()])
})

watch(page, async () => {
  if (!loadedOnce.value) {
    return
  }

  await loadItems()
})

watch(contentSearch, (value) => {
  if (!isCredits.value) {
    return
  }

  if (contentSearchTimeoutId) {
    clearTimeout(contentSearchTimeoutId)
  }

  contentSearchTimeoutId = setTimeout(async () => {
    await loadContentOptions(value)
  }, 300)
})

function resetForm() {
  editingItemId.value = null
  form.name = ''
  form.type = 'person'
  form.content = null
  form.creator = null
  form.role = ''
  formError.value = ''
}

function parseNextPage(nextUrl) {
  if (!nextUrl) {
    return null
  }

  try {
    const url = new URL(nextUrl, window.location.origin)
    const pageValue = Number(url.searchParams.get('page'))
    return Number.isFinite(pageValue) && pageValue > 0 ? pageValue : null
  } catch {
    return null
  }
}

async function loadItems() {
  if (!currentConfig.value) {
    return
  }

  listLoading.value = true
  listError.value = ''

  try {
    const data = await fetchCatalogReferencePage({
      resource: currentResource.value,
      page: page.value,
      pageSize: PAGE_SIZE,
    })

    items.value = Array.isArray(data?.results) ? data.results : []
    totalCount.value = Number(data?.count) || 0
    loadedOnce.value = true

    const nextPage = parseNextPage(data?.next)
    if (!nextPage && totalCount.value > 0 && page.value > totalPages.value) {
      page.value = totalPages.value
    }
  } catch (error) {
    if (redirectIfManageForbidden({ error, router })) {
      return
    }

    listError.value = 'Не удалось загрузить данные справочника.'
    if (!loadedOnce.value) {
      items.value = []
      totalCount.value = 0
    }
  } finally {
    listLoading.value = false
  }
}

async function loadResourceOptions() {
  if (!isCredits.value) {
    creators.value = []
    contentOptions.value = []
    return
  }

  creatorsLoading.value = true

  try {
    creators.value = await fetchCatalogCreators()
  } catch (error) {
    if (redirectIfManageForbidden({ error, router })) {
      return
    }

    creators.value = []
  } finally {
    creatorsLoading.value = false
  }

  await loadContentOptions('')
}

async function loadContentOptions(searchValue) {
  if (!isCredits.value) {
    return
  }

  contentSearchLoading.value = true

  try {
    const response = await fetchCatalogContentItems({
      page: 1,
      pageSize: 20,
      q: typeof searchValue === 'string' && searchValue.trim() ? searchValue.trim() : undefined,
    })

    contentOptions.value = Array.isArray(response?.results) ? response.results : []
  } catch (error) {
    if (redirectIfManageForbidden({ error, router })) {
      return
    }

    contentOptions.value = []
  } finally {
    contentSearchLoading.value = false
  }
}

function formatCreatorType(value) {
  return value === 'company' ? 'Компания' : 'Персона'
}

function rowDisplayValue(row, key) {
  if (key === 'type') {
    return formatCreatorType(row.type)
  }

  if (key === 'content') {
    return `#${row.content}`
  }

  if (key === 'creator') {
    return `#${row.creator}`
  }

  return row[key]
}

function startCreate() {
  resetForm()
  formDialogOpen.value = true
}

function startEdit(item) {
  editingItemId.value = item.id
  formError.value = ''

  if (isSimpleNameResource.value) {
    form.name = item.name || ''
  } else if (isCreators.value) {
    form.name = item.name || ''
    form.type = item.type || 'person'
  } else if (isCredits.value) {
    form.content = item.content ?? null
    form.creator = item.creator ?? null
    form.role = item.role || ''
  }

  formDialogOpen.value = true
}

function validatePayload(payload) {
  if (isSimpleNameResource.value) {
    return Boolean(payload.name)
  }

  if (isCreators.value) {
    return Boolean(payload.name) && ['person', 'company'].includes(payload.type)
  }

  if (isCredits.value) {
    return (
      Number.isFinite(payload.content) &&
      payload.content > 0 &&
      Number.isFinite(payload.creator) &&
      payload.creator > 0 &&
      Boolean(payload.role)
    )
  }

  return false
}

function buildPayload() {
  if (isSimpleNameResource.value) {
    return {
      name: form.name.trim(),
    }
  }

  if (isCreators.value) {
    return {
      name: form.name.trim(),
      type: form.type,
    }
  }

  return {
    content: Number(form.content),
    creator: Number(form.creator),
    role: form.role.trim(),
  }
}

async function submitForm() {
  if (!currentConfig.value) {
    return
  }

  const payload = buildPayload()

  if (!validatePayload(payload)) {
    formError.value = 'Проверьте заполнение полей формы.'
    return
  }

  formSaving.value = true
  formError.value = ''

  try {
    if (editingItemId.value) {
      await updateCatalogReferenceItem({
        resource: currentResource.value,
        id: editingItemId.value,
        payload,
      })
    } else {
      await createCatalogReferenceItem({
        resource: currentResource.value,
        payload,
      })
    }

    formDialogOpen.value = false
    resetForm()
    await loadItems()
  } catch (error) {
    if (redirectIfManageForbidden({ error, router })) {
      return
    }

    formError.value = 'Не удалось сохранить запись. Проверьте данные и попробуйте снова.'
  } finally {
    formSaving.value = false
  }
}

function openDelete(item) {
  deletingItem.value = item
  deleteDialogOpen.value = true
}

async function confirmDelete() {
  if (!deletingItem.value) {
    return
  }

  deleting.value = true

  try {
    await deleteCatalogReferenceItem({
      resource: currentResource.value,
      id: deletingItem.value.id,
    })

    deleteDialogOpen.value = false
    deletingItem.value = null
    if (items.value.length === 1 && page.value > 1) {
      page.value -= 1
    }
    await loadItems()
  } catch (error) {
    if (redirectIfManageForbidden({ error, router })) {
      return
    }

    listError.value = 'Не удалось удалить запись справочника.'
  } finally {
    deleting.value = false
  }
}

onMounted(async () => {
  await Promise.all([loadItems(), loadResourceOptions()])
})
</script>

<template>
  <SectionCard>
    <ManageSectionIntro :subtitle="pageSubtitle" :title="pageTitle">
      <template #actions>
        <v-btn color="primary" prepend-icon="mdi-plus" @click="startCreate">Добавить</v-btn>
      </template>
    </ManageSectionIntro>
  </SectionCard>

  <SectionCard>
    <StateBlock
      v-if="pageState !== 'success'"
      :message="pageState === 'error' ? listError || 'Неизвестный справочник.' : undefined"
      :state="pageState"
      title="Справочник"
      @retry="loadItems"
    />

    <template v-else>
      <v-alert v-if="listError" class="mb-4" type="error" variant="tonal">
        {{ listError }}
      </v-alert>

      <div class="manage-reference__table-wrap">
        <v-table hover>
          <thead>
            <tr>
              <th v-for="header in tableHeaders" :key="header.key" class="text-left">{{ header.label }}</th>
              <th class="text-right">Действия</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="row in items" :key="row.id">
              <td v-for="header in tableHeaders" :key="`${row.id}-${header.key}`">
                {{ rowDisplayValue(row, header.key) }}
              </td>

              <td class="text-right">
                <div class="manage-reference__row-actions">
                  <v-btn icon="mdi-pencil-outline" size="small" variant="text" @click="startEdit(row)" />
                  <v-btn icon="mdi-delete-outline" size="small" variant="text" color="error" @click="openDelete(row)" />
                </div>
              </td>
            </tr>
          </tbody>
        </v-table>
      </div>

      <div class="manage-reference__footer">
        <span class="text-body-2">Всего записей: {{ totalCount }}</span>

        <v-pagination
          :disabled="listLoading"
          :length="totalPages"
          :model-value="page"
          density="comfortable"
          rounded
          total-visible="6"
          @update:model-value="page = $event"
        />
      </div>
    </template>
  </SectionCard>

  <v-dialog v-model="formDialogOpen" max-width="620">
    <v-card rounded="lg">
      <v-card-title>{{ formDialogTitle }}</v-card-title>

      <v-card-text>
        <v-form class="manage-reference__form" @submit.prevent="submitForm">
          <v-alert v-if="formError" type="error" variant="tonal">
            {{ formError }}
          </v-alert>

          <template v-if="isSimpleNameResource">
            <v-text-field
              v-model="form.name"
              label="Название"
              density="comfortable"
              variant="outlined"
              autofocus
            />
          </template>

          <template v-else-if="isCreators">
            <v-text-field
              v-model="form.name"
              label="Название"
              density="comfortable"
              variant="outlined"
              autofocus
            />

            <v-select
              v-model="form.type"
              :items="CREATOR_TYPE_OPTIONS"
              density="comfortable"
              label="Тип создателя"
              variant="outlined"
            />
          </template>

          <template v-else-if="isCredits">
            <v-autocomplete
              v-model="form.content"
              v-model:search="contentSearch"
              :items="contentSelectItems"
              :loading="contentSearchLoading"
              density="comfortable"
              hide-no-data
              item-title="title"
              item-value="value"
              label="Произведение"
              no-filter
              variant="outlined"
            />

            <v-select
              v-model="form.creator"
              :items="creatorSelectItems"
              :loading="creatorsLoading"
              density="comfortable"
              item-title="title"
              item-value="value"
              label="Создатель"
              variant="outlined"
            />

            <v-text-field v-model="form.role" density="comfortable" label="Роль" variant="outlined" />
          </template>
        </v-form>
      </v-card-text>

      <v-card-actions class="px-6 pb-6">
        <v-spacer />
        <v-btn variant="text" :disabled="formSaving" @click="formDialogOpen = false">Отмена</v-btn>
        <v-btn color="primary" :loading="formSaving" variant="elevated" @click="submitForm">Сохранить</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>

  <ConfirmDialog
    v-model="deleteDialogOpen"
    title="Удалить запись"
    :text="`Запись #${deletingItem?.id} будет удалена без возможности восстановления.`"
    confirm-text="Удалить"
    :loading="deleting"
    danger
    @confirm="confirmDelete"
    @cancel="deletingItem = null"
  />
</template>

<style scoped>
.manage-reference__table-wrap {
  overflow-x: auto;
}

.manage-reference__row-actions {
  display: inline-flex;
  align-items: center;
  justify-content: flex-end;
  gap: 2px;
}

.manage-reference__footer {
  margin-top: var(--app-space-3);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--app-space-3);
  flex-wrap: wrap;
}

.manage-reference__form {
  display: grid;
  gap: var(--app-space-3);
}
</style>
