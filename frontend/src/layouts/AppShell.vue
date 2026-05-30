<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ROLES } from '@/shared/auth/roles'
import { useSession } from '@/shared/auth/session'
import { useUiTheme } from '@/composables/useUiTheme'
import { useSnackbar } from '@/composables/useSnackbar'
import { fetchMe } from '@/features/auth/api/authApi'
import { fetchNotifications, fetchUnreadNotificationsCount } from '@/features/notifications/api/notificationsApi'
import PageErrorBoundary from '@/components/ui/PageErrorBoundary.vue'

const REVIEWER_INFO_STORAGE_KEY = 'mediahub:reviewer-info-seen'

const mobileMenuOpen = ref(false)
const reviewerInfoOpen = ref(false)
const route = useRoute()
const router = useRouter()
const {isAuthenticated, currentRole, clearSession} = useSession()
const {isDark, toggleTheme} = useUiTheme()
const {showInfo} = useSnackbar()
const unreadCount = ref(0)
const notificationsMenuOpen = ref(false)
const notificationsPreviewLoading = ref(false)
const notificationsPreviewError = ref('')
const notificationsPreviewItems = ref([])
const user = ref({
  username: '',
  avatar: null,
})
const brandIcons = Object.freeze([
  {type: 'movie', icon: 'mdi-movie-open'},
  {type: 'book', icon: 'mdi-book-open-page-variant'},
  {type: 'game', icon: 'mdi-gamepad-variant'},
  {type: 'season', icon: 'mdi-television-play'},
])

const roleLabel = computed(() => {
  const map = {
    [ROLES.GUEST]: 'гость',
    [ROLES.USER]: 'пользователь',
    [ROLES.EDITOR]: 'редактор',
    [ROLES.ADMIN]: 'администратор',
  }

  return map[currentRole.value] || currentRole.value
})

const desktopNavItems = computed(() => {
  const items = [
    {title: 'Главная', to: '/', icon: 'mdi-home-variant-outline'},
    {title: 'Каталог', to: '/catalog', icon: 'mdi-view-grid-outline'},
  ]

  if (isAuthenticated.value) {
    items.push({title: 'Медиатека', to: '/me/library', icon: 'mdi-bookshelf'})
    items.push({title: 'Рекомендации', to: '/me/recommendations', icon: 'mdi-lightbulb-on-outline'})
  }

  if ([ROLES.EDITOR, ROLES.ADMIN].includes(currentRole.value)) {
    items.push({title: 'Управление', to: '/catalog/manage/content', icon: 'mdi-shield-edit-outline'})
  }

  return items
})

const mobileNavItems = computed(() => {
  const items = [
    {title: 'Главная', to: '/', icon: 'mdi-home-variant-outline'},
    {title: 'Каталог', to: '/catalog', icon: 'mdi-view-grid-outline'},
  ]

  if (isAuthenticated.value) {
    items.push(
        {title: 'Медиатека', to: '/me/library', icon: 'mdi-bookshelf'},
        {title: 'Рекомендации', to: '/me/recommendations', icon: 'mdi-lightbulb-on-outline'},
        {title: 'Профиль', to: '/me/profile', icon: 'mdi-account-circle-outline'},
        {title: 'Друзья', to: '/friends', icon: 'mdi-account-multiple-outline'},
        {title: 'Уведомления', to: '/notifications', icon: 'mdi-bell-outline', hasBadge: true},
    )
  }

  if ([ROLES.EDITOR, ROLES.ADMIN].includes(currentRole.value)) {
    items.push({title: 'Управление', to: '/catalog/manage/content', icon: 'mdi-shield-edit-outline'})
  }

  return items
})

const userDisplayName = computed(() => user.value.username || 'Пользователь')
const userAvatarText = computed(() => userDisplayName.value.trim().slice(0, 1).toUpperCase() || 'П')
const userAvatarColor = computed(() => (user.value.avatar ? 'surface' : 'primary'))

const unreadBadgeText = computed(() => {
  if (unreadCount.value <= 0) {
    return ''
  }

  if (unreadCount.value > 99) {
    return '99+'
  }

  return String(unreadCount.value)
})

const currentPath = computed(() => route.path)
const isAuthRoute = computed(() => currentPath.value.startsWith('/auth/'))
const notificationsPreviewHasItems = computed(() => notificationsPreviewItems.value.length > 0)

function hasSeenReviewerInfo() {
  return window.localStorage.getItem(REVIEWER_INFO_STORAGE_KEY) === '1'
}

function markReviewerInfoSeen() {
  window.localStorage.setItem(REVIEWER_INFO_STORAGE_KEY, '1')
}

function openReviewerInfo() {
  reviewerInfoOpen.value = true
}

function closeReviewerInfo() {
  reviewerInfoOpen.value = false
}

function isNavItemActive(item) {
  if (item.to === '/catalog/manage/content') {
    return currentPath.value.startsWith('/catalog/manage')
  }

  return currentPath.value === item.to
}

function notificationTitle(item) {
  const map = {
    friend_request: 'Запрос в друзья',
    friend_library_add: 'Обновление медиатеки',
    comment_reply: 'Ответ на комментарий',
  }

  return map[item?.type] || 'Уведомление'
}

function notificationSubtitle(item) {
  const actor = item?.actor_user?.username || ''
  const contentTitle = String(item?.content?.title || '').trim()

  if (item?.type === 'friend_request') {
    return actor ? `${actor} отправил(а) запрос в друзья` : 'Новый запрос в друзья'
  }

  if (item?.type === 'friend_library_add') {
    if (actor && contentTitle) {
      return `${actor} добавил(а): «${contentTitle}»`
    }

    return actor ? `${actor} обновил(а) медиатеку` : 'Друг обновил медиатеку'
  }

  if (item?.type === 'comment_reply') {
    if (actor && contentTitle) {
      return `${actor} ответил(а) в «${contentTitle}»`
    }

    return actor ? `${actor} ответил(а) на комментарий` : 'Новый ответ на комментарий'
  }

  return 'Новое уведомление'
}

function previewAvatar(item) {
  return item?.actor_user?.avatar || null
}

function previewAvatarText(item) {
  const username = item?.actor_user?.username || ''
  return username.trim().slice(0, 1).toUpperCase() || 'У'
}

function openNotificationsPage() {
  notificationsMenuOpen.value = false
  router.push('/notifications')
}

function openNotificationTarget(item) {
  notificationsMenuOpen.value = false

  if (item?.type === 'friend_request') {
    router.push('/friends')
    return
  }

  if (item?.type === 'friend_library_add') {
    const contentId = Number(item?.content?.id ?? item?.related_object_id)
    if (!Number.isInteger(contentId) || contentId <= 0) {
      router.push('/notifications')
      return
    }

    router.push(`/catalog/${contentId}`)
    return
  }

  if (item?.type === 'comment_reply') {
    const contentId = Number(item?.content?.id)
    const commentId = Number(item?.related_object_id)

    if (!Number.isInteger(contentId) || contentId <= 0) {
      router.push('/notifications')
      return
    }

    router.push({
      path: `/catalog/${contentId}`,
      query: Number.isInteger(commentId) && commentId > 0 ? { comment: String(commentId) } : undefined,
    })
    return
  }

  {
    router.push('/notifications')
  }
}

async function loadNotificationsPreview() {
  if (!isAuthenticated.value) {
    notificationsPreviewItems.value = []
    notificationsPreviewError.value = ''
    return
  }

  notificationsPreviewLoading.value = true
  notificationsPreviewError.value = ''

  try {
    const data = await fetchNotifications({ page: 1, pageSize: 5 })
    notificationsPreviewItems.value = Array.isArray(data?.results) ? data.results : []
  } catch (error) {
    notificationsPreviewError.value = error?.message || 'Не удалось загрузить уведомления.'
    notificationsPreviewItems.value = []
  } finally {
    notificationsPreviewLoading.value = false
  }
}

async function loadUnreadCount() {
  if (!isAuthenticated.value) {
    unreadCount.value = 0
    return
  }

  try {
    const data = await fetchUnreadNotificationsCount()
    unreadCount.value = Number(data?.unread_count) || 0
  } catch {
    unreadCount.value = 0
  }
}

async function loadCurrentUser() {
  if (!isAuthenticated.value) {
    user.value = {username: '', avatar: null}
    return
  }

  try {
    const data = await fetchMe()
    user.value = {
      username: data?.username || '',
      avatar: data?.avatar || null,
    }
  } catch {
    user.value = {
      username: '',
      avatar: null,
    }
  }
}

function logout() {
  clearSession()
  showInfo('Сессия завершена.')
  unreadCount.value = 0
  router.push('/catalog')
}

watch(
    [isAuthenticated, () => route.fullPath],
    async () => {
      await loadUnreadCount()
    },
)

watch(isAuthenticated, loadCurrentUser)

watch(notificationsMenuOpen, (isOpen) => {
  if (isOpen) {
    loadNotificationsPreview()
  }
})

onMounted(async () => {
  if (!hasSeenReviewerInfo()) {
    reviewerInfoOpen.value = true
    markReviewerInfoSeen()
  }

  await Promise.all([loadUnreadCount(), loadCurrentUser()])
})
</script>

<template>
  <v-app>
    <v-app-bar border class="app-shell__bar">
      <v-app-bar-title class="app-shell__brand" @click="router.push('/')">
        <div aria-label="MediaHub" class="app-shell__brand-mark" role="img">
          <span
            v-for="item in brandIcons"
            :key="item.type"
            class="app-shell__brand-cell"
          >
            <v-icon :icon="item.icon" size="23" />
          </span>
        </div>
        <span class="app-shell__brand-name">MediaHub</span>
      </v-app-bar-title>

      <div class="app-shell__center-nav app-shell__center-nav--desktop">
        <v-btn
            v-for="item in desktopNavItems"
            :key="`desktop-${item.to}`"
            :active="isNavItemActive(item)"
            :prepend-icon="item.icon"
            :to="item.to"
            class="app-shell__nav-btn"
            variant="text"
        >
          {{ item.title }}
        </v-btn>
      </div>

      <v-spacer/>

      <v-btn
          class="app-shell__info-btn"
          prepend-icon="mdi-information-outline"
          variant="text"
          @click="openReviewerInfo"
      >
        О проекте
      </v-btn>

      <v-btn
          :icon="isDark ? 'mdi-weather-sunny' : 'mdi-weather-night'"
          variant="text"
          @click="toggleTheme"
      />

      <template v-if="isAuthenticated">
        <v-menu v-model="notificationsMenuOpen" :close-on-content-click="false" location="bottom end" max-width="360">
          <template #activator="{ props }">
            <v-btn icon v-bind="props">
              <v-badge
                :content="unreadBadgeText"
                :model-value="unreadCount > 0"
                color="error"
              >
                <v-icon icon="mdi-bell-outline" size="25" />
              </v-badge>
            </v-btn>
          </template>

          <v-card border rounded="lg">
            <v-card-title class="d-flex align-center justify-space-between ga-2">
              <span class="text-subtitle-1">Уведомления</span>
              <v-btn size="small" variant="text" @click="openNotificationsPage">Все</v-btn>
            </v-card-title>

            <v-divider />

            <v-card-text v-if="notificationsPreviewLoading" class="py-3">
              <v-skeleton-loader type="list-item-two-line, list-item-two-line" />
            </v-card-text>

            <v-alert v-else-if="notificationsPreviewError" class="ma-3" type="error" variant="tonal">
              {{ notificationsPreviewError }}
            </v-alert>

            <v-list v-else-if="notificationsPreviewHasItems" density="comfortable" lines="two">
              <v-list-item
                v-for="item in notificationsPreviewItems"
                :key="`preview-notification-${item.id}`"
                :subtitle="notificationSubtitle(item)"
                rounded="lg"
                @click="openNotificationTarget(item)"
              >
                <template #prepend>
                  <v-avatar
                    v-if="previewAvatar(item)"
                    :image="previewAvatar(item)"
                    size="34"
                  />
                  <v-avatar
                    v-else
                    color="primary"
                    :text="previewAvatarText(item)"
                    size="34"
                  />
                </template>

                <template #title>
                  <div class="d-flex align-center ga-2">
                    <span>{{ notificationTitle(item) }}</span>
                    <v-chip v-if="!item.is_read" color="primary" size="x-small" variant="tonal">Новое</v-chip>
                  </div>
                </template>
              </v-list-item>
            </v-list>

            <v-card-text v-else class="text-body-2 text-medium-emphasis py-4">
              Новых уведомлений пока нет.
            </v-card-text>
          </v-card>
        </v-menu>

        <v-menu location="bottom end">
          <template #activator="{ props }">
            <div class="app-shell__user-trigger mr-2" v-bind="props">
              <v-avatar
                  v-if="user.avatar"
                  :image="user.avatar"
                  class="app-shell__user-avatar"
                  size="30"
              />
              <v-avatar
                  v-else
                  :color="userAvatarColor"
                  :text="userAvatarText"
                  class="app-shell__user-avatar"
                  size="30"
              />
              <span class="app-shell__user-name text-body-2">{{ userDisplayName }}</span>
              <v-icon icon="mdi-chevron-down" size="18"/>
            </div>
          </template>

          <v-list density="comfortable" min-width="230" rounded="lg">
            <v-list-item>
              <template #prepend>
                <v-avatar
                    v-if="user.avatar"
                    :image="user.avatar"
                    size="34"
                />
                <v-avatar
                    v-else
                    :color="userAvatarColor"
                    :text="userAvatarText"
                    size="34"
                />
              </template>
              <v-list-item-title>{{ userDisplayName }}</v-list-item-title>
              <v-list-item-subtitle>{{ roleLabel }}</v-list-item-subtitle>
            </v-list-item>

            <v-divider class="my-1"/>

            <v-list-item prepend-icon="mdi-account-circle-outline" title="Профиль" to="/me/profile"/>
            <v-list-item prepend-icon="mdi-account-multiple-outline" title="Друзья" to="/friends"/>
            <v-list-item prepend-icon="mdi-bell-outline" title="Уведомления" to="/notifications">
              <template #append>
                <v-badge
                    :content="unreadBadgeText"
                    :model-value="unreadCount > 0"
                    color="error"
                    inline
                />
              </template>
            </v-list-item>

            <v-divider class="my-1"/>

            <v-list-item prepend-icon="mdi-logout" title="Выйти" @click="logout"/>
          </v-list>
        </v-menu>
      </template>

      <template v-else>
        <v-btn class="app-shell__auth-btn" to="/auth/login" variant="text">
          Войти
        </v-btn>
        <v-btn class="app-shell__auth-btn" to="/auth/register" variant="text">
          Регистрация
        </v-btn>
      </template>

      <v-menu v-model="mobileMenuOpen" location="bottom end">
        <template #activator="{ props }">
          <v-btn class="app-shell__mobile-trigger" icon="mdi-menu" v-bind="props" variant="text"/>
        </template>
        <v-list min-width="240">
          <v-list-item
              v-for="item in mobileNavItems"
              :key="`mobile-${item.to}`"
              :prepend-icon="item.icon"
              :title="item.title"
              :to="item.to"
              rounded="lg"
              @click="mobileMenuOpen = false"
          >
            <template #append>
              <v-badge
                  v-if="item.hasBadge"
                  :content="unreadBadgeText"
                  :model-value="unreadCount > 0"
                  color="error"
                  inline
              />
            </template>
          </v-list-item>

          <v-divider v-if="!isAuthenticated" class="my-2"/>

          <v-list-item
              v-if="!isAuthenticated"
              prepend-icon="mdi-login"
              title="Войти"
              to="/auth/login"
              @click="mobileMenuOpen = false"
          />
          <v-list-item
              v-if="!isAuthenticated"
              prepend-icon="mdi-account-plus-outline"
              title="Регистрация"
              to="/auth/register"
              @click="mobileMenuOpen = false"
          />
          <v-list-item
              prepend-icon="mdi-information-outline"
              title="О проекте"
              @click="mobileMenuOpen = false; openReviewerInfo()"
          />
        </v-list>
      </v-menu>
    </v-app-bar>

    <v-main class="app-surface-gradient">
      <v-container :class="['app-shell__content', { 'app-shell__content--auth': isAuthRoute }]" max-width="1240">
        <PageErrorBoundary>
          <router-view v-slot="{ Component, route: viewRoute }">
            <KeepAlive include="CatalogListPage">
              <component :is="Component" v-if="viewRoute.meta.keepAlive" />
            </KeepAlive>
            <component :is="Component" v-if="!viewRoute.meta.keepAlive" :key="viewRoute.fullPath" />
          </router-view>
        </PageErrorBoundary>
      </v-container>
    </v-main>

    <v-dialog v-model="reviewerInfoOpen" max-width="760" scrollable>
      <v-card rounded="lg">
        <v-card-title class="d-flex align-center justify-space-between ga-2">
          <span>Информация для проверки проекта</span>
          <v-btn icon="mdi-close" size="small" variant="text" @click="closeReviewerInfo" />
        </v-card-title>

        <v-divider />

        <v-card-text class="app-shell__info-dialog">
          <section class="app-shell__info-section">
            <h3 class="text-subtitle-1 font-weight-bold">Демонстрационные аккаунты</h3>
            <p class="text-body-2">
              Для проверки можно использовать подготовленные аккаунты:
            </p>
            <p class="text-body-2">
              <strong>Tom / tom</strong> — обычный тестовый аккаунт.
            </p>
            <p class="text-body-2">
              <strong>admin / admin</strong> — демонстрационный аккаунт администратора.
            </p>
          </section>

          <section class="app-shell__info-section">
            <h3 class="text-subtitle-1 font-weight-bold">Демонстрационные данные</h3>
            <p class="text-body-2">
              Заполненные данные произведений используются только для демонстрации работы проекта.
            </p>
            <p class="text-body-2">
              Поэтому в каталоге могут встречаться артефакты: странные или неполные описания, отсутствие описания,
              неудачные обложки, а также неполные данные по жанрам, тегам и другим полям.
            </p>
          </section>

          <section class="app-shell__info-section">
            <h3 class="text-subtitle-1 font-weight-bold">Как предполагается работа с каталогом</h3>
            <p class="text-body-2">
              В целевом сценарии произведения не должны наполняться автоматически из такого демонстрационного набора.
            </p>
            <p class="text-body-2">
              Проект предполагает ручное добавление и редактирование произведений редакторами.
            </p>
            <p class="text-body-2">
              Для этого предусмотрена отдельная роль <strong>editor</strong>, которую администратор может назначить пользователю.
            </p>
          </section>

          <section class="app-shell__info-section">
            <h3 class="text-subtitle-1 font-weight-bold">Ограничения демо-развертывания</h3>
            <p class="text-body-2">
              Проект развернут на бесплатном тарифе Render.
            </p>
            <p class="text-body-2">
              Из-за этого бэкенд может отвечать медленно, а после долгого простоя сервер может запускаться до нескольких минут.
            </p>
            <p class="text-body-2">
              В это время может появляться сообщение о недоступности сервера, а некоторые страницы могут не открыться с первого раза.
            </p>
            <p class="text-body-2">
              В таком случае нужно немного подождать и повторить попытку.
            </p>
          </section>

          <p class="text-body-2 text-medium-emphasis mb-0">
            Эту подсказку можно повторно открыть кнопкой «О проекте» в шапке сайта.
          </p>
        </v-card-text>

        <v-card-actions class="px-6 pb-5">
          <v-spacer />
          <v-btn color="primary" variant="elevated" @click="closeReviewerInfo">Понятно</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

  </v-app>
</template>

<style scoped>
.app-shell__nav {
  display: flex;
  align-items: center;
  gap: var(--app-space-1);
}

.app-shell__bar {
  position: relative;
}

.app-shell__brand {
  flex: 0 0 auto;
  cursor: pointer;
  min-width: 0;
  margin-inline-end: 18px;
}

.app-shell__brand :deep(.v-toolbar-title__placeholder) {
  display: inline-flex;
  align-items: center;
  gap: 10px;
}

.app-shell__brand-mark {
  display: grid;
  grid-template-columns: repeat(2, 25px);
  grid-template-rows: repeat(2, 25px);
  gap: 1px;
  width: max-content;
  color: rgba(var(--v-theme-on-surface), 0.74);
}

.app-shell__brand-cell {
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.app-shell__brand-name {
  color: rgba(var(--v-theme-on-surface), 0.86);
  font-size: 1.05rem;
  font-weight: 800;
  letter-spacing: 0.01em;
}

.app-shell__center-nav {
  position: absolute;
  left: 50%;
  transform: translateX(-50%);
}

.app-shell__nav-btn {
  text-transform: none;
  letter-spacing: 0;
  font-weight: 600;
}

.app-shell__info-btn {
  text-transform: none;
  letter-spacing: 0;
  margin-right: 4px;
}

.app-shell__mobile-trigger {
  display: none;
}

.app-shell__user-trigger {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
  cursor: pointer;
  border-radius: 999px;
  padding: 4px 8px;
}

.app-shell__user-avatar {
  flex: 0 0 auto;
}

.app-shell__user-name {
  margin-left: 2px;
  max-width: 140px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.app-shell__content {
  width: 100%;
  margin: 0 auto;
  padding-top: 24px;
  padding-bottom: 40px;
}

.app-shell__content--auth {
  padding-top: 0;
  padding-bottom: 0;
}

.app-shell__info-dialog {
  display: grid;
  gap: 20px;
  padding-top: 20px;
}

.app-shell__info-section {
  display: grid;
  gap: 8px;
}

.app-shell__info-section p {
  margin: 0;
}

@media (max-width: 1080px) {
  .app-shell__center-nav--desktop {
    display: none;
  }

  .app-shell__info-btn {
    display: none;
  }

  .app-shell__mobile-trigger {
    display: inline-flex;
  }
}

@media (max-width: 760px) {
  .app-shell__auth-btn {
    display: none;
  }

  .app-shell__content {
    padding-top: 18px;
    padding-bottom: 28px;
  }
}
</style>
