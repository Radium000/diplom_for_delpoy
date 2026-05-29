<script setup>
import LibraryItemCard from '@/features/library/components/LibraryItemCard.vue'

defineProps({
  items: {
    type: Array,
    default: () => [],
  },
  readOnly: {
    type: Boolean,
    default: false,
  },
  hasNext: {
    type: Boolean,
    default: false,
  },
  loadMoreError: {
    type: String,
    default: '',
  },
  statusLoadingIds: {
    type: Array,
    default: () => [],
  },
  ratingLoadingIds: {
    type: Array,
    default: () => [],
  },
  deletingIds: {
    type: Array,
    default: () => [],
  },
})

const emit = defineEmits(['openContent', 'changeStatus', 'changeRating', 'remove', 'loadMore', 'retryLoadMore'])

function onLoad({ done }) {
  emit('loadMore', done)
}
</script>

<template>
  <v-infinite-scroll
    :empty-text="hasNext ? '' : 'Достигнут конец списка.'"
    load-more-text="Загрузить еще"
    margin="120"
    mode="intersect"
    @load="onLoad"
  >
    <v-row>
      <v-col
        v-for="item in items"
        :key="item.id"
        cols="12"
        md="6"
      >
        <LibraryItemCard
          :deleting="deletingIds.includes(item.id)"
          :item="item"
          :rating-loading="ratingLoadingIds.includes(item.id)"
          :read-only="readOnly"
          :status-loading="statusLoadingIds.includes(item.id)"
          @change-rating="emit('changeRating', $event)"
          @change-status="emit('changeStatus', $event)"
          @open-content="emit('openContent', $event)"
          @remove="emit('remove', $event)"
        />
      </v-col>
    </v-row>
  </v-infinite-scroll>

  <v-alert v-if="loadMoreError" class="mt-4" type="error" variant="tonal">
    <p>{{ loadMoreError }}</p>
    <v-btn class="mt-2" color="error" variant="outlined" @click="emit('retryLoadMore')">
      Повторить подгрузку
    </v-btn>
  </v-alert>
</template>
