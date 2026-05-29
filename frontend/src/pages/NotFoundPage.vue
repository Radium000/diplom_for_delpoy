<template>
  <v-empty-state
    title="Страница не найдена"
    text="Запрошенный маршрут не существует."
    icon="mdi-map-marker-question"
  >
    <template #actions>
      <v-btn to="/catalog" variant="elevated">Перейти в каталог</v-btn>
    </template>
  </v-empty-state>
</template>
