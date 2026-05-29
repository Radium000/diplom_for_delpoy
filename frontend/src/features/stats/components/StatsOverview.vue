<script setup>
import { computed } from 'vue'
import { useDisplay } from 'vuetify'
import StatsPieChart from '@/features/stats/components/StatsPieChart.vue'

const props = defineProps({
  stats: {
    type: Object,
    required: true,
  },
})

const byTypeEntries = computed(() => Object.entries(props.stats?.by_type || {}))
const byStatusByType = computed(() => props.stats?.by_status_by_type || {})
const typeColumns = Object.freeze(['movie', 'book', 'game', 'season'])
const typeColorMap = Object.freeze({
  movie: '#2b59ff',
  book: '#00a884',
  game: '#ff6b00',
  season: '#8c4bff',
})

const { mdAndUp } = useDisplay()

const pieItems = computed(() => {
  const byType = Object.fromEntries(byTypeEntries.value)
  const knownOrder = typeColumns
  const extraTypes = Object.keys(byType).filter((type) => !knownOrder.includes(type)).sort()
  const orderedTypes = [...knownOrder, ...extraTypes]

  return orderedTypes
    .map((type) => {
      const parsedCount = Number(byType[type])
      return {
        key: type,
        title: typeLabel(type),
        value: Number.isFinite(parsedCount) ? parsedCount : 0,
        color: typeColorMap[type] || '#00a6c8',
      }
    })
    .filter((item) => item.value > 0)
})

const pieLegendConfig = computed(() => ({ position: mdAndUp.value ? 'right' : 'bottom' }))

const statusRows = computed(() => {
  const keys = Object.keys(byStatusByType.value)
  const preferredOrder = ['planned', 'in_progress', 'completed', 'dropped']
  const ordered = preferredOrder.filter((key) => keys.includes(key))
  const extra = keys.filter((key) => !preferredOrder.includes(key)).sort()
  return [...ordered, ...extra]
})

const statusPieCards = computed(() => {
  const rows = statusRows.value
  if (!rows.length) {
    return []
  }

  return rows.map((status) => {
    const row = byStatusByType.value?.[status] || {}
    const items = typeColumns.map((type) => ({
      key: type,
      title: typeLabel(type),
      value: Number(row?.[type]) || 0,
      color: typeColorMap[type] || '#00a6c8',
    }))

    return {
      key: status,
      title: statusLabel(status),
      items,
    }
  })
})

function typeLabel(value) {
  const map = {
    game: 'Игры',
    movie: 'Фильмы',
    book: 'Книги',
    season: 'Сериалы',
  }

  return map[value] || value
}

function statusLabel(value) {
  const map = {
    planned: 'В планах',
    in_progress: 'В процессе',
    completed: 'Завершено',
    dropped: 'Брошено',
  }

  return map[value] || value
}
</script>

<template>
  <div class="stats-overview">
    <v-card border rounded="lg">
      <v-card-title>Распределение по типам</v-card-title>
      <v-card-text>
        <StatsPieChart
          v-if="pieItems.length"
          :items="pieItems"
          :legend-position="pieLegendConfig.position"
          :size="280"
          class="mt-3"
        />

        <v-table v-else density="compact" hover>
          <thead>
            <tr>
              <th>Тип</th>
              <th class="text-right">Количество</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="([type, count], index) in byTypeEntries" :key="`type-${type}-${index}`">
              <td>{{ typeLabel(type) }}</td>
              <td class="text-right">{{ count }}</td>
            </tr>
            <tr v-if="byTypeEntries.length === 0">
              <td colspan="2">Нет данных</td>
            </tr>
          </tbody>
        </v-table>


      </v-card-text>
    </v-card>

    <v-card border rounded="lg">
      <v-card-title>Распределение по статусам и типам</v-card-title>
      <v-card-text>
        <v-row v-if="statusPieCards.length" class="ma-0" dense>
          <v-col
            v-for="card in statusPieCards"
            :key="`status-pie-${card.key}`"
            cols="12"
            lg="3"
            md="6"
            sm="6"
          >
            <v-sheet border rounded="lg" class="pa-3 h-100">
              <p class="text-subtitle-2 font-weight-bold mb-2">{{ card.title }}</p>

              <StatsPieChart
                :items="card.items"
                empty-text="Нет записей"
                legend-position="bottom"
                :size="220"
              />
            </v-sheet>
          </v-col>
        </v-row>

        <v-table v-else density="compact" hover>
          <thead>
            <tr>
              <th>Статус</th>
              <th class="text-right">Фильмы</th>
              <th class="text-right">Книги</th>
              <th class="text-right">Игры</th>
              <th class="text-right">Сериалы</th>
              <th class="text-right">Общее</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="statusRows.length === 0">
              <td colspan="6">Нет данных</td>
            </tr>
          </tbody>
        </v-table>
      </v-card-text>
    </v-card>
  </div>
</template>

<style scoped>
.stats-overview {
  display: grid;
  gap: var(--app-space-4);
}
</style>
