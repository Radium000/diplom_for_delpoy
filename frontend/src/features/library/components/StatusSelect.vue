<script setup>
const props = defineProps({
  modelValue: {
    type: String,
    default: null,
  },
  disabled: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['update:modelValue'])

const STATUS_OPTIONS = Object.freeze([
  { title: 'В планах', value: 'planned' },
  { title: 'В процессе', value: 'in_progress' },
  { title: 'Завершено', value: 'completed' },
  { title: 'Брошено', value: 'dropped' },
])
</script>

<template>
  <v-select
    :disabled="disabled"
    :items="STATUS_OPTIONS"
    item-title="title"
    item-value="value"
    label="Статус"
    :model-value="modelValue"
    single-line
    variant="outlined"
    density="compact"
    hide-details
    @update:model-value="emit('update:modelValue', $event)"
  />
</template>
