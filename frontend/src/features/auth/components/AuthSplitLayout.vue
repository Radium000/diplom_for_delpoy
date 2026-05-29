<script setup>
defineProps({
  eyebrow: {
    type: String,
    default: '',
  },
  title: {
    type: String,
    required: true,
  },
  subtitle: {
    type: String,
    default: '',
  },
  highlights: {
    type: Array,
    default: () => [],
  },
})
</script>

<template>
  <v-container class="auth-split-layout" fluid>
    <v-row class="auth-split-layout__row" justify="center" align="stretch">
      <v-col cols="12" md="6" lg="5" class="d-flex">
        <v-sheet class="auth-split-layout__hero" border rounded="xl">
          <p v-if="eyebrow" class="auth-split-layout__eyebrow">{{ eyebrow }}</p>
          <h1 class="auth-split-layout__title">{{ title }}</h1>
          <p class="auth-split-layout__subtitle">{{ subtitle }}</p>

          <v-list v-if="highlights.length" bg-color="transparent" class="auth-split-layout__highlights" lines="two">
            <v-list-item
              v-for="item in highlights"
              :key="item.title"
              :subtitle="item.text"
              :title="item.title"
              rounded="lg"
            >
              <template #prepend>
                <v-avatar color="primary" size="32" variant="tonal">
                  <v-icon :icon="item.icon || 'mdi-check'" size="18" />
                </v-avatar>
              </template>
            </v-list-item>
          </v-list>

          <slot name="hero-footer" />
        </v-sheet>
      </v-col>

      <v-col cols="12" md="6" lg="4" class="d-flex align-start">
        <slot />
      </v-col>
    </v-row>
  </v-container>
</template>

<style scoped>
.auth-split-layout {
  min-height: calc(100dvh - 24px);
  display: flex;
  align-items: center;
  padding: clamp(10px, 2.2vw, 22px);
  overflow: hidden;
}

.auth-split-layout__row {
  width: min(1180px, 100%);
  margin: 0 auto;
}

.auth-split-layout__hero {
  width: 100%;
  padding: clamp(16px, 3vw, 28px);
  background:
    radial-gradient(circle at 8% 16%, rgba(var(--v-theme-primary), 0.18), transparent 44%),
    radial-gradient(circle at 92% 82%, rgba(var(--v-theme-secondary), 0.14), transparent 42%),
    var(--app-gradient-soft);
  box-shadow: var(--app-shadow-1);
}

.auth-split-layout__eyebrow {
  font-size: 0.78rem;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  opacity: 0.76;
  margin-bottom: 8px;
}

.auth-split-layout__title {
  font-size: clamp(1.5rem, 3.4vw, 2.5rem);
  line-height: 1.15;
  font-weight: 850;
}

.auth-split-layout__subtitle {
  margin-top: 10px;
  opacity: 0.88;
  max-width: 60ch;
}

.auth-split-layout__highlights {
  margin-top: 14px;
  display: grid;
  gap: 6px;
}

.auth-split-layout__highlights :deep(.v-list-item) {
  min-height: 52px;
}

@media (max-width: 960px) {
  .auth-split-layout {
    min-height: auto;
    align-items: flex-start;
    overflow: visible;
  }
}
</style>
