<template>
  <v-empty-state
    title="Доступ запрещен"
    text="У вас недостаточно прав для открытия этой страницы."
    icon="mdi-lock-alert"
  >
    <template #actions>
      <v-btn to="/catalog" variant="elevated">Перейти в каталог</v-btn>
    </template>
  </v-empty-state>
</template>
