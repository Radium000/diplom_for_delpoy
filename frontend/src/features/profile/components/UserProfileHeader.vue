<script setup>
import { computed } from 'vue'
import { ROLES } from '@/shared/auth/roles'

const props = defineProps({
  profile: {
    type: Object,
    required: true,
  },
})

const roleLabel = computed(() => {
  const map = {
    [ROLES.USER]: 'Пользователь',
    [ROLES.EDITOR]: 'Редактор',
    [ROLES.ADMIN]: 'Администратор',
  }

  return map[props.profile.role] || props.profile.role || 'Не указана'
})

const friendshipLabel = computed(() => {
  const map = {
    self: 'Это вы',
    friend: 'В друзьях',
    incoming_request: 'Входящая заявка',
    outgoing_request: 'Исходящая заявка',
    none: 'Не в друзьях',
  }

  return map[props.profile.friendship_state] || 'Неизвестно'
})

const avatarText = computed(() => {
  const username = props.profile.username || ''
  return username.trim().slice(0, 1).toUpperCase() || 'П'
})

const createdAtLabel = computed(() => {
  if (!props.profile.created_at) {
    return 'Дата регистрации не указана'
  }

  const parsed = new Date(props.profile.created_at)
  if (Number.isNaN(parsed.getTime())) {
    return 'Дата регистрации не указана'
  }

  return parsed.toLocaleDateString('ru-RU')
})

const privacyLabel = computed(() =>
  props.profile.is_profile_private ? 'Профиль закрыт' : 'Профиль открыт',
)

const friendsCount = computed(() => Number(props.profile.friends_count) || 0)
const libraryItemsCount = computed(() => Number(props.profile.library_items_count) || 0)
const ratingsCount = computed(() => Number(props.profile.ratings_count) || 0)
const isPremium = computed(() => Boolean(props.profile.is_premium))
</script>

<template>
  <v-card border rounded="xl" :class="['user-profile-header', { 'user-profile-header--premium': isPremium }]">
    <v-card-text class="user-profile-header__body">
      <div class="user-profile-header__hero">
        <v-avatar color="primary" size="84" class="user-profile-header__avatar">
        <v-img v-if="profile.avatar" :src="profile.avatar" alt="Аватар пользователя" cover />
          <span v-else class="text-h6 font-weight-bold">{{ avatarText }}</span>
        </v-avatar>

        <div class="user-profile-header__main">
          <p class="text-h5 font-weight-bold">{{ profile.username || 'Пользователь' }}</p>
          <p class="text-body-2 user-profile-header__muted">ID: {{ profile.id }}</p>
          <p class="text-body-2 user-profile-header__muted">На сайте с {{ createdAtLabel }}</p>
        </div>

        <div class="user-profile-header__chips">
          <v-chip color="primary" variant="flat">{{ roleLabel }}</v-chip>
          <v-chip v-if="isPremium" color="warning" prepend-icon="mdi-crown" variant="flat">Premium</v-chip>
          <v-chip :color="profile.is_profile_private ? 'warning' : 'success'" variant="tonal">
            {{ privacyLabel }}
          </v-chip>
          <v-chip color="secondary" variant="tonal">Статус: {{ friendshipLabel }}</v-chip>
        </div>
      </div>

      <v-divider class="my-4" />

      <div>
        <p class="text-subtitle-2 mb-1">О пользователе</p>
        <p class="text-body-2 user-profile-header__about">
          {{ profile.about || 'Пользователь пока не добавил информацию о себе.' }}
        </p>
      </div>

      <v-divider class="my-4" />

      <div class="user-profile-header__stats">
        <v-sheet border rounded="lg" class="user-profile-header__stat-item">
          <p class="text-caption text-medium-emphasis">Друзья</p>
          <p class="text-h6 font-weight-bold">{{ friendsCount }}</p>
        </v-sheet>

        <v-sheet border rounded="lg" class="user-profile-header__stat-item">
          <p class="text-caption text-medium-emphasis">В медиатеке</p>
          <p class="text-h6 font-weight-bold">{{ libraryItemsCount }}</p>
        </v-sheet>

        <v-sheet border rounded="lg" class="user-profile-header__stat-item">
          <p class="text-caption text-medium-emphasis">Оценок</p>
          <p class="text-h6 font-weight-bold">{{ ratingsCount }}</p>
        </v-sheet>
      </div>
    </v-card-text>
  </v-card>
</template>

<style scoped>
.user-profile-header {
  background: rgb(var(--v-theme-surface));
}

.user-profile-header--premium {
  background:
    radial-gradient(circle at right top, rgba(var(--v-theme-primary), 0.12), transparent 44%),
    radial-gradient(circle at left bottom, rgba(var(--v-theme-secondary), 0.08), transparent 40%),
    rgb(var(--v-theme-surface));
}

.user-profile-header__body {
  padding: var(--app-space-4);
}

.user-profile-header__hero {
  display: flex;
  align-items: center;
  gap: var(--app-space-4);
  flex-wrap: wrap;
}

.user-profile-header__avatar {
  border: 2px solid rgba(var(--v-theme-primary), 0.32);
}

.user-profile-header__main {
  display: grid;
  gap: 2px;
}

.user-profile-header__chips {
  margin-left: auto;
  display: flex;
  flex-wrap: wrap;
  gap: var(--app-space-2);
}

.user-profile-header__muted {
  opacity: 0.75;
}

.user-profile-header__about {
  max-width: 78ch;
}

.user-profile-header__stats {
  display: grid;
  gap: var(--app-space-2);
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.user-profile-header__stat-item {
  padding: 10px 12px;
}

@media (max-width: 900px) {
  .user-profile-header__chips {
    margin-left: 0;
    width: 100%;
  }

  .user-profile-header__stats {
    grid-template-columns: 1fr;
  }
}
</style>
