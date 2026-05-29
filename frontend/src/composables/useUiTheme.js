import { computed, watchEffect } from 'vue'
import { useTheme } from 'vuetify'

const STORAGE_KEY = 'ui.theme.name'
const LIGHT_THEME = 'appLight'
const DARK_THEME = 'appDark'

export function useUiTheme() {
  const theme = useTheme()

  const savedTheme = window.localStorage.getItem(STORAGE_KEY)
  if (savedTheme === LIGHT_THEME || savedTheme === DARK_THEME) {
    theme.change(savedTheme)
  }

  const themeName = computed(() => theme.global.name.value)
  const isDark = computed(() => themeName.value === DARK_THEME)

  watchEffect(() => {
    window.localStorage.setItem(STORAGE_KEY, themeName.value)
    document.documentElement.setAttribute('data-theme', isDark.value ? 'dark' : 'light')
  })

  function toggleTheme() {
    theme.change(isDark.value ? LIGHT_THEME : DARK_THEME)
  }

  return {
    themeName,
    isDark,
    toggleTheme,
  }
}
