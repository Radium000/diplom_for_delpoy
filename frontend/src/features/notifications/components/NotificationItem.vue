<script setup>
const props = defineProps({
  item: {
    type: Object,
    required: true,
  },
  loading: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['markRead', 'openTarget'])

function typeLabel(type) {
  const map = {
    friend_request: 'Запрос в друзья',
    friend_library_add: 'Обновление медиатеки друга',
    comment_reply: 'Ответ на комментарий',
  }

  return map[type] || type
}

function typeIcon(type) {
  const map = {
    friend_request: 'mdi-account-plus-outline',
    friend_library_add: 'mdi-bookshelf',
    comment_reply: 'mdi-comment-reply-outline',
  }

  return map[type] || 'mdi-bell-outline'
}

function actorUsername(item) {
  return item?.actor_user?.username || ''
}

function actorAvatar(item) {
  return item?.actor_user?.avatar || ''
}

function contentId(item) {
  const id = Number(item?.content?.id)
  return Number.isInteger(id) && id > 0 ? id : null
}

function openLabel(item) {
  if (item?.type === 'friend_request') {
    return 'К заявке'
  }

  return item?.type === 'comment_reply' ? 'К ответу' : 'Открыть'
}

function contentTitle(item) {
  const title = String(item?.content?.title || '').trim()
  if (title) {
    return title
  }

  return ''
}

function description(item) {
  const actor = actorUsername(item)
  const title = contentTitle(item)

  if (item?.type === 'friend_request') {
    return actor ? `${actor} отправил(а) вам запрос в друзья.` : 'Новый запрос в друзья.'
  }

  if (item?.type === 'friend_library_add') {
    if (actor && title) {
      return `${actor} добавил(а) в медиатеку: «${title}».`
    }
    if (actor) {
      return `${actor} добавил(а) новое произведение в медиатеку.`
    }
    return 'Друг добавил новое произведение в медиатеку.'
  }

  if (item?.type === 'comment_reply') {
    if (actor && title) {
      return `${actor} ответил(а) на ваш комментарий к «${title}».`
    }
    if (actor) {
      return `${actor} ответил(а) на ваш комментарий.`
    }
    return 'Есть новый ответ на ваш комментарий.'
  }

  return item?.related_object_id ? `ID объекта: ${item.related_object_id}` : 'Новое уведомление.'
}

function hasTarget(item) {
  if (item?.type === 'friend_request') {
    return true
  }

  return Boolean(contentId(item))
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
</script>

<template>
  <v-list-item
    :subtitle="description(item)"
    rounded="lg"
  >
    <template #prepend>
      <v-avatar size="44" color="primary">
        <v-img v-if="actorAvatar(item)" :src="actorAvatar(item)" alt="Аватар автора уведомления" cover />
        <v-icon v-else :icon="typeIcon(item.type)" />
      </v-avatar>
    </template>

    <template #title>
      <div class="notification-item__title">
        <span class="notification-item__title-text">{{ typeLabel(item.type) }}</span>
        <span class="text-caption notification-item__date">{{ formatDate(item.created_at) }}</span>
        <v-chip v-if="!item.is_read" color="primary" size="x-small" variant="tonal">
          Новое
        </v-chip>
      </div>
    </template>

    <template #append>
      <div class="notification-item__append">
        <v-chip v-if="contentTitle(item)" size="small" prepend-icon="mdi-book-open-variant" variant="tonal">
          {{ contentTitle(item) }}
        </v-chip>

        <v-btn
          v-if="hasTarget(item)"
          size="small"
          variant="text"
          @click="emit('openTarget', item)"
        >
          {{ openLabel(item) }}
        </v-btn>

        <v-btn
          v-if="!item.is_read"
          :loading="loading"
          color="primary"
          size="small"
          variant="outlined"
          @click="emit('markRead', item.id)"
        >
          Прочитано
        </v-btn>
      </div>
    </template>
  </v-list-item>
</template>

<style scoped>
.notification-item__title {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--app-space-2);
}

.notification-item__date {
  opacity: 0.76;
}

.notification-item__title-text {
  font-weight: 600;
}

.notification-item__append {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: flex-end;
  gap: var(--app-space-2);
}
</style>
