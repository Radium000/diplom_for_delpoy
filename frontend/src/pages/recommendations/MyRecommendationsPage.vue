<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppPage from '@/components/ui/AppPage.vue'
import SectionCard from '@/components/ui/SectionCard.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import ContentItemCard from '@/features/catalog/components/ContentItemCard.vue'
import {
  fetchMyRecommendations,
  isPremiumRequiredError,
} from '@/features/recommendations/api/recommendationsApi'

const router = useRouter()

const RECOMMENDATION_TABS = Object.freeze([
  { key: 'collaborative', title: 'Похожие пользователи' },
  { key: 'content_based', title: 'Жанры и теги' },
  { key: 'relations', title: 'Связанные произведения' },
])

const STATUS_MESSAGES = Object.freeze({
  empty: 'Пока нет новых рекомендаций в этом разделе.',
  not_enough_data: 'Оцените больше произведений, чтобы получить рекомендации в этом разделе.',
})

const recommendations = ref({
  collaborative: { title: '', status: 'empty', items: [] },
  content_based: { title: '', status: 'empty', items: [] },
  relations: { title: '', status: 'empty', items: [] },
})

const pageState = ref('loading')
const pageErrorText = ref('')
const activeTab = ref('collaborative')

const activeBlock = computed(() => recommendations.value[activeTab.value] || recommendations.value.collaborative)
const activeItems = computed(() =>
  (Array.isArray(activeBlock.value?.items) ? activeBlock.value.items : []).map((item) => ({
    content: item.content,
    reason: item.reason || '',
  })),
)

const activeTitle = computed(() => {
  const title = String(activeBlock.value?.title || '').trim()
  if (title) {
    return title
  }

  const tab = RECOMMENDATION_TABS.find((item) => item.key === activeTab.value)
  return tab?.title || 'Рекомендации'
})

const blockState = computed(() => {
  const block = activeBlock.value
  if (!block) {
    return { kind: 'empty', message: STATUS_MESSAGES.empty }
  }

  if (block.status === 'not_enough_data') {
    return { kind: 'not_enough_data', message: STATUS_MESSAGES.not_enough_data }
  }

  if (block.status === 'empty') {
    return { kind: 'empty', message: STATUS_MESSAGES.empty }
  }

  if (block.status === 'ready' && activeItems.value.length > 0) {
    return { kind: 'ready', message: '' }
  }

  return { kind: 'empty', message: STATUS_MESSAGES.empty }
})

function openContent(contentId) {
  router.push(`/catalog/${contentId}`)
}

function openPremium() {
  router.push('/premium')
}

async function loadRecommendations() {
  pageState.value = 'loading'
  pageErrorText.value = ''

  try {
    recommendations.value = await fetchMyRecommendations()
    pageState.value = 'success'
  } catch (error) {
    if (isPremiumRequiredError(error)) {
      pageState.value = 'premium_required'
      return
    }

    pageErrorText.value = error?.message || 'Не удалось загрузить рекомендации.'
    pageState.value = 'error'
  }
}

onMounted(loadRecommendations)
</script>

<template>
  <AppPage
    title="Рекомендации"
    subtitle="Персональные подборки на основе похожих пользователей, ваших предпочтений и связей произведений."
  >
    <StateBlock
      v-if="pageState === 'loading' || pageState === 'error'"
      :message="pageErrorText"
      :state="pageState"
      title="Рекомендации"
      @retry="loadRecommendations"
    />

    <SectionCard v-else-if="pageState === 'premium_required'">
      <v-alert
        border="start"
        class="my-recommendations-page__premium-gate"
        color="warning"
        icon="mdi-crown-outline"
        variant="tonal"
      >
        <template #title>Рекомендации доступны в Premium</template>
        Оформите Premium, чтобы получить персональные подборки по вашим интересам.
      </v-alert>

      <div class="my-recommendations-page__premium-actions">
        <v-btn color="primary" prepend-icon="mdi-crown" @click="openPremium">Открыть Premium</v-btn>
      </div>
    </SectionCard>

    <template v-else>
      <SectionCard>
        <v-tabs v-model="activeTab" color="primary" density="comfortable">
          <v-tab v-for="tab in RECOMMENDATION_TABS" :key="tab.key" :value="tab.key">
            {{ tab.title }}
          </v-tab>
        </v-tabs>

        <v-divider class="my-4" />

        <h2 class="text-h6 mb-4">{{ activeTitle }}</h2>

        <v-alert v-if="blockState.kind !== 'ready'" type="info" variant="tonal">
          {{ blockState.message }}
        </v-alert>

        <v-row v-else class="my-recommendations-page__grid" density="comfortable">
          <v-col
            v-for="item in activeItems"
            :key="`${activeTab}-${item.content.id}-${item.reason}`"
            cols="12"
            md="6"
            lg="3"
          >
            <ContentItemCard :item="item.content" :reason="item.reason" @open="openContent" />
          </v-col>
        </v-row>
      </SectionCard>
    </template>
  </AppPage>
</template>

<style scoped>
.my-recommendations-page__grid {
  margin: 0;
}

.my-recommendations-page__premium-gate {
  margin-bottom: var(--app-space-3);
}

.my-recommendations-page__premium-actions {
  display: flex;
  justify-content: flex-start;
}
</style>
