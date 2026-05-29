<template>
  <v-container class="auth-center-layout" fluid>
    <v-row justify="center" align="center" class="auth-center-layout__row">
      <v-col cols="12" sm="11" md="9" lg="7" xl="6">
        <slot />
      </v-col>
    </v-row>
  </v-container>
</template>

<style scoped>
.auth-center-layout {
  min-height: calc(100dvh - var(--v-layout-top, 64px));
  display: flex;
  align-items: center;
  padding: clamp(10px, 2vw, 20px);
}

.auth-center-layout__row {
  width: 100%;
  margin: 0;
}

@media (max-width: 960px) {
  .auth-center-layout {
    min-height: auto;
    align-items: flex-start;
  }
}
</style>
