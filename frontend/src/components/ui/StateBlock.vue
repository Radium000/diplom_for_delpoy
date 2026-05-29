<script setup>
import { computed } from 'vue'

const props = defineProps({
  state: {
    type: String,
    default: 'success',
    validator: (value) => ['loading', 'empty', 'error', 'success'].includes(value),
  },
  title: {
    type: String,
    default: '',
  },
  message: {
    type: String,
    default: '',
  },
  retryText: {
    type: String,
    default: 'Повторить',
  },
})

defineEmits(['retry'])

const computedTitle = computed(() => {
  if (props.title) {
    return props.title
  }

  const defaults = {
    loading: 'Загрузка',
    empty: 'Пусто',
    error: 'Ошибка',
  }

  return defaults[props.state] || ''
})

const computedMessage = computed(() => {
  if (props.message) {
    return props.message
  }

  const defaults = {
    loading: 'Подождите, данные загружаются.',
    empty: 'Ничего не найдено.',
    error: 'Не удалось загрузить данные.',
  }

  return defaults[props.state] || ''
})
</script>

<template>
  <div v-if="state !== 'success'" class="state-block">
    <v-sheet border class="state-block__surface" rounded="lg">
      <div v-if="state === 'loading'" class="state-block__loading">
        <v-progress-circular color="primary" indeterminate />
        <div>
          <p class="state-block__title">{{ computedTitle }}</p>
          <p class="state-block__text">{{ computedMessage }}</p>
        </div>
      </div>

      <v-empty-state
        v-else-if="state === 'empty'"
        :title="computedTitle"
        :text="computedMessage"
        icon="mdi-database-off-outline"
      />

      <v-alert v-else type="error" variant="tonal">
        <p class="state-block__title">{{ computedTitle }}</p>
        <p class="state-block__text">{{ computedMessage }}</p>
        <v-btn class="mt-3" color="error" variant="outlined" @click="$emit('retry')">
          {{ retryText }}
        </v-btn>
      </v-alert>
    </v-sheet>
  </div>
</template>

<style scoped>
.state-block {
  width: 100%;
}

.state-block__surface {
  padding: var(--app-space-5);
  background: color-mix(in srgb, var(--v-theme-surface) 92%, white);
}

.state-block__loading {
  display: flex;
  align-items: center;
  gap: var(--app-space-4);
}

.state-block__title {
  font-weight: 700;
}

.state-block__text {
  opacity: 0.82;
}

@media (max-width: 700px) {
  .state-block__surface {
    padding: var(--app-space-4);
  }
}
</style>
