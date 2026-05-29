<script setup>
defineProps({
  reason: {
    type: String,
    default: 'Доступ к разделу ограничен настройками приватности пользователя.',
  },
})
</script>

<template>
  <v-alert border="start" color="warning" icon="mdi-lock" type="warning" variant="tonal">
    <p class="text-subtitle-2">Доступ ограничен</p>
    <p>{{ reason }}</p>
  </v-alert>
</template>
