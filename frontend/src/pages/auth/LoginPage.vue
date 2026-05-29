<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AuthCard from '@/features/auth/components/AuthCard.vue'
import AuthCenterLayout from '@/features/auth/components/AuthCenterLayout.vue'
import LoginForm from '@/features/auth/components/LoginForm.vue'
import { fetchMe, loginUser } from '@/features/auth/api/authApi'
import { ROLES } from '@/shared/auth/roles'
import { setRole, setSession } from '@/shared/auth/session'
import { useSnackbar } from '@/composables/useSnackbar'
import { API_ERROR_KIND } from '@/shared/api/errors'

const route = useRoute()
const router = useRouter()
const { showInfo, showSuccess } = useSnackbar()

const loading = ref(false)
const errorText = ref('')

const initialUsername = typeof route.query.username === 'string' ? route.query.username : ''
const isRegistered = route.query.registered === '1'
if (isRegistered) {
  showInfo('Аккаунт успешно создан. Войдите под новыми данными.')
}

function resolveRedirectPath(value) {
  if (typeof value !== 'string') {
    return '/catalog'
  }

  return value.startsWith('/') ? value : '/catalog'
}

async function handleSubmit(payload) {
  if (!payload.username || !payload.password) {
    errorText.value = 'Заполните имя пользователя и пароль.'
    return
  }

  loading.value = true
  errorText.value = ''

  try {
    const tokens = await loginUser({
      username: payload.username,
      password: payload.password,
    })

    setSession({
      accessToken: tokens.access,
      refreshToken: tokens.refresh,
      role: ROLES.USER,
    })

    try {
      const me = await fetchMe()
      if (me?.role) {
        setRole(me.role)
      }
    } catch {
      // Role fallback stays USER when /me is temporarily unavailable.
    }

    showSuccess('Вы успешно вошли в систему.')
    await router.replace(resolveRedirectPath(route.query.redirect))
  } catch (error) {
    errorText.value = error?.kind === API_ERROR_KIND.AUTH
      ? 'Неверное имя пользователя или пароль.'
      : error?.message || 'Не удалось выполнить вход.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <AuthCenterLayout>
    <AuthCard
      title="Вход в систему"
      subtitle="Используйте логин и пароль, которые указали при регистрации."
    >
      <LoginForm
        :error-text="errorText"
        :initial-username="initialUsername"
        :loading="loading"
        @submit="handleSubmit"
      />
    </AuthCard>
  </AuthCenterLayout>
</template>
