<script setup>
import { reactive } from 'vue'

const props = defineProps({
  loading: {
    type: Boolean,
    default: false,
  },
  disabled: {
    type: Boolean,
    default: false,
  },
  parentId: {
    type: Number,
    default: null,
  },
  errorText: {
    type: String,
    default: '',
  },
})

const emit = defineEmits(['submit', 'cancelReply'])

const form = reactive({
  text: '',
})

function resetForm() {
  form.text = ''
}

function onSubmit() {
  const text = form.text.trim()
  if (!text) {
    return
  }

  emit('submit', {
    text,
    parentId: props.parentId,
  })

  resetForm()
}

function onPressEnter(event) {
  if (event.shiftKey) {
    return
  }

  event.preventDefault()
  onSubmit()
}
</script>

<template>
  <v-form class="comment-composer" @submit.prevent="onSubmit">
    <v-textarea
      v-model="form.text"
      :disabled="disabled || loading"
      :placeholder="parentId ? 'Введите текст ответа...' : 'Введите текст комментария...'"
      append-icon="mdi-send"
      auto-grow
      clearable
      label="Комментарий"
      no-resize
      rows="1"
      variant="underlined"
      @click:append="onSubmit"
      @keydown.enter.exact="onPressEnter"
    />

    <v-alert v-if="errorText" class="mb-3" type="error" variant="tonal">
      {{ errorText }}
    </v-alert>
  </v-form>
</template>

