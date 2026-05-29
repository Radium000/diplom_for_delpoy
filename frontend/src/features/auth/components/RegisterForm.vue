<script setup>
import { reactive } from 'vue'

const props = defineProps({
  loading: {
    type: Boolean,
    default: false,
  },
  errorText: {
    type: String,
    default: '',
  },
  fieldErrors: {
    type: Object,
    default: () => ({}),
  },
})

const emit = defineEmits(['submit'])

const form = reactive({
  username: '',
  password: '',
  passwordRepeat: '',
})

function onSubmit() {
  emit('submit', {
    username: form.username.trim(),
    password: form.password,
    passwordRepeat: form.passwordRepeat,
  })
}
</script>

<template>
  <v-form @submit.prevent="onSubmit">
    <v-row dense>
      <v-col cols="12">
        <v-text-field
          v-model="form.username"
          autocomplete="username"
          class="mb-1"
          :disabled="loading"
          :error-messages="fieldErrors.username"
          hide-details="auto"
          label="Имя пользователя"
          required
          variant="outlined"
        />
      </v-col>

      <v-col cols="12">
        <v-text-field
          v-model="form.password"
          autocomplete="new-password"
          class="mb-1"
          :disabled="loading"
          :error-messages="fieldErrors.password"
          hide-details="auto"
          label="Пароль"
          required
          type="password"
          variant="outlined"
        />
      </v-col>

      <v-col cols="12">
        <v-text-field
          v-model="form.passwordRepeat"
          autocomplete="new-password"
          class="mb-2"
          :disabled="loading"
          hide-details="auto"
          label="Повторите пароль"
          required
          type="password"
          variant="outlined"
        />
      </v-col>
    </v-row>

    <v-alert v-if="errorText" class="mb-4" type="error" variant="tonal">
      {{ errorText }}
    </v-alert>

    <v-btn block color="primary" :loading="loading" size="large" type="submit" variant="elevated">
      Зарегистрироваться
    </v-btn>

    <v-sheet class="auth-form__footer mt-4" color="transparent" rounded="lg" variant="text">
      <p class="text-body-2 text-medium-emphasis">Уже есть аккаунт?</p>
      <v-btn class="px-2" color="primary" size="small" to="/auth/login" variant="text">
        Войти
      </v-btn>
    </v-sheet>
  </v-form>
</template>

<style scoped>
:deep(.v-field) {
  background-color: rgba(var(--v-theme-surface), 0.94) !important;
}

.auth-form__footer {
  display: flex;
  align-items: center;
  justify-content: flex-start;
  gap: 2px;
}
</style>
