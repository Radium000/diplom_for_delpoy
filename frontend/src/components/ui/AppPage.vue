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
  <section class="app-page">
    <div class="app-page__body">
      <slot />
    </div>
  </section>
</template>

<style scoped>
.app-page {
  display: grid;
  gap: var(--app-space-5);
}

.app-page__body {
  display: grid;
  gap: var(--app-space-5);
}
</style>
