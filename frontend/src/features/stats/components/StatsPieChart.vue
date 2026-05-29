<script setup>
import { computed } from 'vue'

const props = defineProps({
  items: {
    type: Array,
    default: () => [],
  },
  legendPosition: {
    type: String,
    default: 'right',
  },
  size: {
    type: Number,
    default: 280,
  },
  emptyText: {
    type: String,
    default: 'Нет данных',
  },
})

const numberFormatter = new Intl.NumberFormat('ru-RU', { useGrouping: true })

const normalizedItems = computed(() =>
  (props.items || []).map((item) => ({
    key: item?.key,
    title: item?.title || String(item?.key || ''),
    value: Number.isFinite(Number(item?.value)) ? Number(item.value) : 0,
    color: item?.color,
  })),
)

const hasData = computed(() => normalizedItems.value.some((item) => item.value > 0))
const total = computed(() => normalizedItems.value.reduce((sum, item) => sum + item.value, 0))

const pieLegendConfig = computed(() => ({
  position: props.legendPosition,
}))

const pieTooltip = computed(() => ({
  subtitleFormat: (segment) => {
    const currentTotal = total.value
    const percent = currentTotal > 0 ? ((100 * segment.value) / currentTotal).toFixed(1) : '0.0'
    return `${formatNumber(segment.value)} шт. (${percent}%)`
  },
}))

const legendListWidth = computed(() => (props.legendPosition === 'bottom' ? undefined : 300))

const legendListClass = computed(() =>
  props.legendPosition === 'bottom'
    ? ['py-0', 'bg-transparent', 'stats-pie-chart__legend-list--bottom']
    : ['py-0', 'bg-transparent'],
)

function formatNumber(value) {
  return numberFormatter.format(Number(value) || 0)
}
</script>

<template>
  <div class="stats-pie-chart">
    <v-pie
      v-if="hasData"
      :animation="true"
      :items="normalizedItems"
      :legend="pieLegendConfig"
      :size="size"
      :tooltip="pieTooltip"
      class="pa-3 justify-center"
      gap="2"
      hide-slice
      inner-cut="70"
      rounded="2"
      reveal
    >
      <template #legend="{ items, toggle, isActive }">
        <v-list :class="legendListClass" density="compact" :width="legendListWidth">
          <v-list-item
            v-for="item in items"
            :key="item.key"
            :class="['my-1', { 'opacity-40': !isActive(item) }]"
            :title="item.title"
            rounded="lg"
            link
            @click="toggle(item)"
          >
            <template #prepend>
              <v-avatar :color="item.color" :size="16" />
            </template>

            <template #append>
              <div class="font-weight-bold">{{ formatNumber(item.value) }}</div>
            </template>
          </v-list-item>
        </v-list>
      </template>

      <template #center>
        <div class="text-center">
          <div class="stats-pie-chart__total">{{ formatNumber(total) }}</div>
          <div class="stats-pie-chart__label">Всего</div>
        </div>
      </template>
    </v-pie>

    <div v-else class="stats-pie-chart__empty text-body-2 text-medium-emphasis">
      {{ emptyText }}
    </div>
  </div>
</template>

<style scoped>
.stats-pie-chart {
  width: 100%;
}

.stats-pie-chart__total {
  font-size: 1.8rem;
  line-height: 1;
  font-weight: 700;
}

.stats-pie-chart__label {
  margin-top: 4px;
  opacity: 0.72;
}

.stats-pie-chart__empty {
  min-height: 180px;
  display: grid;
  place-items: center;
}

.stats-pie-chart__legend-list--bottom {
  width: 100%;
  max-width: 100%;
}

:deep(.stats-pie-chart__legend-list--bottom .v-list-item__content) {
  min-width: 0;
}

:deep(.stats-pie-chart__legend-list--bottom .v-list-item-title) {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
