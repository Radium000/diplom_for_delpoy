<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AppPage from '@/components/ui/AppPage.vue'
import SectionCard from '@/components/ui/SectionCard.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import { fetchUserLibraryItems } from '@/features/library/api/libraryApi'
import AccessRestrictedBanner from '@/features/library/components/AccessRestrictedBanner.vue'
import LibraryList from '@/features/library/components/LibraryList.vue'
import { fetchUserPublicProfile } from '@/features/profile/api/profileApi'
import UserProfileHeader from '@/features/profile/components/UserProfileHeader.vue'
import { fetchUserStats } from '@/features/stats/api/userStatsApi'
import RatingByTypeChart from '@/features/stats/components/RatingByTypeChart.vue'
import StatsOverview from '@/features/stats/components/StatsOverview.vue'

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

const route = useRoute()
const router = useRouter()
const activeTab = ref('stats')

const profileState = ref('loading')
const profileErrorText = ref('')
const profile = ref(null)

const statsState = ref('loading')
const statsErrorText = ref('')
const stats = ref({
  by_type: {},
  by_status: {},
  average_rating_by_type: {},
  by_status_by_type: {},
  ratings_count_by_type: {},
})

const libraryItems = ref([])
const libraryTotalCount = ref(0)
const libraryNextPage = ref(1)
const libraryState = ref('loading')
const libraryErrorText = ref('')
const libraryLoadingMore = ref(false)
const libraryLoadMoreErrorText = ref('')
const activeLibraryStatusTab = ref('all')
const activeLibraryTypeFilter = ref('all')
const isLibraryInitialized = ref(false)

const viewedUserId = computed(() => {
  const value = Number(route.params.userId)
  return Number.isFinite(value) && value > 0 ? value : null
})

const pageSubtitle = computed(() => {
  if (!viewedUserId.value) {
    return 'Некорректный идентификатор пользователя.'
  }

  return 'Публичный профиль пользователя: статистика и доступная медиатека.'
})

const libraryHasNext = computed(() => libraryNextPage.value !== null)
const libraryLoadedCaption = computed(
  () => `Записей загружено: ${libraryItems.value.length} из ${libraryTotalCount.value}`,
)

function isStatsEmpty(payload) {
  return (
    Object.keys(payload?.by_type || {}).length === 0 &&
    Object.keys(payload?.by_status || {}).length === 0 &&
    Object.keys(payload?.average_rating_by_type || {}).length === 0 &&
    Object.keys(payload?.by_status_by_type || {}).length === 0
  )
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

async function requestLibraryPage(page) {
  const status = activeLibraryStatusTab.value === 'all' ? undefined : activeLibraryStatusTab.value
  const type = activeLibraryTypeFilter.value === 'all' ? undefined : activeLibraryTypeFilter.value

  return fetchUserLibraryItems({
    userId: viewedUserId.value,
    page,
    pageSize: PAGE_SIZE,
    status,
    type,
  })
}

async function loadProfile() {
  if (!viewedUserId.value) {
    profileState.value = 'error'
    profileErrorText.value = 'Некорректный ID пользователя.'
    return
  }

  profileState.value = 'loading'
  profileErrorText.value = ''

  try {
    profile.value = await fetchUserPublicProfile(viewedUserId.value)
    profileState.value = 'success'
  } catch (error) {
    profileState.value = 'error'
    profileErrorText.value = error?.message || 'Не удалось загрузить профиль пользователя.'
  }
}

async function loadStats() {
  if (!viewedUserId.value) {
    statsState.value = 'error'
    statsErrorText.value = 'Некорректный ID пользователя.'
    return
  }

  statsState.value = 'loading'
  statsErrorText.value = ''

  try {
    const response = await fetchUserStats(viewedUserId.value)
    stats.value = {
      by_type: response?.by_type || {},
      by_status: response?.by_status || {},
      average_rating_by_type: response?.average_rating_by_type || {},
      by_status_by_type: response?.by_status_by_type || {},
      ratings_count_by_type: response?.ratings_count_by_type || {},
    }
    statsState.value = isStatsEmpty(stats.value) ? 'empty' : 'success'
  } catch (error) {
    statsState.value = 'error'
    statsErrorText.value = error?.message || 'Не удалось загрузить статистику пользователя.'
  }
}

async function loadLibraryFirstPage({ preserveCurrent = false } = {}) {
  const shouldPreserve = preserveCurrent && isLibraryInitialized.value

  if (!viewedUserId.value) {
    libraryState.value = 'error'
    libraryErrorText.value = 'Некорректный ID пользователя.'
    return
  }

  if (!shouldPreserve) {
    libraryState.value = 'loading'
    libraryErrorText.value = ''
    libraryLoadMoreErrorText.value = ''
  }

  try {
    const data = await requestLibraryPage(1)
    libraryItems.value = Array.isArray(data?.results) ? data.results : []
    libraryTotalCount.value = Number(data?.count) || libraryItems.value.length
    libraryNextPage.value = parseNextPage(data?.next)
    libraryState.value = libraryItems.value.length ? 'success' : 'empty'
    isLibraryInitialized.value = true
  } catch (error) {
    if (error?.status === 403) {
      libraryItems.value = []
      libraryTotalCount.value = 0
      libraryNextPage.value = null
      libraryState.value = 'forbidden'
      return
    }

    if (shouldPreserve) {
      libraryLoadMoreErrorText.value = error?.message || 'Не удалось обновить фильтры медиатеки.'
      return
    }

    libraryErrorText.value = error?.message || 'Не удалось загрузить медиатеку пользователя.'
    libraryState.value = 'error'
    libraryItems.value = []
    libraryTotalCount.value = 0
    libraryNextPage.value = null
  }
}

async function loadLibraryNextPage(done) {
  if (!libraryHasNext.value) {
    done?.('empty')
    return
  }

  if (libraryLoadingMore.value) {
    done?.('ok')
    return
  }

  libraryLoadingMore.value = true
  libraryLoadMoreErrorText.value = ''

  try {
    const data = await requestLibraryPage(libraryNextPage.value)
    const nextItems = Array.isArray(data?.results) ? data.results : []
    libraryItems.value = [...libraryItems.value, ...nextItems]
    libraryTotalCount.value = Number(data?.count) || libraryTotalCount.value
    libraryNextPage.value = parseNextPage(data?.next)
    done?.(libraryNextPage.value ? 'ok' : 'empty')
  } catch (error) {
    libraryLoadMoreErrorText.value = error?.message || 'Не удалось загрузить следующую страницу.'
    done?.('error')
  } finally {
    libraryLoadingMore.value = false
  }
}

function retryLoadLibraryMore() {
  loadLibraryNextPage()
}

function openContent(contentId) {
  if (!contentId) {
    return
  }

  router.push(`/catalog/${contentId}`)
}

async function loadPage() {
  await Promise.all([loadProfile(), loadStats(), loadLibraryFirstPage()])
}

watch(
  () => route.params.userId,
  () => {
    loadPage()
  },
)

watch([activeLibraryStatusTab, activeLibraryTypeFilter], () => {
  if (
    activeTab.value === 'library' &&
    isLibraryInitialized.value &&
    libraryState.value !== 'loading'
  ) {
    loadLibraryFirstPage({ preserveCurrent: true })
  }
})

onMounted(loadPage)
</script>

<template>
  <AppPage title="Профиль пользователя" :subtitle="pageSubtitle">
    <StateBlock
      v-if="profileState !== 'success'"
      :message="profileErrorText"
      :state="profileState"
      title="Профиль пользователя"
      @retry="loadProfile"
    />

    <template v-else>
      <SectionCard>
        <UserProfileHeader :profile="profile" />
      </SectionCard>

      <SectionCard>
        <v-tabs v-model="activeTab" color="primary" density="comfortable" grow>
          <v-tab value="stats">Статистика</v-tab>
          <v-tab value="library">Медиатека</v-tab>
        </v-tabs>

        <v-window v-model="activeTab" class="user-profile-page__tabs-window">
          <v-window-item value="stats">
            <StateBlock
              v-if="statsState !== 'success'"
              :message="statsErrorText"
              :state="statsState"
              title="Краткая статистика"
              @retry="loadStats"
            />

            <div v-else class="user-profile-page__stats-stack">
              <StatsOverview :stats="stats" />
              <RatingByTypeChart
                :data="stats.average_rating_by_type"
                :ratings-counts="stats.ratings_count_by_type"
              />
            </div>
          </v-window-item>

          <v-window-item value="library">
            <div class="user-profile-page__library-header mb-3">
              <div class="user-profile-page__library-controls">
                <v-tabs
                  v-model="activeLibraryStatusTab"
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
                  v-model="activeLibraryTypeFilter"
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

            <v-sheet v-if="libraryState === 'forbidden'" border rounded="lg" class="pa-4">
              <AccessRestrictedBanner reason="Пользователь закрыл медиатеку. Доступ разрешен только друзьям." />
            </v-sheet>

            <StateBlock
              v-else-if="libraryState !== 'success'"
              :message="libraryErrorText"
              :state="libraryState"
              title="Медиатека пользователя"
              @retry="loadLibraryFirstPage"
            />

            <template v-else>
              <p class="text-body-2 user-profile-page__caption">{{ libraryLoadedCaption }}</p>
              <LibraryList
                :deleting-ids="[]"
                :has-next="libraryHasNext"
                :items="libraryItems"
                :load-more-error="libraryLoadMoreErrorText"
                :rating-loading-ids="[]"
                read-only
                :status-loading-ids="[]"
                @load-more="loadLibraryNextPage"
                @open-content="openContent"
                @retry-load-more="retryLoadLibraryMore"
              />
            </template>
          </v-window-item>
        </v-window>
      </SectionCard>
    </template>
  </AppPage>
</template>

<style scoped>
.user-profile-page__tabs-window {
  margin-top: var(--app-space-4);
}

.user-profile-page__stats-stack {
  display: grid;
  gap: var(--app-space-4);
}

.user-profile-page__caption {
  opacity: 0.8;
  margin-bottom: var(--app-space-4);
}

.user-profile-page__library-controls {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}
</style>
