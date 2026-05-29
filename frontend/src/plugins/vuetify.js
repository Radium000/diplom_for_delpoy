import { createVuetify } from 'vuetify'
import * as directives from 'vuetify/directives'
import { VDateInput } from 'vuetify/labs/VDateInput'
import { VFileUpload } from 'vuetify/labs/VFileUpload'
import { VPie } from 'vuetify/labs/VPie'
import { VIconBtn } from 'vuetify/labs/VIconBtn'
import { aliases, mdi } from 'vuetify/iconsets/mdi'
import { ru } from 'vuetify/locale'

export const vuetify = createVuetify({
  components: {
    VDateInput,
    VFileUpload,
    VPie,
    VIconBtn,
  },
  defaults: {
    VDateInput: {
      firstDayOfWeek: 1,
    },
  },
  directives,
  locale: {
    locale: 'ru',
    messages: { ru },
  },
  date: {
    locale: {
      ru: 'ru-RU',
    },
  },
  theme: {
    defaultTheme: 'appLight',
    themes: {
      appLight: {
        dark: false,
        colors: {
          background: '#f2f7ff',
          surface: '#ffffff',
          primary: '#0056d6',
          secondary: '#0f9d73',
          error: '#b3261e',
          info: '#0b7ed0',
          success: '#0f8f4b',
          warning: '#ba7a00',
        },
      },
      appDark: {
        dark: true,
        colors: {
          background: '#111315',
          surface: '#181b1f',
          primary: '#B45A4E',
          secondary: '#6F7F8F',
          error: '#c95a5a',
          info: '#8e7a66',
          success: '#5fa36a',
          warning: '#d39a34',
        },
      },
    },
  },
  icons: {
    defaultSet: 'mdi',
    aliases,
    sets: {
      mdi,
    },
  },
})
