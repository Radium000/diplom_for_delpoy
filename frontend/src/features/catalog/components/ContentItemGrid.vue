<script setup>
import ContentItemCard from '@/features/catalog/components/ContentItemCard.vue'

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
})

const emit = defineEmits(['open', 'loadMore', 'retryLoadMore'])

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
    <v-row class="content-item-grid__row" density="comfortable">
      <v-col
        v-for="item in items"
        :key="item.id"
        cols="12"
        lg="3"
        md="6"
      >
        <ContentItemCard :item="item" @open="emit('open', $event)" />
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

<style scoped>
.content-item-grid__row {
  margin: 0;
}
</style>
