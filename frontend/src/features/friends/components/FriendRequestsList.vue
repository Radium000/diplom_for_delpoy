<script setup>
import { computed } from 'vue'

const props = defineProps({
  items: {
    type: Array,
    default: () => [],
  },
  mode: {
    type: String,
    required: true,
    validator: (value) => ['incoming', 'outgoing'].includes(value),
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

const emit = defineEmits(['accept', 'reject', 'cancel', 'loadMore', 'retryLoadMore', 'openUser'])

const isIncomingMode = computed(() => props.mode === 'incoming')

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

function requestTitle(item) {
  if (isIncomingMode.value) {
    return item?.from_user?.username || `Пользователь #${item.from_user_id}`
  }

  return item?.to_user?.username || `Пользователь #${item.to_user_id}`
}

function requestSubtitle(item) {
  if (isIncomingMode.value) {
    return `Отправлена: ${formatDate(item.created_at)}`
  }

  return `Создана: ${formatDate(item.created_at)}`
}

function requestAvatar(item) {
  if (isIncomingMode.value) {
    return item?.from_user?.avatar || null
  }

  return item?.to_user?.avatar || null
}

function requestUserId(item) {
  return isIncomingMode.value ? item?.from_user_id : item?.to_user_id
}

function avatarText(item) {
  const title = requestTitle(item)
  return title.trim().slice(0, 1).toUpperCase() || 'П'
}

function isPremiumRequestUser(item) {
  if (isIncomingMode.value) {
    return Boolean(item?.from_user?.is_premium)
  }

  return Boolean(item?.to_user?.is_premium)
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
    <v-list lines="three">
      <v-list-item
        v-for="item in items"
        :key="item.id"
        :class="{ 'friend-requests-list__item--premium': isPremiumRequestUser(item) }"
        :subtitle="requestSubtitle(item)"
        rounded="lg"
      >
        <template #prepend>
          <v-avatar
            color="primary"
            :class="{ 'friend-requests-list__avatar--premium': isPremiumRequestUser(item) }"
            size="54"
          >
            <v-img v-if="requestAvatar(item)" :src="requestAvatar(item)" alt="Аватар пользователя" cover />
            <span v-else class="text-caption font-weight-bold">{{ avatarText(item) }}</span>
          </v-avatar>
        </template>

        <template #title>
          <div class="friend-requests-list__title">
            <v-btn
              :class="['friend-requests-list__user-btn', { 'friend-requests-list__user-btn--premium': isPremiumRequestUser(item) }]"
              variant="text"
              @click="emit('openUser', requestUserId(item))"
            >
              {{ requestTitle(item) }}
            </v-btn>
            <v-icon
              v-if="isPremiumRequestUser(item)"
              class="friend-requests-list__premium-icon"
              color="warning"
              icon="mdi-crown"
              size="18"
            />
          </div>
        </template>

        <template #append>
          <div class="friend-requests-list__actions">
            <template v-if="isIncomingMode">
              <v-btn
                :disabled="item.status !== 'pending'"
                :loading="loadingIds.includes(item.id)"
                color="success"
                size="small"
                variant="outlined"
                @click="emit('accept', item.id)"
              >
                Принять
              </v-btn>
              <v-btn
                :disabled="item.status !== 'pending'"
                :loading="loadingIds.includes(item.id)"
                color="error"
                size="small"
                variant="outlined"
                @click="emit('reject', item.id)"
              >
                Отклонить
              </v-btn>
            </template>

            <v-btn
              v-else
              :disabled="item.status !== 'pending'"
              :loading="loadingIds.includes(item.id)"
              color="warning"
              size="small"
              variant="outlined"
              @click="emit('cancel', item.id)"
            >
              Отменить
            </v-btn>
          </div>
        </template>
      </v-list-item>
    </v-list>
  </v-infinite-scroll>

  <template v-else>
    <v-list lines="three">
      <v-list-item
        v-for="item in items"
        :key="item.id"
        :class="{ 'friend-requests-list__item--premium': isPremiumRequestUser(item) }"
        :subtitle="requestSubtitle(item)"
        rounded="lg"
      >
        <template #prepend>
          <v-avatar
            color="primary"
            :class="{ 'friend-requests-list__avatar--premium': isPremiumRequestUser(item) }"
            size="54"
          >
            <v-img v-if="requestAvatar(item)" :src="requestAvatar(item)" alt="Аватар пользователя" cover />
            <span v-else class="text-caption font-weight-bold">{{ avatarText(item) }}</span>
          </v-avatar>
        </template>

        <template #title>
          <div class="friend-requests-list__title">
            <v-btn
              :class="['friend-requests-list__user-btn', { 'friend-requests-list__user-btn--premium': isPremiumRequestUser(item) }]"
              variant="text"
              @click="emit('openUser', requestUserId(item))"
            >
              {{ requestTitle(item) }}
            </v-btn>
            <v-icon
              v-if="isPremiumRequestUser(item)"
              class="friend-requests-list__premium-icon"
              color="warning"
              icon="mdi-crown"
              size="18"
            />
          </div>
        </template>

        <template #append>
          <div class="friend-requests-list__actions">
            <template v-if="isIncomingMode">
              <v-btn
                :disabled="item.status !== 'pending'"
                :loading="loadingIds.includes(item.id)"
                color="success"
                size="small"
                variant="outlined"
                @click="emit('accept', item.id)"
              >
                Принять
              </v-btn>
              <v-btn
                :disabled="item.status !== 'pending'"
                :loading="loadingIds.includes(item.id)"
                color="error"
                size="small"
                variant="outlined"
                @click="emit('reject', item.id)"
              >
                Отклонить
              </v-btn>
            </template>

            <v-btn
              v-else
              :disabled="item.status !== 'pending'"
              :loading="loadingIds.includes(item.id)"
              color="warning"
              size="small"
              variant="outlined"
              @click="emit('cancel', item.id)"
            >
              Отменить
            </v-btn>
          </div>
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
.friend-requests-list__title {
  display: flex;
  align-items: center;
  gap: var(--app-space-2);
  flex-wrap: wrap;
}

.friend-requests-list__actions {
  display: flex;
  gap: var(--app-space-2);
  flex-wrap: wrap;
  justify-content: flex-end;
}

.friend-requests-list__user-btn {
  min-width: 0;
  padding: 0;
  text-transform: none;
  font-weight: 700;
}

.friend-requests-list__user-btn--premium {
  color: color-mix(in srgb, rgb(var(--v-theme-warning)) 72%, currentColor);
}

.friend-requests-list__avatar--premium {
  box-shadow:
    0 0 0 2px rgba(var(--v-theme-warning), 0.52),
    0 0 0 6px rgba(var(--v-theme-warning), 0.14);
}

.friend-requests-list__premium-icon {
  opacity: 0.95;
}

.friend-requests-list__item--premium {
  background:
    radial-gradient(circle at right top, rgba(var(--v-theme-primary), 0.12), transparent 46%),
    radial-gradient(circle at left bottom, rgba(var(--v-theme-secondary), 0.08), transparent 40%),
    rgb(var(--v-theme-surface));
  border: 1px solid rgba(var(--v-theme-on-surface), 0.08);
  box-shadow: var(--app-shadow-1);
}
</style>
