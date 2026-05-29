<script setup>
defineProps({
  loading: {
    type: Boolean,
    default: false,
  },
  hasUnread: {
    type: Boolean,
    default: false,
  },
  hasRead: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['markAllRead', 'clearRead'])
</script>

<template>
  <div class="notifications-toolbar">
    <v-btn
      :disabled="loading || !hasUnread"
      :loading="loading"
      color="primary"
      prepend-icon="mdi-check-all"
      variant="outlined"
      @click="emit('markAllRead')"
    >
      Отметить все прочитанными
    </v-btn>

    <v-btn
      :disabled="loading || !hasRead"
      :loading="loading"
      color="error"
      prepend-icon="mdi-delete-sweep-outline"
      variant="outlined"
      @click="emit('clearRead')"
    >
      Очистить прочитанные
    </v-btn>
  </div>
</template>

<style scoped>
.notifications-toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: var(--app-space-2);
  justify-content: flex-end;
}
</style>
