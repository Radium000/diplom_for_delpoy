<script setup>
defineProps({
  items: {
    type: Array,
    default: () => [],
  },
  hasNext: {
    type: Boolean,
    default: false,
  },
  loadMoreError: {
    type: String,
    default: '',
  },
  loadingIds: {
    type: Array,
    default: () => [],
  },
})

const emit = defineEmits(['remove', 'loadMore', 'retryLoadMore', 'openUser'])

function onLoad({ done }) {
  emit('loadMore', done)
}

function formatDate(value) {
  if (!value) {
    return 'Дата не указана'
  }

  const parsed = new Date(value)
  if (Number.isNaN(parsed.getTime())) {
    return 'Дата не указана'
  }

  return parsed.toLocaleString('ru-RU')
}

function avatarText(item) {
  const username = item?.friend_username || ''
  return username.trim().slice(0, 1).toUpperCase() || 'П'
}

function isPremiumFriend(item) {
  return Boolean(item?.friend_is_premium)
}
</script>

<template>
  <v-infinite-scroll
    v-if="hasNext"
    :empty-text="''"
    margin="120"
    mode="intersect"
    @load="onLoad"
  >
    <v-list lines="two">
      <v-list-item
        v-for="item in items"
        :key="item.id"
        :class="{ 'friends-list__item--premium': isPremiumFriend(item) }"
        :subtitle="`Добавлен в друзья: ${formatDate(item.created_at)}`"
        rounded="lg"
      >
        <template #prepend>
          <v-avatar
            color="primary"
            :class="{ 'friends-list__avatar--premium': isPremiumFriend(item) }"
            size="54"
          >
            <v-img v-if="item.friend_avatar" :src="item.friend_avatar" alt="Аватар друга" cover />
            <span v-else class="text-caption font-weight-bold">{{ avatarText(item) }}</span>
          </v-avatar>
        </template>

        <template #title>
          <div class="friends-list__title">
            <v-btn
              :class="['friends-list__user-btn', { 'friends-list__user-btn--premium': isPremiumFriend(item) }]"
              variant="text"
              @click="emit('openUser', item.friend_id)"
            >
              {{ item.friend_username || `Пользователь #${item.friend_id}` }}
            </v-btn>
            <v-icon
              v-if="isPremiumFriend(item)"
              class="friends-list__premium-icon"
              color="warning"
              icon="mdi-crown"
              size="18"
            />
          </div>
        </template>

        <template #append>
          <v-btn
            :loading="loadingIds.includes(item.friend_id)"
            color="error"
            size="small"
            variant="outlined"
            @click="emit('remove', item.friend_id)"
          >
            Удалить
          </v-btn>
        </template>
      </v-list-item>
    </v-list>
  </v-infinite-scroll>

  <template v-else>
    <v-list lines="two">
      <v-list-item
        v-for="item in items"
        :key="item.id"
        :class="{ 'friends-list__item--premium': isPremiumFriend(item) }"
        :subtitle="`Добавлен в друзья: ${formatDate(item.created_at)}`"
        rounded="lg"
      >
        <template #prepend>
          <v-avatar
            color="primary"
            :class="{ 'friends-list__avatar--premium': isPremiumFriend(item) }"
            size="54"
          >
            <v-img v-if="item.friend_avatar" :src="item.friend_avatar" alt="Аватар друга" cover />
            <span v-else class="text-caption font-weight-bold">{{ avatarText(item) }}</span>
          </v-avatar>
        </template>

        <template #title>
          <div class="friends-list__title">
            <v-btn
              :class="['friends-list__user-btn', { 'friends-list__user-btn--premium': isPremiumFriend(item) }]"
              variant="text"
              @click="emit('openUser', item.friend_id)"
            >
              {{ item.friend_username || `Пользователь #${item.friend_id}` }}
            </v-btn>
            <v-icon
              v-if="isPremiumFriend(item)"
              class="friends-list__premium-icon"
              color="warning"
              icon="mdi-crown"
              size="18"
            />
          </div>
        </template>

        <template #append>
          <v-btn
            :loading="loadingIds.includes(item.friend_id)"
            color="error"
            size="small"
            variant="outlined"
            @click="emit('remove', item.friend_id)"
          >
            Удалить
          </v-btn>
        </template>
      </v-list-item>
    </v-list>

    <p class="text-body-2 text-medium-emphasis mt-2">Достигнут конец списка.</p>
  </template>

  <v-alert v-if="loadMoreError" class="mt-4" type="error" variant="tonal">
    <p>{{ loadMoreError }}</p>
    <v-btn class="mt-2" color="error" variant="outlined" @click="emit('retryLoadMore')">
      Повторить подгрузку
    </v-btn>
  </v-alert>
</template>

<style scoped>
.friends-list__title {
  display: flex;
  align-items: center;
  gap: var(--app-space-2);
  flex-wrap: wrap;
}

.friends-list__user-btn {
  min-width: 0;
  padding: 0;
  text-transform: none;
  font-weight: 700;
}

.friends-list__user-btn--premium {
  color: color-mix(in srgb, rgb(var(--v-theme-warning)) 72%, currentColor);
}

.friends-list__avatar--premium {
  box-shadow:
    0 0 0 2px rgba(var(--v-theme-warning), 0.52),
    0 0 0 6px rgba(var(--v-theme-warning), 0.14);
}

.friends-list__premium-icon {
  opacity: 0.95;
}

.friends-list__item--premium {
  background:
    radial-gradient(circle at right top, rgba(var(--v-theme-primary), 0.12), transparent 46%),
    radial-gradient(circle at left bottom, rgba(var(--v-theme-secondary), 0.08), transparent 40%),
    rgb(var(--v-theme-surface));
  border: 1px solid rgba(var(--v-theme-on-surface), 0.08);
  box-shadow: var(--app-shadow-1);
}
</style>
