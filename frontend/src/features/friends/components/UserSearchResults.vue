<script setup>
const props = defineProps({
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
  sendingIds: {
    type: Array,
    default: () => [],
  },
})

const emit = defineEmits(['loadMore', 'retryLoadMore', 'openUser', 'sendRequest'])

function onLoad({ done }) {
  emit('loadMore', done)
}

function avatarText(item) {
  const username = item?.username || ''
  return username.trim().slice(0, 1).toUpperCase() || 'П'
}

function stateChip(item) {
  const map = {
    self: { label: 'Это вы', color: 'secondary' },
    friend: { label: 'В друзьях', color: 'success' },
    incoming_request: { label: 'Входящая заявка', color: 'warning' },
    outgoing_request: { label: 'Заявка отправлена', color: 'info' },
    none: { label: 'Можно добавить', color: 'primary' },
  }

  return map[item?.friendship_state] || { label: 'Неизвестно', color: 'secondary' }
}

function canSend(item) {
  return item?.friendship_state === 'none'
}

function isPremiumUser(item) {
  return Boolean(item?.is_premium)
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
        :class="{ 'user-search-results__item--premium': isPremiumUser(item) }"
        rounded="lg"
      >
        <template #prepend>
          <v-avatar
            color="primary"
            :class="{ 'user-search-results__avatar--premium': isPremiumUser(item) }"
            size="54"
          >
            <v-img v-if="item.avatar" :src="item.avatar" alt="Аватар пользователя" cover />
            <span v-else class="text-caption font-weight-bold">{{ avatarText(item) }}</span>
          </v-avatar>
        </template>

        <template #title>
          <div class="user-search-results__title">
            <v-btn
              :class="['user-search-results__user-btn', { 'user-search-results__user-btn--premium': isPremiumUser(item) }]"
              variant="text"
              @click="emit('openUser', item.id)"
            >
              {{ item.username || `Пользователь #${item.id}` }}
            </v-btn>
            <v-icon
              v-if="isPremiumUser(item)"
              class="user-search-results__premium-icon"
              color="warning"
              icon="mdi-crown"
              size="18"
            />
            <v-chip size="small" :color="stateChip(item).color" variant="tonal">
              {{ stateChip(item).label }}
            </v-chip>
            <v-chip v-if="item.is_profile_private" size="small" variant="outlined">
              Приватный профиль
            </v-chip>
          </div>
        </template>

        <template #append>
          <v-btn
            v-if="canSend(item)"
            :loading="sendingIds.includes(item.id)"
            color="primary"
            size="small"
            variant="outlined"
            @click="emit('sendRequest', item)"
          >
            Отправить заявку
          </v-btn>

          <v-chip
            v-else-if="item.friendship_state === 'outgoing_request'"
            color="info"
            size="small"
            variant="tonal"
          >
            Заявка отправлена
          </v-chip>
        </template>
      </v-list-item>
    </v-list>
  </v-infinite-scroll>

  <template v-else>
    <v-list lines="two">
      <v-list-item
        v-for="item in items"
        :key="item.id"
        :class="{ 'user-search-results__item--premium': isPremiumUser(item) }"
        rounded="lg"
      >
        <template #prepend>
          <v-avatar
            color="primary"
            :class="{ 'user-search-results__avatar--premium': isPremiumUser(item) }"
            size="54"
          >
            <v-img v-if="item.avatar" :src="item.avatar" alt="Аватар пользователя" cover />
            <span v-else class="text-caption font-weight-bold">{{ avatarText(item) }}</span>
          </v-avatar>
        </template>

        <template #title>
          <div class="user-search-results__title">
            <v-btn
              :class="['user-search-results__user-btn', { 'user-search-results__user-btn--premium': isPremiumUser(item) }]"
              variant="text"
              @click="emit('openUser', item.id)"
            >
              {{ item.username || `Пользователь #${item.id}` }}
            </v-btn>
            <v-icon
              v-if="isPremiumUser(item)"
              class="user-search-results__premium-icon"
              color="warning"
              icon="mdi-crown"
              size="18"
            />
            <v-chip size="small" :color="stateChip(item).color" variant="tonal">
              {{ stateChip(item).label }}
            </v-chip>
            <v-chip v-if="item.is_profile_private" size="small" variant="outlined">
              Приватный профиль
            </v-chip>
          </div>
        </template>

        <template #append>
          <v-btn
            v-if="canSend(item)"
            :loading="sendingIds.includes(item.id)"
            color="primary"
            size="small"
            variant="outlined"
            @click="emit('sendRequest', item)"
          >
            Отправить заявку
          </v-btn>

          <v-chip
            v-else-if="item.friendship_state === 'outgoing_request'"
            color="info"
            size="small"
            variant="tonal"
          >
            Заявка отправлена
          </v-chip>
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
.user-search-results__title {
  display: flex;
  align-items: center;
  gap: var(--app-space-2);
  flex-wrap: wrap;
}

.user-search-results__user-btn {
  min-width: 0;
  padding: 0;
  text-transform: none;
  font-weight: 700;
}

.user-search-results__user-btn--premium {
  color: color-mix(in srgb, rgb(var(--v-theme-warning)) 72%, currentColor);
}

.user-search-results__avatar--premium {
  box-shadow:
    0 0 0 2px rgba(var(--v-theme-warning), 0.52),
    0 0 0 6px rgba(var(--v-theme-warning), 0.14);
}

.user-search-results__premium-icon {
  opacity: 0.95;
}

.user-search-results__item--premium {
  background:
    radial-gradient(circle at right top, rgba(var(--v-theme-primary), 0.12), transparent 46%),
    radial-gradient(circle at left bottom, rgba(var(--v-theme-secondary), 0.08), transparent 40%),
    rgb(var(--v-theme-surface));
  border: 1px solid rgba(var(--v-theme-on-surface), 0.08);
  box-shadow: var(--app-shadow-1);
}
</style>
