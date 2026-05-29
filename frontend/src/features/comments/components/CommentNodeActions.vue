<script setup>
const props = defineProps({
  canReply: {
    type: Boolean,
    default: false,
  },
  isReplyActive: {
    type: Boolean,
    default: false,
  },
  likesCount: {
    type: Number,
    default: 0,
  },
  isLiked: {
    type: Boolean,
    default: false,
  },
  isLikeLoading: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['reply', 'cancelReply', 'like'])
</script>

<template>
  <div class="d-flex align-center flex-wrap ga-1">
    <v-btn
      class="comment-node-actions__first"
      :color="props.isLiked ? 'primary' : 'secondary'"
      density="comfortable"
      :loading="props.isLikeLoading"
      :prepend-icon="props.isLiked ? 'mdi-thumb-up' : 'mdi-thumb-up-outline'"
      variant="text"
      @click="emit('like')"
    >
      {{ likesCount }}
    </v-btn>

    <v-btn
      v-if="canReply && !isReplyActive"
      color="primary"
      density="comfortable"
      prepend-icon="mdi-reply-outline"
      variant="text"
      @click="emit('reply')"
    >
      Ответить
    </v-btn>

    <v-btn
      v-if="canReply && isReplyActive"
      color="error"
      density="comfortable"
      prepend-icon="mdi-close-circle-outline"
      variant="text"
      @click="emit('cancelReply')"
    >
      Отменить ответ
    </v-btn>
  </div>
</template>

<style scoped>
.comment-node-actions__first {
  margin-left: 0;
  padding-left: 0;
  min-width: 0;
}
</style>
