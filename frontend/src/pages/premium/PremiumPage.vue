<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import AppPage from '@/components/ui/AppPage.vue'
import SectionCard from '@/components/ui/SectionCard.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import { useSnackbar } from '@/composables/useSnackbar'
import { activateMyPremium } from '@/features/profile/api/profileApi'

const router = useRouter()
const { showSuccess } = useSnackbar()

const activating = ref(false)
const actionState = ref('idle')
const actionErrorText = ref('')

const PREMIUM_BENEFITS = Object.freeze([
  {
    title: 'Персональные рекомендации',
    description: 'Получайте подборки контента на основе вашего вкуса и активности.',
    icon: 'mdi-lightbulb-on-outline',
  },
  {
    title: 'Премиум-статус в профиле',
    description: 'Выделенный premium-стиль шапки профиля и специальный бейдж.',
    icon: 'mdi-crown-outline',
  },
  {
    title: 'Выделение в комментариях',
    description: 'Ваши комментарии становятся заметнее для других.',
    icon: 'mdi-comment-text-outline',
  },
])

async function handleActivatePremium() {
  if (activating.value) {
    return
  }

  activating.value = true
  actionState.value = 'idle'
  actionErrorText.value = ''

  try {
    await activateMyPremium()
    actionState.value = 'success'
    showSuccess('Premium активирован.')
    router.push('/me/profile')
  } catch (error) {
    actionState.value = 'error'
    actionErrorText.value = error?.message || 'Не удалось активировать premium.'
  } finally {
    activating.value = false
  }
}
</script>

<template>
  <AppPage
    title="Premium"
    subtitle="Откройте расширенные возможности персонализации и социального взаимодействия."
  >
    <SectionCard>
      <v-sheet border class="premium-page__hero" rounded="xl">
        <div class="premium-page__hero-inner">
          <p class="premium-page__eyebrow">Премиум-доступ</p>
          <h2 class="premium-page__title">Больше возможностей в MediaHub</h2>
          <p class="premium-page__subtitle">
            Получайте персональные рекомендации, выделенный профиль и дополнительные функции для просмотра.
          </p>

          <v-btn
            :loading="activating"
            color="primary"
            prepend-icon="mdi-crown"
            size="large"
            @click="handleActivatePremium"
          >
            Стать premium
          </v-btn>
        </div>
      </v-sheet>
    </SectionCard>

    <SectionCard>
      <h3 class="text-h6 font-weight-bold mb-3">Что дает premium</h3>

      <v-row density="comfortable">
        <v-col
          v-for="benefit in PREMIUM_BENEFITS"
          :key="benefit.title"
          cols="12"
          md="4"
        >
          <v-sheet border class="premium-page__benefit" rounded="lg">
            <div class="premium-page__benefit-icon">
              <v-icon :icon="benefit.icon" size="22" />
            </div>
            <p class="text-subtitle-1 font-weight-medium">{{ benefit.title }}</p>
            <p class="text-body-2 text-medium-emphasis">{{ benefit.description }}</p>
          </v-sheet>
        </v-col>
      </v-row>
    </SectionCard>

    <SectionCard v-if="actionState === 'error'">
      <StateBlock
        :message="actionErrorText"
        state="error"
        title="Активация premium"
        @retry="handleActivatePremium"
      />
    </SectionCard>
  </AppPage>
</template>

<style scoped>
.premium-page__hero {
  overflow: hidden;
  background:
    radial-gradient(circle at 10% 20%, rgba(var(--v-theme-primary), 0.18), transparent 42%),
    radial-gradient(circle at 90% 80%, rgba(var(--v-theme-secondary), 0.14), transparent 40%),
    var(--app-gradient-soft);
}

.premium-page__hero-inner {
  padding: clamp(1.2rem, 4vw, 2.2rem);
  display: grid;
  gap: var(--app-space-3);
}

.premium-page__eyebrow {
  font-size: 0.78rem;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  opacity: 0.78;
}

.premium-page__title {
  font-size: clamp(1.4rem, 3.2vw, 2.2rem);
  font-weight: 800;
  line-height: 1.18;
}

.premium-page__subtitle {
  max-width: 72ch;
  opacity: 0.86;
}

.premium-page__benefit {
  height: 100%;
  padding: 14px;
  display: grid;
  gap: var(--app-space-2);
}

.premium-page__benefit-icon {
  color: rgb(var(--v-theme-primary));
}
</style>
