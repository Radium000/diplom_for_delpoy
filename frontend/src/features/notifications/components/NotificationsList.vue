<script setup>
import NotificationItem from '@/features/notifications/components/NotificationItem.vue'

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
  markReadLoadingIds: {
    type: Array,
    default: () => [],
  },
})

const emit = defineEmits(['markRead', 'openTarget', 'loadMore', 'retryLoadMore'])

function onLoad({ done }) {
  emit('loadMore', done)
}
</script>

<template>
  <v-infinite-scroll
    v-if="hasNext"
    :empty-text="''"
    load-more-text="Загрузить еще"
    margin="120"
    mode="intersect"
    @load="onLoad"
  >
    <v-list lines="three">
      <NotificationItem
        v-for="item in items"
        :key="item.id"
        :item="item"
        :loading="markReadLoadingIds.includes(item.id)"
        @mark-read="emit('markRead', $event)"
        @open-target="emit('openTarget', $event)"
      />
    </v-list>
  </v-infinite-scroll>

  <template v-else>
    <v-list lines="three">
      <NotificationItem
        v-for="item in items"
        :key="item.id"
        :item="item"
        :loading="markReadLoadingIds.includes(item.id)"
        @mark-read="emit('markRead', $event)"
        @open-target="emit('openTarget', $event)"
      />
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
