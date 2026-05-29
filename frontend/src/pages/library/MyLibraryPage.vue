<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import AppPage from '@/components/ui/AppPage.vue'
import ConfirmDialog from '@/components/ui/ConfirmDialog.vue'
import SectionCard from '@/components/ui/SectionCard.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import { useSnackbar } from '@/composables/useSnackbar'
import { fetchMe } from '@/features/auth/api/authApi'
import { deleteUserLibraryItem, fetchUserLibraryItems, updateUserItemRating, updateUserItemStatus } from '@/features/library/api/libraryApi'
import LibraryList from '@/features/library/components/LibraryList.vue'

const PAGE_SIZE = 15
const STATUS_TAB_ITEMS = Object.freeze([
  { value: 'all', title: 'Все' },
  { value: 'planned', title: 'В планах' },
  { value: 'in_progress', title: 'В процессе' },
  { value: 'completed', title: 'Завершено' },
  { value: 'dropped', title: 'Брошено' },
])
const TYPE_FILTER_ITEMS = Object.freeze([
  { value: 'all', title: 'Все типы' },
  { value: 'book', title: 'Книги' },
  { value: 'movie', title: 'Фильмы' },
  { value: 'game', title: 'Игры' },
  { value: 'season', title: 'Сериалы' },
])

const router = useRouter()
const { showError, showSuccess } = useSnackbar()

const myUserId = ref(null)

const items = ref([])
const totalCount = ref(0)
const nextPage = ref(1)
const activeStatusTab = ref('all')
const activeTypeFilter = ref('all')

const pageState = ref('loading')
const pageErrorText = ref('')
const loadingMore = ref(false)
const loadMoreErrorText = ref('')

const statusLoadingIds = ref([])
const ratingLoadingIds = ref([])
const deletingIds = ref([])
const isInitialized = ref(false)

const deleteDialogOpen = ref(false)
const pendingDeleteId = ref(null)

const hasNext = computed(() => nextPage.value !== null)
const loadedCaption = computed(() => `Записей загружено: ${items.value.length} из ${totalCount.value}`)

function parseNextPage(nextUrl) {
  if (!nextUrl) {
    return null
  }

  try {
    const url = new URL(nextUrl, window.location.origin)
    const pageParam = Number(url.searchParams.get('page'))
    return Number.isFinite(pageParam) && pageParam > 0 ? pageParam : null
  } catch {
    return null
  }
}

async function requestPage(page) {
  const status = activeStatusTab.value === 'all' ? undefined : activeStatusTab.value
  const type = activeTypeFilter.value === 'all' ? undefined : activeTypeFilter.value

  return fetchUserLibraryItems({
    userId: myUserId.value,
    page,
    pageSize: PAGE_SIZE,
    status,
    type,
  })
}

function replaceItemById(itemId, patch) {
  items.value = items.value.map((item) => {
    if (item.id !== itemId) {
      return item
    }

    return {
      ...item,
      ...patch,
    }
  })
}

async function resolveMyUserId() {
  const me = await fetchMe()
  if (typeof me?.id === 'number' && me.id > 0) {
    myUserId.value = me.id
    return
  }

  throw new Error('Не удалось определить ID текущего пользователя.')
}

async function loadFirstPage({ preserveCurrent = false } = {}) {
  const shouldPreserve = preserveCurrent && isInitialized.value

  if (!shouldPreserve) {
    pageState.value = 'loading'
    pageErrorText.value = ''
    loadMoreErrorText.value = ''
  }

  try {
    await resolveMyUserId()

    const data = await requestPage(1)
    items.value = Array.isArray(data?.results) ? data.results : []
    totalCount.value = Number(data?.count) || items.value.length
    nextPage.value = parseNextPage(data?.next)
    pageState.value = items.value.length ? 'success' : 'empty'
    isInitialized.value = true
  } catch (error) {
    if (shouldPreserve) {
      showError(error?.message || 'Не удалось обновить вкладку медиатеки.')
      return
    }

    pageErrorText.value = error?.message || 'Не удалось загрузить медиатеку.'
    pageState.value = 'error'
    items.value = []
    totalCount.value = 0
    nextPage.value = null
  }
}

async function loadNextPage(done) {
  if (!hasNext.value) {
    done?.('empty')
    return
  }

  if (loadingMore.value) {
    done?.('ok')
    return
  }

  loadingMore.value = true
  loadMoreErrorText.value = ''

  try {
    const data = await requestPage(nextPage.value)
    const nextItems = Array.isArray(data?.results) ? data.results : []
    items.value = [...items.value, ...nextItems]
    totalCount.value = Number(data?.count) || totalCount.value
    nextPage.value = parseNextPage(data?.next)
    done?.(nextPage.value ? 'ok' : 'empty')
  } catch (error) {
    loadMoreErrorText.value = error?.message || 'Не удалось загрузить следующую страницу.'
    done?.('error')
  } finally {
    loadingMore.value = false
  }
}

function retryLoadMore() {
  loadNextPage()
}

function openContent(contentId) {
  if (!contentId) {
    return
  }

  router.push(`/catalog/${contentId}`)
}

async function handleChangeStatus({ id, status }) {
  const currentItem = items.value.find((item) => item.id === id)
  if (!currentItem || !status || currentItem.status === status) {
    return
  }

  const previousStatus = currentItem.status
  statusLoadingIds.value = [...statusLoadingIds.value, id]
  replaceItemById(id, { status })

  try {
    const updated = await updateUserItemStatus(id, status)
    replaceItemById(id, { status: updated?.status || status })
    showSuccess('Статус обновлен.')
  } catch (error) {
    replaceItemById(id, { status: previousStatus })
    showError(error?.message || 'Не удалось обновить статус.')
  } finally {
    statusLoadingIds.value = statusLoadingIds.value.filter((value) => value !== id)
  }
}

async function handleChangeRating({ id, rating }) {
  const currentItem = items.value.find((item) => item.id === id)
  if (!currentItem || currentItem.rating === rating) {
    return
  }

  const previousRating = currentItem.rating
  ratingLoadingIds.value = [...ratingLoadingIds.value, id]
  replaceItemById(id, { rating })

  try {
    const updated = await updateUserItemRating(id, rating)
    replaceItemById(id, { rating: typeof updated?.rating === 'number' ? updated.rating : null })
    showSuccess('Оценка обновлена.')
  } catch (error) {
    replaceItemById(id, { rating: previousRating })
    showError(error?.message || 'Не удалось обновить оценку.')
  } finally {
    ratingLoadingIds.value = ratingLoadingIds.value.filter((value) => value !== id)
  }
}

function requestRemove(itemId) {
  pendingDeleteId.value = itemId
  deleteDialogOpen.value = true
}

async function confirmRemove() {
  if (!pendingDeleteId.value) {
    deleteDialogOpen.value = false
    return
  }

  const id = pendingDeleteId.value
  deletingIds.value = [...deletingIds.value, id]

  try {
    await deleteUserLibraryItem(id)
    items.value = items.value.filter((item) => item.id !== id)
    totalCount.value = Math.max(0, totalCount.value - 1)
    if (items.value.length === 0 && pageState.value === 'success') {
      pageState.value = 'empty'
    }
    showSuccess('Запись удалена из медиатеки.')
  } catch (error) {
    showError(error?.message || 'Не удалось удалить запись.')
  } finally {
    deletingIds.value = deletingIds.value.filter((value) => value !== id)
    pendingDeleteId.value = null
    deleteDialogOpen.value = false
  }
}

onMounted(loadFirstPage)

watch([activeStatusTab, activeTypeFilter], () => {
  if (isInitialized.value && pageState.value !== 'loading') {
    loadFirstPage({ preserveCurrent: true })
  }
})
</script>

<template>
  <AppPage title="Моя медиатека" subtitle="Управляйте статусами, оценками и списком ваших записей.">
    <StateBlock
      v-if="!isInitialized"
      :message="pageErrorText"
      :state="pageState"
      title="Моя медиатека"
      @retry="loadFirstPage"
    />

    <template v-else>
      <SectionCard>
        <div class="my-library-page__header">
          <div class="my-library-page__controls">
            <v-tabs
              v-model="activeStatusTab"
              color="primary"
              density="comfortable"
              show-arrows
            >
              <v-tab
                v-for="tab in STATUS_TAB_ITEMS"
                :key="tab.value"
                :value="tab.value"
              >
                {{ tab.title }}
              </v-tab>
            </v-tabs>

            <v-btn-toggle
              v-model="activeTypeFilter"
              color="primary"
              density="compact"
              mandatory
              variant="outlined"
            >
              <v-btn
                v-for="item in TYPE_FILTER_ITEMS"
                :key="item.value"
                :value="item.value"
              >
                {{ item.title }}
              </v-btn>
            </v-btn-toggle>
          </div>

        </div>
 <v-divider class="my-4" />

        <div class="my-library-page__list-area">
          <LibraryList
            v-if="pageState === 'success'"
            :deleting-ids="deletingIds"
            :has-next="hasNext"
            :items="items"
            :load-more-error="loadMoreErrorText"
            :rating-loading-ids="ratingLoadingIds"
            :read-only="false"
            :status-loading-ids="statusLoadingIds"
            @change-rating="handleChangeRating"
            @change-status="handleChangeStatus"
            @load-more="loadNextPage"
            @open-content="openContent"
            @remove="requestRemove"
            @retry-load-more="retryLoadMore"
          />

          <div v-else-if="pageState === 'loading'" class="my-library-page__loading">
            <v-progress-circular
              color="primary"
              indeterminate
              :size="72"
              :width="7"
            />
          </div>

          <StateBlock
            v-else-if="pageState === 'empty'"
            state="empty"
            title="Моя медиатека"
            message="В этой вкладке пока нет записей."
          />

          <StateBlock
            v-else
            :message="pageErrorText"
            state="error"
            title="Моя медиатека"
            @retry="loadFirstPage"
          />
        </div>
      </SectionCard>
    </template>

    <ConfirmDialog
      v-model="deleteDialogOpen"
      confirm-text="Удалить"
      danger
      text="Удалить эту запись из вашей медиатеки?"
      title="Подтверждение удаления"
      @confirm="confirmRemove"
    />
  </AppPage>
</template>

<style scoped>
.my-library-page__header {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.my-library-page__controls {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}

.my-library-page__list-area {
  margin-top: 12px;
}

.my-library-page__caption {
  opacity: 0.8;
}

.my-library-page__loading {
  min-height: 460px;
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>
