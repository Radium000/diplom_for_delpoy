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
  <div class="manage-section-intro">
    <div class="manage-section-intro__text">
      <h2 class="manage-section-intro__title">{{ title }}</h2>
      <p v-if="subtitle" class="manage-section-intro__subtitle">{{ subtitle }}</p>
    </div>

    <div v-if="$slots.actions" class="manage-section-intro__actions">
      <slot name="actions" />
    </div>
  </div>
</template>

<style scoped>
.manage-section-intro {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--app-space-3);
  flex-wrap: wrap;
}

.manage-section-intro__text {
  display: grid;
  gap: var(--app-space-1);
}

.manage-section-intro__title {
  font-size: 1.2rem;
  font-weight: 700;
  line-height: 1.25;
}

.manage-section-intro__subtitle {
  opacity: 0.82;
}

.manage-section-intro__actions {
  display: flex;
  align-items: center;
  gap: var(--app-space-2);
  flex-wrap: wrap;
}
</style>
