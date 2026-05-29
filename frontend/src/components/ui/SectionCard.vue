<template>
  <v-card class="section-card" rounded="lg" border variant="elevated">
    <v-card-text class="section-card__body">
      <slot />
    </v-card-text>
  </v-card>
</template>

<style scoped>
.section-card {
  box-shadow: var(--app-shadow-1);
}

.section-card__body {
  padding: var(--app-space-5);
}

@media (max-width: 700px) {
  .section-card__body {
    padding: var(--app-space-4);
  }
}
</style>
