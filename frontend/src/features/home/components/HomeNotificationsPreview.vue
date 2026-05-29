<script setup>
defineProps({
  items: {
    type: Array,
    default: () => [],
  },
  unreadCount: {
    type: Number,
    default: 0,
  },
})

const emit = defineEmits(['openNotifications'])

function notificationTypeLabel(type) {
  const map = {
    friend_request: 'Запрос в друзья',
    friend_library_add: 'Обновление медиатеки друга',
    comment_reply: 'Ответ на комментарий',
  }

  return map[type] || type
}

function notificationDescription(item) {
  const actor = item?.actor_user?.username || ''
  const title = String(item?.content?.title || '').trim()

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
  <section class="home-notifications-preview">
    <div class="home-notifications-preview__header">
      <div>
        <h3 class="text-h6 font-weight-bold">Уведомления</h3>
        <p class="text-body-2 home-notifications-preview__subtitle">
          Непрочитано: {{ unreadCount }}
        </p>
      </div>

      <v-btn color="primary" prepend-icon="mdi-bell-outline" variant="outlined" @click="emit('openNotifications')">
        Все уведомления
      </v-btn>
    </div>

    <v-alert v-if="items.length === 0" type="info" variant="tonal">
      Новых уведомлений пока нет.
    </v-alert>

    <v-list v-else lines="two">
      <v-list-item
        v-for="item in items"
        :key="item.id"
        :subtitle="notificationDescription(item)"
        rounded="lg"
      >
        <template #title>
          <div class="home-notifications-preview__item-title">
            <span>{{ notificationTypeLabel(item.type) }}</span>
            <span class="text-caption home-notifications-preview__item-date">{{ formatDate(item.created_at) }}</span>
            <v-chip :color="item.is_read ? 'default' : 'primary'" size="small" variant="outlined">
              {{ item.is_read ? 'Прочитано' : 'Новое' }}
            </v-chip>
          </div>
        </template>
      </v-list-item>
    </v-list>
  </section>
</template>

<style scoped>
.home-notifications-preview {
  display: grid;
  gap: var(--app-space-4);
}

.home-notifications-preview__header {
  display: flex;
  justify-content: space-between;
  gap: var(--app-space-3);
  align-items: center;
  flex-wrap: wrap;
}

.home-notifications-preview__subtitle {
  opacity: 0.82;
}

.home-notifications-preview__item-title {
  display: flex;
  align-items: center;
  gap: var(--app-space-2);
  flex-wrap: wrap;
}

.home-notifications-preview__item-date {
  opacity: 0.76;
}
</style>
