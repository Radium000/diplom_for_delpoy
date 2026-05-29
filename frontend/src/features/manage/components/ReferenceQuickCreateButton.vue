<script setup>
import { computed, reactive, ref } from 'vue'
import { createCatalogReferenceItem } from '@/features/catalog/api/catalogApi'

const CREATOR_TYPE_OPTIONS = Object.freeze([
  { title: 'Персона', value: 'person' },
  { title: 'Компания', value: 'company' },
])

const RESOURCE_TITLES = Object.freeze({
  genres: ['Добавить жанр', 'Новый жанр'],
  tags: ['Добавить тег', 'Новый тег'],
  countries: ['Добавить страну', 'Новая страна'],
  platforms: ['Добавить платформу', 'Новая платформа'],
  'game-genres': ['Добавить игровой жанр', 'Новый игровой жанр'],
  'game-modes': ['Добавить игровой режим', 'Новый игровой режим'],
  creators: ['Добавить создателя', 'Новый создатель'],
})

const props = defineProps({
  resource: {
    type: String,
    required: true,
  },
  disabled: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['created'])

const dialogOpen = ref(false)
const saving = ref(false)
const errorText = ref('')
const form = reactive({
  name: '',
  type: 'person',
})

const isCreators = computed(() => props.resource === 'creators')
const buttonTitle = computed(() => {
  const title = RESOURCE_TITLES[props.resource]?.[0] || 'Добавить элемент'
  return `${title}`
})
const dialogTitle = computed(() => {
  const title = RESOURCE_TITLES[props.resource]?.[1] || 'Новый элемент'
  return `${title}`
})

function resetForm() {
  form.name = ''
  form.type = 'person'
  errorText.value = ''
}

function openDialog() {
  if (props.disabled) {
    return
  }

  resetForm()
  dialogOpen.value = true
}

async function submit() {
  if (saving.value || props.disabled) {
    return
  }

  const name = String(form.name || '').trim()
  if (!name) {
    errorText.value = 'Введите название.'
    return
  }

  const payload = isCreators.value
    ? { name, type: form.type || 'person' }
    : { name }

  saving.value = true
  errorText.value = ''

  try {
    const created = await createCatalogReferenceItem({
      resource: props.resource,
      payload,
    })
    emit('created', created)
    dialogOpen.value = false
    resetForm()
  } catch (error) {
    errorText.value = error?.message || 'Не удалось создать запись справочника.'
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <v-btn
    :disabled="disabled"
    :title="buttonTitle"
    icon="mdi-plus-circle-outline"
    size="small"
    variant="text"
    @click="openDialog"
  />

  <v-dialog v-model="dialogOpen" max-width="520">
    <v-card rounded="lg">
      <v-card-title>{{ dialogTitle }}</v-card-title>
      <v-card-text class="reference-quick-create__body">
        <v-alert v-if="errorText" density="comfortable" type="error" variant="tonal">
          {{ errorText }}
        </v-alert>

        <v-text-field
          v-model="form.name"
          autofocus
          density="comfortable"
          label="Название"
          variant="outlined"
          @keydown.enter.prevent="submit"
        />

        <v-select
          v-if="isCreators"
          v-model="form.type"
          :items="CREATOR_TYPE_OPTIONS"
          density="comfortable"
          item-title="title"
          item-value="value"
          label="Тип создателя"
          variant="outlined"
        />
      </v-card-text>
      <v-card-actions class="px-6 pb-6">
        <v-spacer />
        <v-btn :disabled="saving" variant="text" @click="dialogOpen = false">Отмена</v-btn>
        <v-btn :loading="saving" color="primary" @click="submit">Создать</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<style scoped>
.reference-quick-create__body {
  display: grid;
  gap: var(--app-space-3);
}
</style>
