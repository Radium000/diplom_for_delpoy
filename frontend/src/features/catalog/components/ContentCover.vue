<script setup>
import { computed } from 'vue'

const props = defineProps({
  coverUrl: {
    type: String,
    default: '',
  },
  title: {
    type: String,
    default: '',
  },
  type: {
    type: String,
    default: '',
  },
  ratio: {
    type: Number,
    default: 0.68,
  },
})

const hasCover = computed(() => typeof props.coverUrl === 'string' && props.coverUrl.length > 0)
const ratioStyle = computed(() => ({ aspectRatio: String(props.ratio) }))

const typeLabel = computed(() => {
  const map = {
    game: 'Игра',
    movie: 'Фильм',
    book: 'Книга',
    season: 'Сериал',
    series: 'Сериал',
  }

  return map[props.type] || 'Контент'
})
</script>

<template>
  <div class="content-cover" :style="ratioStyle">
    <v-img
      v-if="hasCover"
      :alt="title || 'Обложка произведения'"
      :src="coverUrl"
      class="content-cover__img"
      cover
    />

    <div v-else class="content-cover__placeholder">
      <v-icon icon="mdi-image-off-outline" size="34" />
      <span class="content-cover__type">{{ typeLabel }}</span>
    </div>
  </div>
</template>

<style scoped>
.content-cover {
  position: relative;
  width: 100%;
  background: transparent;
  overflow: hidden;
}

.content-cover__img {
  position: absolute;
  inset: 0;
}

.content-cover__placeholder {
  position: absolute;
  inset: 0;
  display: grid;
  place-content: center;
  justify-items: center;
  gap: var(--app-space-2);
  text-align: center;
  color: rgba(var(--v-theme-on-surface), 0.74);
  background:
    radial-gradient(circle at 20% 20%, var(--app-cover-placeholder-accent-1), transparent 50%),
    radial-gradient(circle at 80% 80%, var(--app-cover-placeholder-accent-2), transparent 48%),
    var(--app-cover-placeholder-base);
}

.content-cover__type {
  font-size: 0.8rem;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}
</style>
