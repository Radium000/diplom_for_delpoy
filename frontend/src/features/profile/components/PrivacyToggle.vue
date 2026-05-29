<script setup>
import { computed } from 'vue'

const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false,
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

const emit = defineEmits(['update:modelValue', 'change'])

const hintText = computed(() => {
  if (props.modelValue) {
    return 'Профиль закрыт: доступ к приватным данным только для друзей.'
  }

  return 'Профиль открыт: публичные данные доступны всем.'
})

function onUpdate(value) {
  emit('update:modelValue', value)
  emit('change', value)
}
</script>

<template>
  <v-card border rounded="lg">
    <v-card-title>Приватность профиля</v-card-title>
    <v-card-text>
      <v-switch
        :disabled="loading"
        :loading="loading"
        :model-value="modelValue"
        color="primary"
        inset
        label="Закрытый профиль"
        @update:model-value="onUpdate"
      />
      <p class="text-body-2 privacy-toggle__hint">{{ hintText }}</p>
      <v-alert v-if="errorText" class="mt-3" type="error" variant="tonal">
        {{ errorText }}
      </v-alert>
    </v-card-text>
  </v-card>
</template>

<style scoped>
.privacy-toggle__hint {
  opacity: 0.82;
}
</style>
