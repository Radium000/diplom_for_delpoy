<script setup>
import { ref, onErrorCaptured } from 'vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import { useSnackbar } from '@/composables/useSnackbar'

const errorMessage = ref('')
const hasError = ref(false)
const renderKey = ref(0)
const { showError } = useSnackbar()

onErrorCaptured((error) => {
  hasError.value = true
  errorMessage.value = error instanceof Error ? error.message : 'Неизвестная ошибка страницы.'
  showError('Произошла ошибка при отрисовке страницы.')
  return false
})

function reloadPageView() {
  hasError.value = false
  errorMessage.value = ''
  renderKey.value += 1
}
</script>

<template>
  <div>
    <StateBlock
      v-if="hasError"
      state="error"
      title="Ошибка страницы"
      :message="errorMessage || 'Не удалось отрисовать страницу.'"
      @retry="reloadPageView"
    />
    <div v-else :key="renderKey">
      <slot />
    </div>
  </div>
</template>
