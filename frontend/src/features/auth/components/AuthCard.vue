<script setup>
defineProps({
  title: {
    type: String,
    required: true,
  },
  subtitle: {
    type: String,
    default: '',
  },
})
</script>

<template>
  <v-card class="auth-card" rounded="xl" border>
    <v-card-title class="auth-card__title text-h5 font-weight-bold">{{ title }}</v-card-title>
    <v-card-subtitle v-if="subtitle" class="auth-card__subtitle">{{ subtitle }}</v-card-subtitle>
    <v-card-text>
      <slot />
    </v-card-text>
  </v-card>
</template>

<style scoped>
.auth-card {
  width: 100%;
  height: auto;
  align-self: flex-start;
  min-height: fit-content;
  background:
    radial-gradient(circle at 8% 16%, rgba(var(--v-theme-primary), 0.18), transparent 44%),
    radial-gradient(circle at 92% 82%, rgba(var(--v-theme-secondary), 0.14), transparent 42%),
    var(--app-gradient-soft);
  box-shadow: var(--app-shadow-1);
}

.auth-card__title {
  padding-top: 22px;
  padding-bottom: 6px;
}

.auth-card__subtitle {
  opacity: 0.78;
}

.auth-card :deep(.v-card-text) {
  padding-bottom: 22px;
}
</style>
