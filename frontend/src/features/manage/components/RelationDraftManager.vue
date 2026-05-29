<script setup>
import { computed, reactive, ref, watch } from 'vue'
import InlineRelationPicker from '@/features/manage/components/InlineRelationPicker.vue'

const RELATION_TYPES = Object.freeze([
  { title: 'Сиквел', value: 'sequel' },
  { title: 'Приквел', value: 'prequel' },
  { title: 'Одна вселенная', value: 'same_universe' },
  { title: 'Адаптация', value: 'adaptation' },
  { title: 'Часть франшизы', value: 'part_of_franchise' },
])

const props = defineProps({
  modelValue: {
    type: Array,
    default: () => [],
  },
  disabled: {
    type: Boolean,
    default: false,
  },
  excludeContentId: {
    type: Number,
    default: null,
  },
  title: {
    type: String,
    default: 'Связанные произведения',
  },
  subtitle: {
    type: String,
    default: '',
  },
})

const emit = defineEmits(['update:modelValue'])

const dialogOpen = ref(false)
const editingIndex = ref(-1)
const dialogError = ref('')

const draft = reactive({
  toContentId: null,
  relationType: 'sequel',
  toContentTitle: '',
  toContentSubtitle: '',
})

const normalizedRelations = computed(() =>
  (Array.isArray(props.modelValue) ? props.modelValue : []).map((item, index) => ({
    uid: item?.uid || `relation-${index}`,
    relationId: Number.isInteger(Number(item?.relationId)) ? Number(item.relationId) : null,
    toContentId: Number.isInteger(Number(item?.toContentId)) ? Number(item.toContentId) : null,
    relationType: item?.relationType || 'sequel',
    title: item?.title || (item?.toContentId ? `Произведение #${item.toContentId}` : 'Связанное произведение'),
    subtitle: item?.subtitle || '',
  })),
)

const dialogTitle = computed(() => (editingIndex.value >= 0 ? 'Редактирование связи' : 'Добавление связи'))

function relationTypeLabel(value) {
  const found = RELATION_TYPES.find((item) => item.value === value)
  return found?.title || value || 'Связь'
}

function emitRelations(items) {
  emit('update:modelValue', items)
}

function resetDraft() {
  draft.toContentId = null
  draft.relationType = 'sequel'
  draft.toContentTitle = ''
  draft.toContentSubtitle = ''
}

function openCreateDialog() {
  if (props.disabled) {
    return
  }

  editingIndex.value = -1
  dialogError.value = ''
  resetDraft()
  dialogOpen.value = true
}

function openEditDialog(index) {
  const item = normalizedRelations.value[index]
  if (!item || props.disabled) {
    return
  }

  editingIndex.value = index
  dialogError.value = ''
  draft.toContentId = item.toContentId
  draft.relationType = item.relationType || 'sequel'
  draft.toContentTitle = item.title || ''
  draft.toContentSubtitle = item.subtitle || ''
  dialogOpen.value = true
}

function removeRelation(index) {
  if (props.disabled) {
    return
  }

  const next = normalizedRelations.value.filter((_, itemIndex) => itemIndex !== index)
  emitRelations(next)
}

function saveDialog() {
  const toContentId = Number(draft.toContentId)

  if (!Number.isInteger(toContentId) || toContentId <= 0) {
    dialogError.value = 'Выберите связанное произведение.'
    return
  }

  if (Number.isInteger(props.excludeContentId) && toContentId === props.excludeContentId) {
    dialogError.value = 'Нельзя добавить связь произведения с самим собой.'
    return
  }

  const current = normalizedRelations.value
  const duplicateExists = current.some((item, index) => {
    if (editingIndex.value === index) {
      return false
    }
    return (
      Number(item.toContentId) === toContentId &&
      String(item.relationType) === String(draft.relationType || 'sequel')
    )
  })

  if (duplicateExists) {
    dialogError.value = 'Такая связь уже есть в списке.'
    return
  }

  const nextItem = {
    uid:
      editingIndex.value >= 0
        ? current[editingIndex.value]?.uid || `relation-${Date.now()}`
        : `relation-${Date.now()}`,
    relationId: editingIndex.value >= 0 ? current[editingIndex.value]?.relationId ?? null : null,
    toContentId,
    relationType: draft.relationType || 'sequel',
    title: String(draft.toContentTitle || '').trim() || `Произведение #${toContentId}`,
    subtitle: String(draft.toContentSubtitle || '').trim(),
  }

  if (editingIndex.value >= 0) {
    const next = current.map((item, index) => (index === editingIndex.value ? nextItem : item))
    emitRelations(next)
  } else {
    emitRelations([...current, nextItem])
  }

  dialogOpen.value = false
}

watch(
  dialogOpen,
  (opened) => {
    if (!opened) {
      dialogError.value = ''
    }
  },
)
</script>

<template>
  <v-sheet border rounded="lg" class="pa-3">
    <div class="relation-draft-manager__head">
      <div>
        <p class="relation-draft-manager__title">{{ title }}</p>
        <p v-if="subtitle" class="relation-draft-manager__subtitle">{{ subtitle }}</p>
      </div>
      <v-btn
        :disabled="disabled"
        color="primary"
        prepend-icon="mdi-link-plus"
        size="small"
        variant="outlined"
        @click="openCreateDialog"
      >
        Добавить связь
      </v-btn>
    </div>

    <v-alert v-if="normalizedRelations.length === 0" type="info" variant="tonal" density="comfortable">
      Связанные произведения пока не добавлены.
    </v-alert>

    <v-list v-else lines="two" variant="text" density="comfortable">
      <v-list-item
        v-for="(item, index) in normalizedRelations"
        :key="item.uid"
        :title="item.title"
        :subtitle="item.subtitle || `Тип связи: ${relationTypeLabel(item.relationType)}`"
      >
        <template #append>
          <div class="relation-draft-manager__item-actions">
            <v-chip size="small" variant="tonal">{{ relationTypeLabel(item.relationType) }}</v-chip>
            <v-btn
              :disabled="disabled"
              icon="mdi-pencil"
              size="small"
              variant="text"
              @click="openEditDialog(index)"
            />
            <v-btn
              :disabled="disabled"
              color="error"
              icon="mdi-delete-outline"
              size="small"
              variant="text"
              @click="removeRelation(index)"
            />
          </div>
        </template>
      </v-list-item>
    </v-list>
  </v-sheet>

  <v-dialog v-model="dialogOpen" max-width="840">
    <v-card>
      <v-card-title>{{ dialogTitle }}</v-card-title>
      <v-card-text class="relation-draft-manager__dialog-body">
        <v-alert v-if="dialogError" type="error" variant="tonal" density="comfortable">
          {{ dialogError }}
        </v-alert>
        <InlineRelationPicker
          :model-value="draft"
          :disabled="disabled"
          :exclude-content-id="excludeContentId"
          subtitle=""
          title="Параметры связи"
          @update:model-value="Object.assign(draft, $event)"
        />
      </v-card-text>
      <v-card-actions>
        <v-spacer />
        <v-btn variant="text" @click="dialogOpen = false">Отмена</v-btn>
        <v-btn :disabled="disabled" color="primary" @click="saveDialog">
          Сохранить
        </v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<style scoped>
.relation-draft-manager__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--app-space-2);
  margin-bottom: var(--app-space-2);
}

.relation-draft-manager__title {
  font-weight: 600;
}

.relation-draft-manager__subtitle {
  opacity: 0.8;
}

.relation-draft-manager__item-actions {
  display: flex;
  align-items: center;
  gap: var(--app-space-1);
}

.relation-draft-manager__dialog-body {
  display: grid;
  gap: var(--app-space-2);
}

@media (max-width: 960px) {
  .relation-draft-manager__head {
    flex-direction: column;
  }

  .relation-draft-manager__item-actions {
    flex-wrap: wrap;
    justify-content: flex-end;
  }
}
</style>
