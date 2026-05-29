<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppPage from '@/components/ui/AppPage.vue'
import SectionCard from '@/components/ui/SectionCard.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import { fetchHomeData } from '@/features/home/api/homeApi'
import HomeContentShelf from '@/features/home/components/HomeContentShelf.vue'
import HomeHero from '@/features/home/components/HomeHero.vue'
import { fetchMe } from '@/features/auth/api/authApi'
import { useSession } from '@/shared/auth/session'

const router = useRouter()
const { isAuthenticated } = useSession()
const isPremium = ref(false)

const pageState = ref('loading')
const pageErrorText = ref('')

const homeData = ref({
  recent_releases: [],
  popular: [],
})

const heroConfig = computed(() => {
  if (isAuthenticated.value && !isPremium.value) {
    return {
      eyebrow: 'MEDIAHUB PREMIUM',
      title: 'Больше возможностей без лишнего',
      subtitle: 'Откройте дополнительные возможности MediaHub.',
      ctaLabel: 'Получить Premium',
      ctaIcon: 'mdi-crown-outline',
      action: 'premium',
    }
  }

  return {
    eyebrow: 'MediaHub',
    title: 'Ваша цифровая медиатека',
    subtitle: 'Соберите свою медиатеку и возвращайтесь к любимому в пару кликов.',
    ctaLabel: 'Перейти в каталог',
    ctaIcon: 'mdi-view-grid-outline',
    action: 'catalog',
  }
})

async function loadHome() {
  pageState.value = 'loading'
  pageErrorText.value = ''

  try {
    const data = await fetchHomeData()
    homeData.value = {
      recent_releases: Array.isArray(data?.recent_releases) ? data.recent_releases : [],
      popular: Array.isArray(data?.popular) ? data.popular : [],
    }

    const totalCards =
      homeData.value.recent_releases.length +
      homeData.value.popular.length

    pageState.value = totalCards > 0 ? 'success' : 'empty'
  } catch (error) {
    pageErrorText.value = error?.message || 'Не удалось загрузить главную страницу.'
    pageState.value = 'error'
  }
}

async function loadPremiumState() {
  if (!isAuthenticated.value) {
    isPremium.value = false
    return
  }

  try {
    const me = await fetchMe()
    isPremium.value = Boolean(me?.is_premium)
  } catch {
    isPremium.value = false
  }
}

function openCatalog() {
  router.push('/catalog')
}

function openPremium() {
  router.push('/premium')
}

function handleHeroAction() {
  if (heroConfig.value.action === 'premium') {
    openPremium()
    return
  }

  openCatalog()
}

function openContent(contentId) {
  router.push(`/catalog/${contentId}`)
}

onMounted(async () => {
  await Promise.all([loadHome(), loadPremiumState()])
})
</script>

<template>
  <AppPage
    title="Главная"
    subtitle="Подборки новых и популярных произведений, а также быстрый доступ к вашим уведомлениям."
  >
    <StateBlock
      v-if="pageState !== 'success'"
      :message="pageErrorText"
      :state="pageState"
      title="Главная"
      @retry="loadHome"
    />

    <template v-else>
      <SectionCard>
        <HomeHero
          :cta-icon="heroConfig.ctaIcon"
          :cta-label="heroConfig.ctaLabel"
          :eyebrow="heroConfig.eyebrow"
          :subtitle="heroConfig.subtitle"
          :title="heroConfig.title"
          @open-cta="handleHeroAction"
        />
      </SectionCard>

      <SectionCard>
        <HomeContentShelf
          horizontal-scroll
          :items="homeData.recent_releases"
          subtitle="Свежие релизы из каталога."
          title="Недавно вышедшие"
          @open-content="openContent"
        />
      </SectionCard>

      <SectionCard>
        <HomeContentShelf
          horizontal-scroll
          :items="homeData.popular"
          subtitle="Произведения с наибольшей активностью и интересом пользователей."
          title="Популярное"
          @open-content="openContent"
        />
      </SectionCard>

    </template>
  </AppPage>
</template>
