<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppPage from '@/components/ui/AppPage.vue'
import SectionCard from '@/components/ui/SectionCard.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import { useSnackbar } from '@/composables/useSnackbar'
import {
  cancelOutgoingFriendRequest,
  fetchFriendsList,
  fetchIncomingFriendRequests,
  fetchOutgoingFriendRequests,
  fetchUsersSearch,
  removeFriend,
  respondToFriendRequest,
  sendFriendRequest,
} from '@/features/friends/api/friendsApi'
import FriendRequestsList from '@/features/friends/components/FriendRequestsList.vue'
import FriendRequestsTabs from '@/features/friends/components/FriendRequestsTabs.vue'
import FriendSearchForm from '@/features/friends/components/FriendSearchForm.vue'
import FriendsList from '@/features/friends/components/FriendsList.vue'
import FriendsTabs from '@/features/friends/components/FriendsTabs.vue'
import UserSearchResults from '@/features/friends/components/UserSearchResults.vue'

const PAGE_SIZE = 15
const router = useRouter()

const { showError, showSuccess } = useSnackbar()

const activeMainTab = ref('friends')
const activeRequestsTab = ref('incoming')

const searchQuery = ref('')
const searchTouched = ref(false)
const searchLoading = ref(false)
const searchErrorText = ref('')
const sendingRequestIds = ref([])

const removingFriendIds = ref([])
const requestActionIds = ref([])

const initialLoading = ref(true)

const friends = reactive(createListState())
const incoming = reactive(createListState())
const outgoing = reactive(createListState())
const search = reactive(createListState())

const hasAnyError = computed(
  () =>
    friends.state === 'error' ||
    incoming.state === 'error' ||
    outgoing.state === 'error',
)

const allFailed = computed(
  () =>
    friends.state === 'error' &&
    incoming.state === 'error' &&
    outgoing.state === 'error',
)

const pageState = computed(() => {
  if (initialLoading.value) {
    return 'loading'
  }

  if (allFailed.value) {
    return 'error'
  }

  return 'success'
})

const pageErrorText = computed(() => {
  if (!allFailed.value) {
    return ''
  }

  return 'Не удалось загрузить раздел друзей. Попробуйте снова.'
})

function createListState() {
  return {
    items: [],
    state: 'loading',
    errorText: '',
    totalCount: 0,
    nextPage: 1,
    loadingMore: false,
    loadMoreErrorText: '',
  }
}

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

function hasNext(listState) {
  return listState.nextPage !== null
}

async function loadFirstPage(listState, request) {
  listState.state = 'loading'
  listState.errorText = ''
  listState.loadMoreErrorText = ''

  try {
    const data = await request({ page: 1, pageSize: PAGE_SIZE })
    listState.items = Array.isArray(data?.results) ? data.results : []
    listState.totalCount = Number(data?.count) || listState.items.length
    listState.nextPage = parseNextPage(data?.next)
    listState.state = listState.items.length > 0 ? 'success' : 'empty'
  } catch (error) {
    listState.items = []
    listState.totalCount = 0
    listState.nextPage = null
    listState.errorText = error?.message || 'Не удалось загрузить список.'
    listState.state = 'error'
  }
}

async function loadNextPage(listState, request, done) {
  if (!hasNext(listState)) {
    done?.('empty')
    return
  }

  if (listState.loadingMore) {
    done?.('ok')
    return
  }

  listState.loadingMore = true
  listState.loadMoreErrorText = ''

  try {
    const data = await request({ page: listState.nextPage, pageSize: PAGE_SIZE })
    const nextItems = Array.isArray(data?.results) ? data.results : []

    const existingIds = new Set(listState.items.map((item) => item?.id))
    const freshItems = nextItems.filter((item) => !existingIds.has(item?.id))

    if (freshItems.length === 0) {
      listState.nextPage = null
      done?.('empty')
      return
    }

    listState.items = [...listState.items, ...freshItems]
    listState.totalCount = Number(data?.count) || listState.totalCount
    listState.nextPage = parseNextPage(data?.next)
    done?.(listState.nextPage ? 'ok' : 'empty')
  } catch (error) {
    listState.loadMoreErrorText = error?.message || 'Не удалось загрузить следующую страницу.'
    done?.('error')
  } finally {
    listState.loadingMore = false
  }
}

async function loadAllFirstPages() {
  initialLoading.value = true

  await Promise.all([
    loadFirstPage(friends, fetchFriendsList),
    loadFirstPage(incoming, fetchIncomingFriendRequests),
    loadFirstPage(outgoing, fetchOutgoingFriendRequests),
  ])

  initialLoading.value = false
}

function upsertLoadingId(idsRef, id, loading) {
  if (loading) {
    if (!idsRef.value.includes(id)) {
      idsRef.value = [...idsRef.value, id]
    }
    return
  }

  idsRef.value = idsRef.value.filter((value) => value !== id)
}

async function handleSearch(query) {
  const normalized = String(query || '').trim()
  searchQuery.value = normalized
  searchTouched.value = true

  if (normalized.length < 2) {
    search.state = 'empty'
    search.items = []
    search.totalCount = 0
    search.nextPage = null
    search.errorText = ''
    return
  }

  search.state = 'loading'
  search.errorText = ''
  search.loadMoreErrorText = ''
  searchLoading.value = true

  try {
    const data = await fetchUsersSearch({
      q: normalized,
      page: 1,
      pageSize: PAGE_SIZE,
    })
    search.items = Array.isArray(data?.results) ? data.results : []
    search.totalCount = Number(data?.count) || search.items.length
    search.nextPage = parseNextPage(data?.next)
    search.state = search.items.length > 0 ? 'success' : 'empty'
  } catch (error) {
    search.items = []
    search.totalCount = 0
    search.nextPage = null
    search.state = 'error'
    search.errorText = error?.message || 'Не удалось выполнить поиск пользователей.'
  } finally {
    searchLoading.value = false
  }
}

async function handleSendRequest(item) {
  const userId = Number(item?.id)
  if (!Number.isFinite(userId) || userId <= 0) {
    return
  }

  upsertLoadingId(sendingRequestIds, userId, true)
  searchErrorText.value = ''

  try {
    await sendFriendRequest({ toUsername: item.username })
    search.items = search.items.map((entry) => (
      entry.id === userId ? { ...entry, friendship_state: 'outgoing_request' } : entry
    ))
    showSuccess('Заявка в друзья отправлена.')
    await Promise.all([
      loadFirstPage(incoming, fetchIncomingFriendRequests),
      loadFirstPage(outgoing, fetchOutgoingFriendRequests),
      loadFirstPage(friends, fetchFriendsList),
    ])
  } catch (error) {
    searchErrorText.value = error?.message || 'Не удалось отправить заявку.'
    showError(searchErrorText.value)
  } finally {
    upsertLoadingId(sendingRequestIds, userId, false)
  }
}

async function handleRemoveFriend(friendUserId) {
  upsertLoadingId(removingFriendIds, friendUserId, true)

  try {
    await removeFriend(friendUserId)
    showSuccess('Пользователь удален из друзей.')
    await loadFirstPage(friends, fetchFriendsList)
  } catch (error) {
    showError(error?.message || 'Не удалось удалить пользователя из друзей.')
  } finally {
    upsertLoadingId(removingFriendIds, friendUserId, false)
  }
}

async function handleAcceptRequest(requestId) {
  upsertLoadingId(requestActionIds, requestId, true)

  try {
    await respondToFriendRequest(requestId, 'accept')
    showSuccess('Заявка принята.')
    await Promise.all([
      loadFirstPage(incoming, fetchIncomingFriendRequests),
      loadFirstPage(friends, fetchFriendsList),
    ])
  } catch (error) {
    showError(error?.message || 'Не удалось принять заявку.')
  } finally {
    upsertLoadingId(requestActionIds, requestId, false)
  }
}

async function handleRejectRequest(requestId) {
  upsertLoadingId(requestActionIds, requestId, true)

  try {
    await respondToFriendRequest(requestId, 'reject')
    showSuccess('Заявка отклонена.')
    await loadFirstPage(incoming, fetchIncomingFriendRequests)
  } catch (error) {
    showError(error?.message || 'Не удалось отклонить заявку.')
  } finally {
    upsertLoadingId(requestActionIds, requestId, false)
  }
}

async function handleCancelRequest(requestId) {
  upsertLoadingId(requestActionIds, requestId, true)

  try {
    await cancelOutgoingFriendRequest(requestId)
    showSuccess('Исходящая заявка отменена.')
    await loadFirstPage(outgoing, fetchOutgoingFriendRequests)
  } catch (error) {
    showError(error?.message || 'Не удалось отменить заявку.')
  } finally {
    upsertLoadingId(requestActionIds, requestId, false)
  }
}

function retryActiveTabLoad() {
  if (activeMainTab.value === 'friends') {
    loadFirstPage(friends, fetchFriendsList)
    return
  }

  if (activeMainTab.value === 'requests' && activeRequestsTab.value === 'incoming') {
    loadFirstPage(incoming, fetchIncomingFriendRequests)
    return
  }

  if (activeMainTab.value === 'requests') {
    loadFirstPage(outgoing, fetchOutgoingFriendRequests)
    return
  }

  handleSearch(searchQuery.value)
}

function loadMoreFriends(done) {
  loadNextPage(friends, fetchFriendsList, done)
}

function loadMoreIncoming(done) {
  loadNextPage(incoming, fetchIncomingFriendRequests, done)
}

function loadMoreOutgoing(done) {
  loadNextPage(outgoing, fetchOutgoingFriendRequests, done)
}

function loadMoreSearch(done) {
  const normalized = searchQuery.value.trim()
  if (normalized.length < 2) {
    done?.('empty')
    return
  }

  loadNextPage(
    search,
    ({ page, pageSize }) => fetchUsersSearch({ q: normalized, page, pageSize }),
    done,
  )
}

function retryLoadMoreFriends() {
  loadMoreFriends()
}

function retryLoadMoreIncoming() {
  loadMoreIncoming()
}

function retryLoadMoreOutgoing() {
  loadMoreOutgoing()
}

function retryLoadMoreSearch() {
  loadMoreSearch()
}

function openUserProfile(userId) {
  const parsed = Number(userId)
  if (!Number.isFinite(parsed) || parsed <= 0) {
    return
  }

  router.push(`/users/${parsed}`)
}

onMounted(loadAllFirstPages)
</script>

<template>
  <AppPage
    title="Друзья"
    subtitle="Просматривайте друзей, ищите пользователей по username и управляйте заявками."
  >
    <StateBlock
      v-if="pageState !== 'success'"
      :message="pageErrorText"
      :state="pageState"
      title="Раздел друзей"
      @retry="loadAllFirstPages"
    />

    <template v-else>
      <SectionCard>
        <FriendsTabs
          v-model="activeMainTab"
          :friends-count="friends.totalCount"
          :requests-count="incoming.totalCount + outgoing.totalCount"
          :search-count="search.totalCount"
        />

        <v-divider class="my-4" />

        <template v-if="activeMainTab === 'friends'">
          <StateBlock
            v-if="friends.state !== 'success'"
            :message="friends.errorText"
            :state="friends.state"
            title="Список друзей"
            @retry="retryActiveTabLoad"
          />

          <FriendsList
            v-else
            :has-next="hasNext(friends)"
            :items="friends.items"
            :load-more-error="friends.loadMoreErrorText"
            :loading-ids="removingFriendIds"
            @load-more="loadMoreFriends"
            @open-user="openUserProfile"
            @remove="handleRemoveFriend"
            @retry-load-more="retryLoadMoreFriends"
          />
        </template>

        <template v-else-if="activeMainTab === 'search'">
          <FriendSearchForm
            v-model="searchQuery"
            class="mb-4"
            :error-text="searchErrorText"
            :loading="searchLoading"
            @search="handleSearch"
          />

          <StateBlock
            v-if="!searchTouched"
            message="Введите username и нажмите «Найти», чтобы увидеть пользователей."
            state="empty"
            title="Поиск пользователей"
          />

          <StateBlock
            v-else-if="search.state !== 'success'"
            :message="search.errorText"
            :state="search.state"
            title="Поиск пользователей"
            @retry="handleSearch(searchQuery)"
          />

          <UserSearchResults
            v-else
            :has-next="hasNext(search)"
            :items="search.items"
            :load-more-error="search.loadMoreErrorText"
            :sending-ids="sendingRequestIds"
            @load-more="loadMoreSearch"
            @open-user="openUserProfile"
            @retry-load-more="retryLoadMoreSearch"
            @send-request="handleSendRequest"
          />
        </template>

        <template v-else>
          <FriendRequestsTabs
            v-model="activeRequestsTab"
            class="mb-4"
            :incoming-count="incoming.totalCount"
            :outgoing-count="outgoing.totalCount"
          />

          <template v-if="activeRequestsTab === 'incoming'">
            <StateBlock
              v-if="incoming.state !== 'success'"
              :message="incoming.errorText"
              :state="incoming.state"
              title="Входящие заявки"
              @retry="retryActiveTabLoad"
            />

            <FriendRequestsList
              v-else
              :has-next="hasNext(incoming)"
              :items="incoming.items"
              :load-more-error="incoming.loadMoreErrorText"
              :loading-ids="requestActionIds"
              mode="incoming"
              @accept="handleAcceptRequest"
              @load-more="loadMoreIncoming"
              @open-user="openUserProfile"
              @reject="handleRejectRequest"
              @retry-load-more="retryLoadMoreIncoming"
            />
          </template>

          <template v-else>
            <StateBlock
              v-if="outgoing.state !== 'success'"
              :message="outgoing.errorText"
              :state="outgoing.state"
              title="Исходящие заявки"
              @retry="retryActiveTabLoad"
            />

            <FriendRequestsList
              v-else
              :has-next="hasNext(outgoing)"
              :items="outgoing.items"
              :load-more-error="outgoing.loadMoreErrorText"
              :loading-ids="requestActionIds"
              mode="outgoing"
              @cancel="handleCancelRequest"
              @load-more="loadMoreOutgoing"
              @open-user="openUserProfile"
              @retry-load-more="retryLoadMoreOutgoing"
            />
          </template>
        </template>
      </SectionCard>
    </template>
  </AppPage>
</template>
