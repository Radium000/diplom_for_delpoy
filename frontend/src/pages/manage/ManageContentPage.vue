<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import SectionCard from '@/components/ui/SectionCard.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import { fetchCatalogContentItems } from '@/features/catalog/api/catalogApi'
import { redirectIfManageForbidden } from '@/features/manage/utils/accessGuard'
import ManageContentToolbar from '@/features/manage/components/ManageContentToolbar.vue'
import ManageSectionIntro from '@/features/manage/components/ManageSectionIntro.vue'
import ManageContentTable from '@/features/manage/components/ManageContentTable.vue'

const PAGE_SIZE = 12
const router = useRouter()

const filters = reactive({
  q: '',
  type: 'all',
  ordering: '-release_date',
})

const page = ref(1)
const items = ref([])
const totalCount = ref(0)
const loading = ref(false)
const loadedOnce = ref(false)
const errorText = ref('')

const pageState = computed(() => {
  if (loading.value && !loadedOnce.value) {
    return 'loading'
  }

  if (errorText.value && !loadedOnce.value) {
    return 'error'
  }

  if (loadedOnce.value && items.value.length === 0) {
    return 'empty'
  }

  return 'success'
})

function buildRequestParams() {
  const query = typeof filters.q === 'string' ? filters.q.trim() : ''

  return {
    page: page.value,
    pageSize: PAGE_SIZE,
    ordering: filters.ordering,
    q: query || undefined,
    type: filters.type === 'all' ? undefined : filters.type,
  }
}

async function loadItems() {
  loading.value = true
  errorText.value = ''

  try {
    const data = await fetchCatalogContentItems(buildRequestParams())
    items.value = Array.isArray(data?.results) ? data.results : []
    totalCount.value = Number(data?.count) || 0
    loadedOnce.value = true
  } catch (error) {
    if (redirectIfManageForbidden({ error, router })) {
      return
    }

    errorText.value = 'Не удалось загрузить список контента для управления.'
    if (!loadedOnce.value) {
      items.value = []
      totalCount.value = 0
    }
  } finally {
    loading.value = false
  }
}

async function applyFilters() {
  page.value = 1
  await loadItems()
}

async function resetFilters() {
  filters.q = ''
  filters.type = 'all'
  filters.ordering = '-release_date'
  page.value = 1
  await loadItems()
}

watch(page, async () => {
  if (!loadedOnce.value) {
    return
  }

  await loadItems()
})

onMounted(loadItems)
</script>

<template>
  <SectionCard>
    <ManageSectionIntro
      subtitle="Поиск, фильтрация и переход к созданию/редактированию карточек произведений."
      title="Управление контентом"
    >
      <template #actions>
        <v-btn color="primary" prepend-icon="mdi-plus" to="/catalog/manage/content/new" variant="elevated">
          Добавить произведение
        </v-btn>
      </template>
    </ManageSectionIntro>

    <div class="manage-content-page__header mt-4">
      <ManageContentToolbar v-model="filters" :loading="loading" @apply="applyFilters" @reset="resetFilters" />
    </div>
  </SectionCard>

  <SectionCard>
    <StateBlock
      v-if="pageState !== 'success'"
      :message="pageState === 'error' ? errorText : undefined"
      :state="pageState"
      title="Контент"
      @retry="loadItems"
    />

    <template v-else>
      <v-alert v-if="errorText" class="mb-4" type="error" variant="tonal">
        {{ errorText }}
      </v-alert>

      <ManageContentTable
        :items="items"
        :loading="loading"
        :page="page"
        :page-size="PAGE_SIZE"
        :total-count="totalCount"
        @update:page="page = $event"
      />
    </template>
  </SectionCard>
</template>

<style scoped>
.manage-content-page__header {
  display: grid;
  gap: var(--app-space-3);
}
</style>
