<script setup>
const props = defineProps({
  modelValue: {
    type: Number,
    default: null,
  },
  disabled: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['update:modelValue'])

function onUpdate(value) {
  if (!value || Number(value) <= 0) {
    emit('update:modelValue', null)
    return
  }

  const next = Math.max(1, Math.min(10, Number(value)))
  emit('update:modelValue', next)
}
</script>

<template>
  <div>
    <p class="text-body-2 mb-1">Оценка</p>
    <v-rating
      active-color="amber"
      :disabled="disabled"
      :length="10"
      :model-value="modelValue || 0"
      clearable
      density="compact"
      size="small"
      @update:model-value="onUpdate"
    />
    <p class="text-caption rating-input__hint">{{ modelValue ? `${modelValue}/10` : 'Без оценки' }}</p>
  </div>
</template>

<style scoped>
.rating-input__hint {
  opacity: 0.75;
}
</style>
