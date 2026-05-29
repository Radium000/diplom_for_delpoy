<script setup>
import AppPage from '@/components/ui/AppPage.vue'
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
  <AppPage :title="title" subtitle="Раздел находится в очереди реализации по roadmap.">
    <SectionCard>
      <p class="mb-4">{{ description }}</p>
      <v-alert type="info" variant="tonal">
        Реализация этой страницы запланирована в следующих шагах roadmap.
      </v-alert>
    </SectionCard>
  </AppPage>
</template>
