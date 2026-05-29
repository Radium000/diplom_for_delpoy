import { computed, reactive } from 'vue'

const state = reactive({
  queue: [],
})

let nextId = 1

function pushNotification(payload) {
  const id = nextId
  nextId += 1

  state.queue.push({
    id,
    type: payload.type || 'info',
    title: payload.title || '',
    text: payload.text || '',
    timeout: Number(payload.timeout) > 0 ? Number(payload.timeout) : 4000,
  })

  return id
}

export function useSnackbar() {
  const active = computed(() => (state.queue.length > 0 ? state.queue[0] : null))

  function dismissActive() {
    if (state.queue.length > 0) {
      state.queue.shift()
    }
  }

  function showSuccess(text, title = 'Успешно', timeout = 3000) {
    return pushNotification({ type: 'success', title, text, timeout })
  }

  function showError(text, title = 'Ошибка', timeout = 5000) {
    return pushNotification({ type: 'error', title, text, timeout })
  }

  function showInfo(text, title = 'Информация', timeout = 4000) {
    return pushNotification({ type: 'info', title, text, timeout })
  }

  return {
    active,
    dismissActive,
    showSuccess,
    showError,
    showInfo,
  }
}
