<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import SectionCard from '@/components/ui/SectionCard.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import ConfirmDialog from '@/components/ui/ConfirmDialog.vue'
import ManageSectionIntro from '@/features/manage/components/ManageSectionIntro.vue'
import { redirectIfManageForbidden } from '@/features/manage/utils/accessGuard'
import {
  deleteAdminUser,
  fetchAdminUsers,
  updateAdminUser,
} from '@/features/admin/api/adminUsersApi'

const PAGE_SIZE = 20

const ROLE_OPTIONS = [
  { title: 'Пользователь', value: 'user' },
  { title: 'Редактор', value: 'editor' },
  { title: 'Администратор', value: 'admin' },
]

const router = useRouter()

const page = ref(1)
const items = ref([])
const totalCount = ref(0)
const listLoading = ref(false)
const loadedOnce = ref(false)
const listError = ref('')

const searchQuery = ref('')
const roleFilter = ref(null)

const editDialogOpen = ref(false)
const editSaving = ref(false)
const editingItem = ref(null)
const editForm = ref({
  role: 'user',
  is_profile_private: false,
  is_premium: false,
  is_active: true,
})
const editError = ref('')

const deleteDialogOpen = ref(false)
const deleting = ref(false)
const deletingItem = ref(null)

const totalPages = computed(() => Math.max(1, Math.ceil((totalCount.value || 0) / PAGE_SIZE)))

const pageState = computed(() => {
  if (listLoading.value && !loadedOnce.value) {
    return 'loading'
  }

  if (listError.value && !loadedOnce.value) {
    return 'error'
  }

  if (loadedOnce.value && items.value.length === 0) {
    return 'empty'
  }

  return 'success'
})

function roleLabel(value) {
  const option = ROLE_OPTIONS.find((item) => item.value === value)
  return option?.title || value
}

function booleanLabel(value) {
  return value ? 'Да' : 'Нет'
}

function formatDate(raw) {
  if (!raw) {
    return ''
  }

  try {
    return new Intl.DateTimeFormat('ru-RU', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
    }).format(new Date(raw))
  } catch {
    return String(raw)
  }
}

async function loadItems() {
  listLoading.value = true
  listError.value = ''

  try {
    const data = await fetchAdminUsers({
      page: page.value,
      pageSize: PAGE_SIZE,
      q: searchQuery.value || undefined,
      role: roleFilter.value || undefined,
    })

    items.value = Array.isArray(data?.results) ? data.results : []
    totalCount.value = Number(data?.count) || 0
    loadedOnce.value = true
  } catch (error) {
    if (redirectIfManageForbidden({ error, router })) {
      return
    }

    listError.value = 'Не удалось загрузить список пользователей.'
    if (!loadedOnce.value) {
      items.value = []
      totalCount.value = 0
    }
  } finally {
    listLoading.value = false
  }
}

function onSearchSubmit() {
  page.value = 1
  loadItems()
}

watch(page, () => {
  if (loadedOnce.value) {
    loadItems()
  }
})

watch(roleFilter, () => {
  page.value = 1
  loadItems()
})

function openEdit(item) {
  editingItem.value = item
  editForm.value = {
    role: item.role || 'user',
    is_profile_private: Boolean(item.is_profile_private),
    is_premium: Boolean(item.is_premium),
    is_active: Boolean(item.is_active),
  }
  editError.value = ''
  editDialogOpen.value = true
}

async function submitEdit() {
  if (!editingItem.value) {
    return
  }

  editSaving.value = true
  editError.value = ''

  try {
    await updateAdminUser(editingItem.value.id, {
      role: editForm.value.role,
      is_profile_private: editForm.value.is_profile_private,
      is_premium: editForm.value.is_premium,
      is_active: editForm.value.is_active,
    })

    editDialogOpen.value = false
    editingItem.value = null
    await loadItems()
  } catch (error) {
    if (redirectIfManageForbidden({ error, router })) {
      return
    }

    editError.value = 'Не удалось сохранить изменения. Проверьте данные и попробуйте снова.'
  } finally {
    editSaving.value = false
  }
}

function openDelete(item) {
  deletingItem.value = item
  deleteDialogOpen.value = true
}

async function confirmDelete() {
  if (!deletingItem.value) {
    return
  }

  deleting.value = true

  try {
    await deleteAdminUser(deletingItem.value.id)

    deleteDialogOpen.value = false
    deletingItem.value = null
    if (items.value.length === 1 && page.value > 1) {
      page.value -= 1
    }
    await loadItems()
  } catch (error) {
    if (redirectIfManageForbidden({ error, router })) {
      return
    }

    listError.value = 'Не удалось удалить пользователя.'
  } finally {
    deleting.value = false
  }
}

onMounted(() => {
  loadItems()
})
</script>

<template>
  <SectionCard>
    <ManageSectionIntro title="Пользователи" subtitle="Управление учётными записями пользователей." />

    <div class="admin-users__toolbar">
      <v-text-field
        v-model="searchQuery"
        append-inner-icon="mdi-magnify"
        clearable
        density="compact"
        hide-details
        label="Поиск по имени"
        max-width="320"
        variant="outlined"
        @click:append-inner="onSearchSubmit"
        @keyup.enter="onSearchSubmit"
        @click:clear="onSearchSubmit"
      />

      <v-select
        v-model="roleFilter"
        :items="ROLE_OPTIONS"
        clearable
        density="compact"
        hide-details
        label="Роль"
        max-width="200"
        variant="outlined"
      />
    </div>
  </SectionCard>

  <SectionCard>
    <StateBlock
      v-if="pageState !== 'success'"
      :message="pageState === 'error' ? listError || 'Не удалось загрузить список пользователей.' : undefined"
      :state="pageState"
      title="Пользователи"
      @retry="loadItems"
    />

    <template v-else>
      <v-alert v-if="listError" class="mb-4" type="error" variant="tonal">
        {{ listError }}
      </v-alert>

      <div class="admin-users__table-wrap">
        <v-table hover>
          <thead>
            <tr>
              <th class="text-left">ID</th>
              <th class="text-left">Имя</th>
              <th class="text-left">Роль</th>
              <th class="text-left">Premium</th>
              <th class="text-left">Активен</th>
              <th class="text-left">Дата регистрации</th>
              <th class="text-right">Действия</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="row in items" :key="row.id">
              <td>{{ row.id }}</td>
              <td>{{ row.username }}</td>
              <td>{{ roleLabel(row.role) }}</td>
              <td>{{ booleanLabel(row.is_premium) }}</td>
              <td>{{ booleanLabel(row.is_active) }}</td>
              <td>{{ formatDate(row.date_joined) }}</td>

              <td class="text-right">
                <div class="admin-users__row-actions">
                  <v-btn icon="mdi-pencil-outline" size="small" variant="text" @click="openEdit(row)" />
                  <v-btn icon="mdi-delete-outline" size="small" variant="text" color="error" @click="openDelete(row)" />
                </div>
              </td>
            </tr>
          </tbody>
        </v-table>
      </div>

      <div class="admin-users__footer">
        <span class="text-body-2">Всего пользователей: {{ totalCount }}</span>

        <v-pagination
          :disabled="listLoading"
          :length="totalPages"
          :model-value="page"
          density="comfortable"
          rounded
          total-visible="6"
          @update:model-value="page = $event"
        />
      </div>
    </template>
  </SectionCard>

  <v-dialog v-model="editDialogOpen" max-width="520">
    <v-card rounded="lg">
      <v-card-title>Редактирование пользователя #{{ editingItem?.id }}</v-card-title>

      <v-card-text>
        <v-form class="admin-users__form" @submit.prevent="submitEdit">
          <v-alert v-if="editError" type="error" variant="tonal">
            {{ editError }}
          </v-alert>

          <v-select
            v-model="editForm.role"
            :items="ROLE_OPTIONS"
            density="comfortable"
            label="Роль"
            variant="outlined"
          />

          <v-switch v-model="editForm.is_profile_private" color="primary" density="comfortable" hide-details inset>
            <template #label>
              <span class="text-body-2">Приватный профиль</span>
            </template>
          </v-switch>

          <v-switch v-model="editForm.is_premium" color="primary" density="comfortable" hide-details inset>
            <template #label>
              <span class="text-body-2">Premium</span>
            </template>
          </v-switch>

          <v-switch v-model="editForm.is_active" color="primary" density="comfortable" hide-details inset>
            <template #label>
              <span class="text-body-2">Активен</span>
            </template>
          </v-switch>
        </v-form>
      </v-card-text>

      <v-card-actions class="px-6 pb-6">
        <v-spacer />
        <v-btn variant="text" :disabled="editSaving" @click="editDialogOpen = false">Отмена</v-btn>
        <v-btn color="primary" :loading="editSaving" variant="elevated" @click="submitEdit">Сохранить</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>

  <ConfirmDialog
    v-model="deleteDialogOpen"
    title="Удалить пользователя"
    :text="`Пользователь «${deletingItem?.username}» (ID #${deletingItem?.id}) будет удалён без возможности восстановления.`"
    confirm-text="Удалить"
    :loading="deleting"
    danger
    @confirm="confirmDelete"
    @cancel="deletingItem = null"
  />
</template>

<style scoped>
.admin-users__toolbar {
  margin-top: var(--app-space-4);
  display: flex;
  align-items: center;
  gap: var(--app-space-3);
  flex-wrap: wrap;
}

.admin-users__table-wrap {
  overflow-x: auto;
}

.admin-users__row-actions {
  display: inline-flex;
  align-items: center;
  justify-content: flex-end;
  gap: 2px;
}

.admin-users__footer {
  margin-top: var(--app-space-3);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--app-space-3);
  flex-wrap: wrap;
}

.admin-users__form {
  display: grid;
  gap: var(--app-space-3);
}
</style>
