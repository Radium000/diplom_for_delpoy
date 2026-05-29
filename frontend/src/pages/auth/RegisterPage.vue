<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import AuthCard from '@/features/auth/components/AuthCard.vue'
import AuthCenterLayout from '@/features/auth/components/AuthCenterLayout.vue'
import RegisterForm from '@/features/auth/components/RegisterForm.vue'
import { registerUser } from '@/features/auth/api/authApi'
import { useSnackbar } from '@/composables/useSnackbar'
import { API_ERROR_KIND } from '@/shared/api/errors'

const router = useRouter()
const { showSuccess } = useSnackbar()

const loading = ref(false)
const errorText = ref('')
const fieldErrors = reactive({
  username: [],
  password: [],
})

function resetFieldErrors() {
  fieldErrors.username = []
  fieldErrors.password = []
}

async function handleSubmit(payload) {
  if (!payload.username || !payload.password || !payload.passwordRepeat) {
    errorText.value = 'Заполните все поля формы.'
    return
  }

  if (payload.password !== payload.passwordRepeat) {
    errorText.value = 'Пароли не совпадают.'
    return
  }

  loading.value = true
  errorText.value = ''
  resetFieldErrors()

  try {
    await registerUser({
      username: payload.username,
      password: payload.password,
    })

    showSuccess('Аккаунт создан. Теперь выполните вход.')
    await router.replace({
      path: '/auth/login',
      query: {
        registered: '1',
        username: payload.username,
      },
    })
  } catch (error) {
    const errors = error?.fields || {}
    if (Array.isArray(errors.username)) {
      fieldErrors.username = errors.username
    }
    if (Array.isArray(errors.password)) {
      fieldErrors.password = errors.password
    }
    errorText.value = error?.kind === API_ERROR_KIND.VALIDATION
      ? 'Проверьте данные регистрации.'
      : error?.message || 'Не удалось завершить регистрацию.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <AuthCenterLayout>
    <AuthCard
      title="Создание аккаунта"
      subtitle="После регистрации вы сможете войти и настроить профиль."
    >
      <RegisterForm
        :error-text="errorText"
        :field-errors="fieldErrors"
        :loading="loading"
        @submit="handleSubmit"
      />
    </AuthCard>
  </AuthCenterLayout>
</template>
