<script setup>
import { computed, ref, watch } from 'vue'

const props = defineProps({
  modelValue: {
    type: String,
    default: '',
  },
  loading: {
    type: Boolean,
    default: false,
  },
  errorText: {
    type: String,
    default: '',
  },
})

const emit = defineEmits(['search', 'update:modelValue'])

const queryInput = ref(props.modelValue || '')
const localErrorText = ref('')

const combinedErrorText = computed(() => localErrorText.value || props.errorText)

function submitSearch() {
  const query = queryInput.value.trim()
  if (query.length < 2) {
    localErrorText.value = 'Введите минимум 2 символа username для поиска.'
    return
  }

  localErrorText.value = ''
  emit('update:modelValue', query)
  emit('search', query)
}

watch(
  () => props.modelValue,
  (value) => {
    queryInput.value = value || ''
  },
)

watch(
  queryInput,
  (value) => {
    emit('update:modelValue', value)
  },
)

watch(
  () => props.errorText,
  () => {
    if (!props.errorText) {
      localErrorText.value = ''
    }
  },
)
</script>

<template>
  <div class="friend-search-form">
    <div class="friend-search-form__controls">
      <v-text-field
        v-model="queryInput"
        class="friend-search-form__field"
        :disabled="loading"
        density="comfortable"
        hide-details="auto"
        label="Username"
        placeholder="Например, witcher_fan"
        variant="outlined"
        @keydown.enter.prevent="submitSearch"
      />

      <v-btn
        :loading="loading"
        color="primary"
        density="comfortable"
        height="48"
        prepend-icon="mdi-magnify"
        @click="submitSearch"
      >
        Найти
      </v-btn>
    </div>

    <v-alert v-if="combinedErrorText" type="error" variant="tonal">
      {{ combinedErrorText }}
    </v-alert>
  </div>
</template>

<style scoped>
.friend-search-form {
  display: grid;
  gap: var(--app-space-3);
}

.friend-search-form__controls {
  display: flex;
  align-items: flex-start;
  width: 100%;
  gap: var(--app-space-3);
}

.friend-search-form__field {
  flex: 1;
  min-width: 220px;
}

@media (max-width: 720px) {
  .friend-search-form__controls {
    flex-direction: column;
  }

  .friend-search-form__field {
    width: 100%;
  }
}
</style>
