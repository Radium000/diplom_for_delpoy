<script setup>
defineProps({
  modelValue: {
    type: String,
    required: true,
  },
  friendsCount: {
    type: Number,
    default: 0,
  },
  searchCount: {
    type: Number,
    default: 0,
  },
  requestsCount: {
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
    <v-tab value="friends">Друзья ({{ friendsCount }})</v-tab>
    <v-tab value="search">Поиск ({{ searchCount }})</v-tab>
    <v-tab value="requests">Заявки ({{ requestsCount }})</v-tab>
  </v-tabs>
</template>
