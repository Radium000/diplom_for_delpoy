<script setup>
import { computed } from 'vue'
import { useSnackbar } from '@/composables/useSnackbar'

const { active, dismissActive } = useSnackbar()

const model = computed({
  get() {
    return Boolean(active.value)
  },
  set(nextValue) {
    if (!nextValue) {
      dismissActive()
    }
  },
})
</script>

<template>
  <v-snackbar v-model="model" :timeout="active?.timeout" location="bottom right">
    <strong v-if="active?.title">{{ active.title }}</strong>
    <div>{{ active?.text }}</div>

    <template #actions>
      <v-btn variant="text" @click="dismissActive">Закрыть</v-btn>
    </template>
  </v-snackbar>
</template>
