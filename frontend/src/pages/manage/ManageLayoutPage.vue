<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { ROLES } from '@/shared/auth/roles'
import { useSession } from '@/shared/auth/session'
import AppPage from '@/components/ui/AppPage.vue'
import SectionCard from '@/components/ui/SectionCard.vue'

const route = useRoute()
const { currentRole } = useSession()

const manageSections = computed(() => {
  const items = [
    {
      key: 'content',
      title: 'Контент',
      to: '/catalog/manage/content',
      icon: 'mdi-file-document-edit-outline',
    },
    {
      key: 'relations',
      title: 'Связи',
      to: '/catalog/manage/relations',
      icon: 'mdi-source-branch',
    },
    {
      key: 'reference',
      title: 'Справочники',
      to: '/catalog/manage/reference/genres',
      icon: 'mdi-table-cog',
    },
  ]

  if (currentRole.value === ROLES.ADMIN) {
    items.push({
      key: 'users',
      title: 'Пользователи',
      to: '/catalog/manage/users',
      icon: 'mdi-account-cog-outline',
    })
  }

  return items
})

const referenceSections = [
  { key: 'genres', title: 'Жанры', to: '/catalog/manage/reference/genres' },
  { key: 'tags', title: 'Теги', to: '/catalog/manage/reference/tags' },
  { key: 'countries', title: 'Страны', to: '/catalog/manage/reference/countries' },
  { key: 'platforms', title: 'Платформы', to: '/catalog/manage/reference/platforms' },
  { key: 'game-genres', title: 'Игровые жанры', to: '/catalog/manage/reference/game-genres' },
  { key: 'game-modes', title: 'Игровые режимы', to: '/catalog/manage/reference/game-modes' },
  { key: 'creators', title: 'Создатели', to: '/catalog/manage/reference/creators' },
  { key: 'credits', title: 'Кредиты', to: '/catalog/manage/reference/credits' },
]

const activeSection = computed(() => {
  const path = route.path

  if (path.startsWith('/catalog/manage/relations')) {
    return 'relations'
  }

  if (path.startsWith('/catalog/manage/reference')) {
    return 'reference'
  }

  if (path.startsWith('/catalog/manage/users')) {
    return 'users'
  }

  return 'content'
})

const activeReference = computed(() => {
  if (!route.path.startsWith('/catalog/manage/reference/')) {
    return ''
  }

  return String(route.params.resource || '')
})

const pageDescription = computed(() => {
  if (activeSection.value === 'content') {
    return 'Рабочая зона editor/admin для управления карточками произведений и обложками.'
  }

  if (activeSection.value === 'relations') {
    return 'Рабочая зона editor/admin для создания и удаления связей между произведениями.'
  }

  if (activeSection.value === 'users') {
    return 'Рабочая зона admin для управления учётными записями пользователей.'
  }

  return 'Рабочая зона editor/admin для CRUD-операций по каталожным справочникам.'
})
</script>

<template>
  <AppPage title="Управление каталогом" :subtitle="pageDescription">
    <SectionCard>
      <div class="manage-layout__toolbar">
        <v-tabs :model-value="activeSection" color="primary" density="comfortable" show-arrows>
          <v-tab
            v-for="section in manageSections"
            :key="section.key"
            :prepend-icon="section.icon"
            :to="section.to"
            :value="section.key"
          >
            {{ section.title }}
          </v-tab>
        </v-tabs>
      </div>

      <div v-if="activeSection === 'reference'" class="manage-layout__reference-nav">
        <v-btn
          v-for="item in referenceSections"
          :key="item.key"
          :color="activeReference === item.key ? 'primary' : undefined"
          :to="item.to"
          :variant="activeReference === item.key ? 'elevated' : 'outlined'"
          size="small"
        >
          {{ item.title }}
        </v-btn>
      </div>

      <v-divider class="my-4" />

      <div class="manage-layout__content">
        <router-view />
      </div>
    </SectionCard>
  </AppPage>
</template>

<style scoped>
.manage-layout__toolbar {
  width: 100%;
}

.manage-layout__reference-nav {
  display: flex;
  flex-wrap: wrap;
  gap: var(--app-space-2);
  margin-top: var(--app-space-4);
}

.manage-layout__content :deep(.section-card) {
  box-shadow: none;
  border: 0;
  background: transparent;
}

.manage-layout__content :deep(.section-card__body) {
  padding: 0;
}

.manage-layout__content :deep(.section-card + .section-card) {
  margin-top: var(--app-space-5);
}
</style>
