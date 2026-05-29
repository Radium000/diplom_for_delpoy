<script setup>
defineProps({
  loading: {
    type: Boolean,
    default: false,
  },
})

defineEmits(['confirmDelete'])
</script>

<template>
  <v-card border color="error" rounded="lg" variant="tonal">
    <v-card-title class="text-error">Опасная зона</v-card-title>
    <v-card-text>
      <p class="text-body-2 mb-4">
        Удаление аккаунта необратимо. Будут удалены ваш профиль и связанные персональные данные.
      </p>
      <v-btn :loading="loading" color="error" prepend-icon="mdi-delete" variant="elevated" @click="$emit('confirmDelete')">
        Удалить аккаунт
      </v-btn>
    </v-card-text>
  </v-card>
</template>
