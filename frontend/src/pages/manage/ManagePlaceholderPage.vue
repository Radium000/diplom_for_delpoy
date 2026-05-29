<script setup>
import SectionCard from '@/components/ui/SectionCard.vue'

defineProps({
  title: {
    type: String,
    required: true,
  },
  description: {
    type: String,
    default: '',
  },
})
</script>

<template>
  <SectionCard>
    <div class="manage-placeholder">
      <h2 class="manage-placeholder__title">{{ title }}</h2>
      <p v-if="description" class="manage-placeholder__description">
        {{ description }}
      </p>
      <v-alert type="info" variant="tonal">
        Раздел подготовлен в рамках G.1. Детальная реализация будет добавлена на следующих шагах roadmap.
      </v-alert>
    </div>
  </SectionCard>
</template>

<style scoped>
.manage-placeholder {
  display: grid;
  gap: var(--app-space-3);
}

.manage-placeholder__title {
  font-size: 1.15rem;
  font-weight: 700;
  line-height: 1.25;
}

.manage-placeholder__description {
  opacity: 0.82;
}
</style>
