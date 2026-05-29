<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppPage from '@/components/ui/AppPage.vue'
import SectionCard from '@/components/ui/SectionCard.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import { useSnackbar } from '@/composables/useSnackbar'
import {
  clearReadNotifications,
  fetchNotifications,
  markAllNotificationsRead,
  markNotificationRead,
} from '@/features/notifications/api/notificationsApi'
import NotificationsList from '@/features/notifications/components/NotificationsList.vue'
import NotificationsToolbar from '@/features/notifications/components/NotificationsToolbar.vue'

const PAGE_SIZE = 20

const router = useRouter()
const { showError, showSuccess } = useSnackbar()

const items = ref([])
const totalCount = ref(0)
const nextPage = ref(1)

const pageState = ref('loading')
const pageErrorText = ref('')
const loadingMore = ref(false)
const loadMoreErrorText = ref('')
const activeFilter = ref('all')

const toolbarLoading = ref(false)
const markReadLoadingIds = ref([])

const hasNext = computed(() => nextPage.value !== null && items.value.length < totalCount.value)
const hasUnread = computed(() => items.value.some((item) => !item.is_read))
const hasRead = computed(() => items.value.some((item) => item.is_read))
const loadedCaption = computed(() => `Уведомлений загружено: ${items.value.length} из ${totalCount.value}`)

const filteredItems = computed(() => {
  if (activeFilter.value === 'unread') {
    return items.value.filter((item) => !item.is_read)
  }

  if (activeFilter.value === 'read') {
    return items.value.filter((item) => item.is_read)
  }

  return items.value
})

const filteredEmptyText = computed(() => {
  if (activeFilter.value === 'unread') {
    return 'Непрочитанных уведомлений нет.'
  }

  if (activeFilter.value === 'read') {
    return 'Прочитанных уведомлений нет.'
  }

  return 'Уведомлений пока нет.'
})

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
  return fetchNotifications({
    page,
    pageSize: PAGE_SIZE,
  })
}

async function loadFirstPage() {
  pageState.value = 'loading'
  pageErrorText.value = ''
  loadMoreErrorText.value = ''

  try {
    const data = await requestPage(1)
    items.value = Array.isArray(data?.results) ? data.results : []
    totalCount.value = Number(data?.count) || items.value.length
    nextPage.value = parseNextPage(data?.next)
    pageState.value = items.value.length > 0 ? 'success' : 'empty'
  } catch (error) {
    items.value = []
    totalCount.value = 0
    nextPage.value = null
    pageErrorText.value = error?.message || 'Не удалось загрузить уведомления.'
    pageState.value = 'error'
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

    if (nextItems.length === 0) {
      nextPage.value = null
      done?.('empty')
      return
    }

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

function setMarkReadLoading(id, loading) {
  if (loading) {
    if (!markReadLoadingIds.value.includes(id)) {
      markReadLoadingIds.value = [...markReadLoadingIds.value, id]
    }
    return
  }

  markReadLoadingIds.value = markReadLoadingIds.value.filter((value) => value !== id)
}

async function handleMarkRead(notificationId) {
  const current = items.value.find((item) => item.id === notificationId)
  if (!current || current.is_read) {
    return
  }

  setMarkReadLoading(notificationId, true)

  try {
    const updated = await markNotificationRead(notificationId)
    const isRead = typeof updated?.is_read === 'boolean' ? updated.is_read : true
    items.value = items.value.map((item) => (item.id === notificationId ? { ...item, is_read: isRead } : item))
    showSuccess('Уведомление отмечено как прочитанное.')
  } catch (error) {
    showError(error?.message || 'Не удалось отметить уведомление как прочитанное.')
  } finally {
    setMarkReadLoading(notificationId, false)
  }
}

async function handleMarkAllRead() {
  if (!hasUnread.value || toolbarLoading.value) {
    return
  }

  toolbarLoading.value = true

  try {
    const result = await markAllNotificationsRead()
    items.value = items.value.map((item) => ({ ...item, is_read: true }))

    const updatedCount = Number(result?.updated_count)
    if (Number.isFinite(updatedCount) && updatedCount > 0) {
      showSuccess(`Отмечено как прочитано: ${updatedCount}.`)
    } else {
      showSuccess('Непрочитанные уведомления отмечены как прочитанные.')
    }
  } catch (error) {
    showError(error?.message || 'Не удалось отметить уведомления как прочитанные.')
  } finally {
    toolbarLoading.value = false
  }
}

async function handleClearRead() {
  if (!hasRead.value || toolbarLoading.value) {
    return
  }

  toolbarLoading.value = true

  try {
    await clearReadNotifications()
    showSuccess('Прочитанные уведомления очищены.')
    await loadFirstPage()
  } catch (error) {
    showError(error?.message || 'Не удалось очистить прочитанные уведомления.')
  } finally {
    toolbarLoading.value = false
  }
}

function handleOpenTarget(notification) {
  if (notification?.type === 'friend_request') {
    router.push('/friends')
    return
  }

  const contentId = Number(notification?.content?.id ?? notification?.related_object_id)
  if (!Number.isInteger(contentId) || contentId <= 0) {
    return
  }

  const commentId =
    notification?.type === 'comment_reply'
      ? Number(notification?.related_object_id)
      : null

  router.push({
    path: `/catalog/${contentId}`,
    query: Number.isInteger(commentId) && commentId > 0 ? { comment: String(commentId) } : undefined,
  })
}

onMounted(loadFirstPage)
</script>

<template>
  <AppPage title="Уведомления" subtitle="Следите за запросами в друзья и управляйте состоянием уведомлений.">
    <StateBlock
      v-if="pageState !== 'success'"
      :message="pageErrorText"
      :state="pageState"
      title="Уведомления"
      @retry="loadFirstPage"
    />

    <template v-else>
      <SectionCard>
        <div class="notifications-page__header-row">
          <div>
            <p class="text-h6 font-weight-bold">Входящие уведомления</p>
            <p class="text-body-2 notifications-page__caption">{{ loadedCaption }}</p>
          </div>

          <NotificationsToolbar
            :has-read="hasRead"
            :has-unread="hasUnread"
            :loading="toolbarLoading"
            @clear-read="handleClearRead"
            @mark-all-read="handleMarkAllRead"
          />
        </div>

        <v-tabs v-model="activeFilter" class="mt-3" color="primary" density="comfortable" grow>
          <v-tab value="all">Все</v-tab>
          <v-tab value="unread">Непрочитанные</v-tab>
          <v-tab value="read">Прочитанные</v-tab>
        </v-tabs>

        <v-divider class="my-4" />

        <StateBlock
          v-if="filteredItems.length === 0"
          :message="filteredEmptyText"
          state="empty"
          title="Уведомления"
        />

        <NotificationsList
          v-else
          :has-next="hasNext"
          :items="filteredItems"
          :load-more-error="loadMoreErrorText"
          :mark-read-loading-ids="markReadLoadingIds"
          @load-more="loadNextPage"
          @mark-read="handleMarkRead"
          @open-target="handleOpenTarget"
          @retry-load-more="loadNextPage"
        />
      </SectionCard>
    </template>
  </AppPage>
</template>

<style scoped>
.notifications-page__caption {
  opacity: 0.82;
}

.notifications-page__header-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--app-space-3);
  flex-wrap: wrap;
}
</style>
