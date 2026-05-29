<script setup>
defineProps({
  modelValue: {
    type: String,
    required: true,
  },
  incomingCount: {
    type: Number,
    default: 0,
  },
  outgoingCount: {
    type: Number,
    default: 0,
  },
})

const emit = defineEmits(['update:modelValue'])
</script>

<template>
  <v-tabs
    :model-value="modelValue"
    color="primary"
    density="comfortable"
    @update:model-value="emit('update:modelValue', $event)"
  >
    <v-tab value="incoming">Входящие ({{ incomingCount }})</v-tab>
    <v-tab value="outgoing">Исходящие ({{ outgoingCount }})</v-tab>
  </v-tabs>
</template>
