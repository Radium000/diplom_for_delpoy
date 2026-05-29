<script setup>
import ContentItemCard from '@/features/catalog/components/ContentItemCard.vue'

const props = defineProps({
  title: {
    type: String,
    required: true,
  },
  subtitle: {
    type: String,
    default: '',
  },
  items: {
    type: Array,
    default: () => [],
  },
  horizontalScroll: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['openContent'])
</script>

<template>
  <section class="home-content-shelf">
    <div class="home-content-shelf__header">
      <h3 class="text-h6 font-weight-bold">{{ title }}</h3>
      <p v-if="subtitle" class="text-body-2 home-content-shelf__subtitle">{{ subtitle }}</p>
    </div>

    <v-alert v-if="items.length === 0" type="info" variant="tonal">
      Пока нет данных для этой секции.
    </v-alert>

    <v-slide-group
      v-else-if="horizontalScroll"
      class="home-content-shelf__slider"
      show-arrows="always"
    >
        <div
          v-for="item in items"
          :key="item.id"
          class="home-content-shelf__slide-item"
        >
          <ContentItemCard :item="item" @open="emit('openContent', $event)" />
        </div>
    </v-slide-group>

    <v-row v-else class="home-content-shelf__row" density="comfortable">
      <v-col
        v-for="item in items"
        :key="item.id"
        cols="12"
        sm="6"
        md="4"
        lg="3"
      >
        <ContentItemCard :item="item" @open="emit('openContent', $event)" />
      </v-col>
    </v-row>
  </section>
</template>

<style scoped>
.home-content-shelf {
  display: grid;
  gap: var(--app-space-4);
}

.home-content-shelf__header {
  display: grid;
  gap: var(--app-space-1);
}

.home-content-shelf__subtitle {
  opacity: 0.82;
}

.home-content-shelf__row {
  margin: 0;
}

.home-content-shelf__slider {
  margin: 0;
  position: relative;
}


.home-content-shelf__slider :deep(.v-slide-group__container) {
  margin: 0;
}

.home-content-shelf__slider :deep(.v-slide-group__content) {
  padding: var(--app-space-3) !important;
  gap: var(--app-space-4);
}

.home-content-shelf__slide-item {
  width: clamp(220px, 24vw, 290px);
  min-width: clamp(220px, 24vw, 290px);
  flex: 0 0 auto;
}

.home-content-shelf__slider :deep(.v-slide-group__prev),
.home-content-shelf__slider :deep(.v-slide-group__next) {
  position: absolute;
  top: 0;
  bottom: 0;
  z-index: 3;
  width: 44px;
  min-width: 0 !important;
  flex: 0 0 0 !important;
  margin: 0;
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.2s ease;
  background: transparent;
}

.home-content-shelf__slider :deep(.v-slide-group__prev) {
  left: 0;
}

.home-content-shelf__slider :deep(.v-slide-group__next) {
  right: 0;
}

.home-content-shelf__slider:hover :deep(.v-slide-group__prev:not(.v-slide-group__prev--disabled)),
.home-content-shelf__slider:hover :deep(.v-slide-group__next:not(.v-slide-group__next--disabled)) {
  opacity: 0.78;
  pointer-events: auto;
}

.home-content-shelf__slider :deep(.v-slide-group__prev--disabled),
.home-content-shelf__slider :deep(.v-slide-group__next--disabled) {
  display: none;
}
</style>
