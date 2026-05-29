<script setup>
defineProps({
  eyebrow: {
    type: String,
    default: 'Цифровая библиотека',
  },
  title: {
    type: String,
    required: true,
  },
  subtitle: {
    type: String,
    default: '',
  },
  ctaLabel: {
    type: String,
    default: 'Перейти в каталог',
  },
  ctaIcon: {
    type: String,
    default: 'mdi-view-grid-outline',
  },
})

const emit = defineEmits(['openCta'])
</script>

<template>
  <v-sheet class="home-hero" rounded="xl" border>
    <div class="home-hero__inner">
      <p class="home-hero__eyebrow">{{ eyebrow }}</p>
      <h2 class="home-hero__title">{{ title }}</h2>
      <p class="home-hero__subtitle">{{ subtitle }}</p>
      <v-btn color="primary" :prepend-icon="ctaIcon" size="large" @click="emit('openCta')">
        {{ ctaLabel }}
      </v-btn>
    </div>
  </v-sheet>
</template>

<style scoped>
.home-hero {
  overflow: hidden;
  background:
    radial-gradient(circle at 8% 20%, rgba(var(--v-theme-primary), 0.22), transparent 42%),
    radial-gradient(circle at 92% 82%, rgba(var(--v-theme-secondary), 0.18), transparent 40%),
    var(--app-gradient-soft);
}

.home-hero__inner {
  padding: clamp(1.2rem, 4vw, 2.2rem);
  display: grid;
  gap: var(--app-space-3);
}

.home-hero__eyebrow {
  font-size: 0.78rem;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  opacity: 0.75;
}

.home-hero__title {
  font-size: clamp(1.4rem, 3.2vw, 2.2rem);
  font-weight: 800;
  line-height: 1.18;
}

.home-hero__subtitle {
  max-width: 76ch;
  opacity: 0.86;
}
</style>
