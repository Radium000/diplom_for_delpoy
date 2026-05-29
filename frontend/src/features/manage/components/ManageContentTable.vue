<script setup>
import { computed } from 'vue'

const props = defineProps({
  items: {
    type: Array,
    default: () => [],
  },
  loading: {
    type: Boolean,
    default: false,
  },
  page: {
    type: Number,
    default: 1,
  },
  pageSize: {
    type: Number,
    default: 12,
  },
  totalCount: {
    type: Number,
    default: 0,
  },
})

const emit = defineEmits(['update:page', 'edit'])

const totalPages = computed(() => {
  if (!props.totalCount || !props.pageSize) {
    return 1
  }

  return Math.max(1, Math.ceil(props.totalCount / props.pageSize))
})

function typeLabel(value) {
  const map = {
    game: 'Игра',
    movie: 'Фильм',
    book: 'Книга',
    season: 'Сериал',
    series: 'Сериал',
  }

  return map[value] || value || 'Неизвестно'
}

function formatDate(value) {
  if (!value) {
    return 'Не указана'
  }

  const parsed = new Date(value)

  if (Number.isNaN(parsed.getTime())) {
    return value
  }

  return parsed.toLocaleDateString('ru-RU')
}

function formatRating(value) {
  const rating = Number(value)
  if (!Number.isFinite(rating)) {
    return '—'
  }

  return rating.toFixed(1)
}
</script>

<template>
  <div class="manage-content-table">
    <v-table hover>
      <thead>
        <tr>
          <th class="text-left">ID</th>
          <th class="text-left">Название</th>
          <th class="text-left">Тип</th>
          <th class="text-left">Дата выхода</th>
          <th class="text-left">Рейтинг</th>
          <th class="text-left">Оценок</th>
          <th class="text-right">Действия</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in items" :key="item.id">
          <td>{{ item.id }}</td>
          <td>
            <router-link :to="`/catalog/${item.id}`" class="manage-content-table__title-link">
              {{ item.title || 'Без названия' }}
            </router-link>
          </td>
          <td>{{ typeLabel(item.type) }}</td>
          <td>{{ formatDate(item.release_date) }}</td>
          <td>{{ formatRating(item.average_rating) }}</td>
          <td>{{ item.ratings_count ?? 0 }}</td>
          <td class="text-right">
            <v-btn
              :to="`/catalog/manage/content/${item.id}/edit/${item.type}`"
              icon="mdi-pencil-outline"
              size="small"
              variant="text"
              @click="emit('edit', item)"
            />
          </td>
        </tr>
      </tbody>
    </v-table>

    <div class="manage-content-table__footer">
      <span class="text-body-2">Всего записей: {{ totalCount }}</span>

      <v-pagination
        :disabled="loading"
        :length="totalPages"
        :model-value="page"
        density="comfortable"
        rounded
        total-visible="6"
        @update:model-value="emit('update:page', $event)"
      />
    </div>
  </div>
</template>

<style scoped>
.manage-content-table {
  display: grid;
  gap: var(--app-space-3);
}

.manage-content-table__title-link {
  color: inherit;
  text-decoration: none;
  font-weight: 600;
}

.manage-content-table__title-link:hover {
  text-decoration: underline;
}

.manage-content-table__footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--app-space-3);
  flex-wrap: wrap;
}
</style>
