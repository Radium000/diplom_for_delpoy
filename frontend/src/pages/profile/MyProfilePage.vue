<script setup>
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import AppPage from '@/components/ui/AppPage.vue'
import ConfirmDialog from '@/components/ui/ConfirmDialog.vue'
import SectionCard from '@/components/ui/SectionCard.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import { useSnackbar } from '@/composables/useSnackbar'
import {
  deleteMyAccount,
  deleteMyAvatar,
  fetchMyProfile,
  fetchUserPublicProfile,
  updateMyProfile,
  updateMyPrivacy,
  uploadMyAvatar,
} from '@/features/profile/api/profileApi'
import ProfileSummaryCard from '@/features/profile/components/ProfileSummaryCard.vue'
import { fetchUserStats } from '@/features/stats/api/userStatsApi'
import RatingByTypeChart from '@/features/stats/components/RatingByTypeChart.vue'
import StatsOverview from '@/features/stats/components/StatsOverview.vue'
import { clearSession, setRole } from '@/shared/auth/session'

const router = useRouter()
const { showError, showInfo, showSuccess } = useSnackbar()

const pageState = ref('loading')
const pageErrorText = ref('')
const deletingAccount = ref(false)
const privacyErrorText = ref('')
const avatarErrorText = ref('')
const isDeleteDialogOpen = ref(false)
const activeTab = ref('stats')
const avatarLoading = ref(false)
const avatarFiles = ref(null)
const avatarPreviewUrl = ref('')
const aboutLoading = ref(false)
const aboutErrorText = ref('')
const aboutForm = ref('')

const profile = reactive({
  id: null,
  username: '',
  role: '',
  is_premium: false,
  is_profile_private: false,
  avatar: null,
  about: null,
  friends_count: 0,
  library_items_count: 0,
  ratings_count: 0,
  created_at: null,
})

const privacyLoading = ref(false)
const statsState = ref('loading')
const statsErrorText = ref('')
const stats = ref({
  by_type: {},
  by_status: {},
  average_rating_by_type: {},
  by_status_by_type: {},
  ratings_count_by_type: {},
})

const avatarPreviewSrc = computed(() => avatarPreviewUrl.value || profile.avatar || '')
const privacyHintText = computed(() => {
  if (profile.is_profile_private) {
    return 'Профиль закрыт: доступ к приватным данным только для друзей.'
  }

  return 'Профиль открыт: публичные данные доступны всем.'
})

function applyProfile(data) {
  profile.id = data?.id ?? null
  profile.username = data?.username ?? ''
  profile.role = data?.role ?? ''
  profile.is_premium = Boolean(data?.is_premium)
  profile.is_profile_private = Boolean(data?.is_profile_private)
  profile.avatar = data?.avatar ?? null
  profile.about = data?.about ?? null
  profile.friends_count = Number(data?.friends_count) || 0
  profile.library_items_count = Number(data?.library_items_count) || 0
  profile.ratings_count = Number(data?.ratings_count) || 0
  profile.created_at = data?.created_at ?? null

  if (data?.role) {
    setRole(data.role)
  }
}

function syncAboutForm() {
  aboutForm.value = profile.about || ''
}

async function loadProfile() {
  pageState.value = 'loading'
  pageErrorText.value = ''

  try {
    const me = await fetchMyProfile()
    applyProfile(me)

    if (me?.id) {
      try {
        const publicProfile = await fetchUserPublicProfile(me.id)
        applyProfile({ ...me, ...publicProfile })
        syncAboutForm()
      } catch {
        applyProfile(me)
        syncAboutForm()
      }
    } else {
      syncAboutForm()
    }

    await loadMyStats()
    pageState.value = 'success'
  } catch (error) {
    pageErrorText.value = error?.message || 'Не удалось загрузить профиль.'
    pageState.value = 'error'
  }
}

function isStatsEmpty(payload) {
  return (
    Object.keys(payload?.by_type || {}).length === 0 &&
    Object.keys(payload?.by_status || {}).length === 0 &&
    Object.keys(payload?.average_rating_by_type || {}).length === 0 &&
    Object.keys(payload?.by_status_by_type || {}).length === 0
  )
}

async function loadMyStats() {
  if (!profile.id) {
    statsState.value = 'error'
    statsErrorText.value = 'Не удалось определить ID пользователя для загрузки статистики.'
    return
  }

  statsState.value = 'loading'
  statsErrorText.value = ''

  try {
    const response = await fetchUserStats(profile.id)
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
    statsErrorText.value = error?.message || 'Не удалось загрузить статистику.'
  }
}

async function handlePrivacyChange(nextValue) {
  const previousValue = profile.is_profile_private
  profile.is_profile_private = nextValue
  privacyLoading.value = true
  privacyErrorText.value = ''

  try {
    const response = await updateMyPrivacy({
      is_profile_private: nextValue,
    })

    profile.is_profile_private = Boolean(response?.is_profile_private)
    showSuccess('Настройка приватности обновлена.')
  } catch (error) {
    profile.is_profile_private = previousValue
    privacyErrorText.value = error?.message || 'Не удалось обновить приватность профиля.'
  } finally {
    privacyLoading.value = false
  }
}

async function handleAvatarUpload() {
  const file = avatarFiles.value instanceof File ? avatarFiles.value : null
  if (!file || avatarLoading.value) {
    return
  }

  avatarLoading.value = true
  avatarErrorText.value = ''

  try {
    const updated = await uploadMyAvatar(file)
    profile.avatar = updated?.avatar ?? null
    avatarFiles.value = null
    avatarPreviewUrl.value = ''
    showSuccess('Аватар обновлен.')
  } catch (error) {
    avatarErrorText.value = error?.message || 'Не удалось загрузить аватар.'
  } finally {
    avatarLoading.value = false
  }
}

async function handleAvatarDelete() {
  if (avatarLoading.value || !profile.avatar) {
    return
  }

  avatarLoading.value = true
  avatarErrorText.value = ''

  try {
    const updated = await deleteMyAvatar()
    profile.avatar = updated?.avatar ?? null
    avatarFiles.value = null
    avatarPreviewUrl.value = ''
    showSuccess('Аватар удален.')
  } catch (error) {
    avatarErrorText.value = error?.message || 'Не удалось удалить аватар.'
  } finally {
    avatarLoading.value = false
  }
}

function resetAboutDraft() {
  syncAboutForm()
  aboutErrorText.value = ''
}

async function handleAboutSave() {
  if (aboutLoading.value) {
    return
  }

  aboutLoading.value = true
  aboutErrorText.value = ''

  try {
    const normalized = aboutForm.value.trim()
    const response = await updateMyProfile({
      about: normalized.length ? normalized : null,
    })

    profile.about = response?.about ?? null
    syncAboutForm()
    showSuccess('Описание профиля обновлено.')
  } catch (error) {
    aboutErrorText.value = error?.message || 'Не удалось обновить описание профиля.'
  } finally {
    aboutLoading.value = false
  }
}

watch(
  avatarFiles,
  (file) => {
    if (avatarPreviewUrl.value) {
      URL.revokeObjectURL(avatarPreviewUrl.value)
      avatarPreviewUrl.value = ''
    }

    if (file instanceof File) {
      avatarPreviewUrl.value = URL.createObjectURL(file)
    }
  },
)

onBeforeUnmount(() => {
  if (avatarPreviewUrl.value) {
    URL.revokeObjectURL(avatarPreviewUrl.value)
    avatarPreviewUrl.value = ''
  }
})

function openDeleteDialog() {
  isDeleteDialogOpen.value = true
}

function closeDeleteDialog() {
  isDeleteDialogOpen.value = false
}

async function confirmDeleteAccount() {
  deletingAccount.value = true

  try {
    await deleteMyAccount()
    clearSession()
    showInfo('Аккаунт удален. Сессия завершена.')
    await router.replace('/auth/login')
  } catch (error) {
    pageErrorText.value = error?.message || 'Не удалось удалить аккаунт.'
    showError(pageErrorText.value)
    isDeleteDialogOpen.value = false
  } finally {
    deletingAccount.value = false
  }
}

onMounted(loadProfile)
</script>

<template>
  <AppPage title="Мой профиль" subtitle="Просматривайте статистику и управляйте настройками учетной записи.">
    <StateBlock
      v-if="pageState !== 'success'"
      :message="pageErrorText"
      :state="pageState"
      title="Профиль"
      @retry="loadProfile"
    />

    <template v-else>
      <SectionCard>
        <ProfileSummaryCard :profile="profile" />
      </SectionCard>

      <SectionCard>
        <v-tabs v-model="activeTab" color="primary" density="comfortable" grow>
          <v-tab value="stats">Статистика</v-tab>
          <v-tab value="settings">Настройки</v-tab>
        </v-tabs>

        <v-window v-model="activeTab" class="my-profile-page__tabs-window">
          <v-window-item value="stats">
            <StateBlock
              v-if="statsState !== 'success'"
              :message="statsErrorText"
              :state="statsState"
              title="Моя статистика"
              @retry="loadMyStats"
            />

            <div v-else class="my-profile-page__stats-stack">
              <StatsOverview :stats="stats" />
              <RatingByTypeChart
                :data="stats.average_rating_by_type"
                :ratings-counts="stats.ratings_count_by_type"
              />
            </div>
          </v-window-item>

          <v-window-item value="settings">
            <div class="my-profile-page__settings">
              <v-sheet border rounded="xl" class="my-profile-page__settings-card pa-4">
                <p class="text-h6 font-weight-bold mb-4">Профиль</p>

                <div class="my-profile-page__profile-grid">
                  <section class="my-profile-page__avatar-col">
                    <v-avatar color="primary" size="136" class="my-profile-page__avatar-preview">
                      <v-img v-if="avatarPreviewSrc" :src="avatarPreviewSrc" alt="Предпросмотр аватара" cover />
                      <span v-else class="text-h6 font-weight-bold">
                        {{ (profile.username || 'П').trim().slice(0, 1).toUpperCase() }}
                      </span>
                    </v-avatar>

                    <p class="text-body-2 text-medium-emphasis my-profile-page__avatar-label">
                      {{ avatarPreviewUrl ? 'Новый аватар (предпросмотр)' : 'Текущий аватар' }}
                    </p>

                    <v-file-input
                      v-model="avatarFiles"
                      class="my-profile-page__avatar-file-input"
                      :disabled="avatarLoading"
                      accept="image/png,image/jpeg,image/webp"
                      clearable
                      density="comfortable"
                      hide-details
                      label="Выбрать файл"
                      prepend-icon="mdi-paperclip"
                      variant="outlined"
                    />

                    <div class="my-profile-page__avatar-actions">
                      <v-btn
                        :disabled="!avatarFiles"
                        :loading="avatarLoading"
                        color="primary"
                        density="comfortable"
                        prepend-icon="mdi-upload"
                        @click="handleAvatarUpload"
                      >
                        Изменить
                      </v-btn>
                      <v-btn
                        :disabled="!profile.avatar"
                        :loading="avatarLoading"
                        color="error"
                        density="comfortable"
                        prepend-icon="mdi-delete-outline"
                        variant="outlined"
                        @click="handleAvatarDelete"
                      >
                        Удалить
                      </v-btn>
                    </div>

                    <v-alert v-if="avatarErrorText" class="mt-2" density="comfortable" type="error" variant="tonal">
                      {{ avatarErrorText }}
                    </v-alert>
                  </section>

                  <section>
                    <p class="text-subtitle-1 font-weight-bold mb-2">О себе</p>
                    <p class="text-body-2 text-medium-emphasis mb-3">Кратко расскажите о себе для других пользователей.</p>

                    <v-alert v-if="aboutErrorText" class="mb-3" density="comfortable" type="error" variant="tonal">
                      {{ aboutErrorText }}
                    </v-alert>

                    <v-textarea
                      v-model="aboutForm"
                      :disabled="aboutLoading"
                      auto-grow
                      clearable
                      counter="500"
                      label="Описание профиля"
                      maxlength="500"
                      min-rows="4"
                      placeholder="Например: Люблю RPG, фильмы и веду большую медиатеку."
                      variant="outlined"
                      class="mt-5"
                    />

                    <div class="my-profile-page__about-actions mt-3">
                      <v-btn
                        color="primary"
                        :loading="aboutLoading"
                        prepend-icon="mdi-content-save-outline"
                        @click="handleAboutSave"
                      >
                        Сохранить
                      </v-btn>
                      <v-btn
                        :disabled="aboutLoading"
                        prepend-icon="mdi-restore"
                        variant="text"
                        @click="resetAboutDraft"
                      >
                        Отменить
                      </v-btn>
                    </div>
                  </section>
                </div>
              </v-sheet>

              <v-sheet border rounded="xl" class="my-profile-page__settings-card pa-4">
                <p class="text-h6 font-weight-bold mb-4">Приватность и аккаунт</p>

                <div class="my-profile-page__privacy-row">
                  <div>
                    <p class="text-subtitle-1 font-weight-medium">Закрытый профиль</p>
                    <p class="text-body-2 text-medium-emphasis">{{ privacyHintText }}</p>
                  </div>

                  <v-switch
                    :disabled="privacyLoading"
                    :loading="privacyLoading"
                    :model-value="profile.is_profile_private"
                    color="primary"
                    hide-details
                    inset
                    @update:model-value="handlePrivacyChange"
                  />
                </div>

                <v-alert v-if="privacyErrorText" class="mt-3" type="error" variant="tonal">
                  {{ privacyErrorText }}
                </v-alert>

                <v-divider class="my-4" />

                <div class="my-profile-page__account-row">
                  <p class="text-body-2 text-medium-emphasis">Удаление аккаунта необратимо и приведет к удалению персональных данных.</p>
                  <v-btn
                    :loading="deletingAccount"
                    color="error"
                    prepend-icon="mdi-delete"
                    variant="outlined"
                    @click="openDeleteDialog"
                  >
                    Удалить аккаунт
                  </v-btn>
                </div>
              </v-sheet>
            </div>
          </v-window-item>
        </v-window>
      </SectionCard>
    </template>

    <ConfirmDialog
      v-model="isDeleteDialogOpen"
      :loading="deletingAccount"
      confirm-text="Удалить аккаунт"
      text="Вы уверены? Это действие нельзя отменить."
      title="Подтвердите удаление"
      danger
      @cancel="closeDeleteDialog"
      @confirm="confirmDeleteAccount"
    />
  </AppPage>
</template>

<style scoped>
.my-profile-page__settings {
  display: grid;
  gap: var(--app-space-4);
}

.my-profile-page__settings-card {
  background: rgb(var(--v-theme-surface));
}

.my-profile-page__profile-grid {
  display: grid;
  grid-template-columns: 240px minmax(0, 1fr);
  gap: var(--app-space-5);
}

.my-profile-page__avatar-col {
  display: grid;
  align-content: start;
  gap: var(--app-space-2);
  justify-items: center;
}

.my-profile-page__avatar-label {
  margin: 0;
  text-align: center;
}

.my-profile-page__avatar-preview {
  margin-bottom: 4px;
}

.my-profile-page__avatar-file-input {
  width: 100%;
  max-width: 240px;
}

.my-profile-page__avatar-actions {
  display: flex;
  gap: var(--app-space-2);
  flex-wrap: nowrap;
  justify-content: center;
  width: 100%;
}

.my-profile-page__about-actions {
  display: flex;
  gap: var(--app-space-2);
  flex-wrap: wrap;
  justify-content: flex-end;
}

.my-profile-page__privacy-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--app-space-3);
}

.my-profile-page__account-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--app-space-3);
}

.my-profile-page__avatar-preview {
  display: flex;
  align-items: center;
  gap: var(--app-space-3);
  flex-wrap: wrap;
}

.my-profile-page__tabs-window {
  margin-top: var(--app-space-4);
}

.my-profile-page__stats-stack {
  display: grid;
  gap: var(--app-space-4);
}

@media (max-width: 960px) {
  .my-profile-page__profile-grid {
    grid-template-columns: 1fr;
    gap: var(--app-space-4);
  }

  .my-profile-page__about-actions,
  .my-profile-page__account-row {
    justify-content: flex-start;
  }

  .my-profile-page__privacy-row {
    align-items: flex-start;
  }
}
</style>
