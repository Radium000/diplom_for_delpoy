<script setup>
import { computed } from 'vue'
import CommentComposer from '@/features/comments/components/CommentComposer.vue'
import CommentNodeActions from '@/features/comments/components/CommentNodeActions.vue'

defineOptions({
  name: 'CommentTree',
})

const props = defineProps({
  comments: {
    type: Array,
    default: () => [],
  },
  canReply: {
    type: Boolean,
    default: false,
  },
  canModerate: {
    type: Boolean,
    default: false,
  },
  currentUserId: {
    type: Number,
    default: null,
  },
  deletingIds: {
    type: Array,
    default: () => [],
  },
  likingIds: {
    type: Array,
    default: () => [],
  },
  level: {
    type: Number,
    default: 0,
  },
  activeReplyId: {
    type: Number,
    default: null,
  },
  submittingReply: {
    type: Boolean,
    default: false,
  },
  replyErrorText: {
    type: String,
    default: '',
  },
})

const emit = defineEmits(['reply', 'delete', 'openUser', 'cancelReply', 'submitReply', 'like'])



function formatDate(value) {
  if (!value) {
    return 'Дата не указана'
  }

  const date = new Date(value)
  if (Number.isNaN(date.getTime())) {
    return String(value)
  }

  return date.toLocaleString('ru-RU')
}

function avatarText(comment) {
  const username = comment?.user?.username || ''
  return username.trim().slice(0, 1).toUpperCase() || 'П'
}

function likesCount(comment) {
  const value = Number(comment?.likes_count)
  return Number.isFinite(value) && value >= 0 ? value : 0
}

function isLikedByMe(comment) {
  return Boolean(comment?.is_liked_by_me)
}

function isLikeLoading(comment) {
  const id = Number(comment?.id)
  return Number.isInteger(id) && props.likingIds.includes(id)
}

function canDelete(comment) {
  if (!props.currentUserId && !props.canModerate) {
    return false
  }

  return props.canModerate || comment?.user?.id === props.currentUserId
}

function hasChildren(comment) {
  return Array.isArray(comment?.children) && comment.children.length > 0
}

function isPremiumAuthor(comment) {
  return Boolean(comment?.user?.is_premium)
}

function noopAction() {}
</script>

<template>
  <div class="comment-tree">
    <div
      v-for="comment in comments"
      :key="comment.id"
      :class="['comment', { 'comment--premium': isPremiumAuthor(comment) }]"
      :data-comment-id="comment.id"
    >
      <div class="comment__avatar-column">
        <v-avatar
          color="primary"
          :class="{ 'comment__avatar--premium': isPremiumAuthor(comment) }"
          size="44"
        >
          <v-img v-if="comment.user?.avatar" :src="comment.user.avatar" alt="Аватар автора комментария" cover />
          <span v-else class="text-caption font-weight-bold">{{ avatarText(comment) }}</span>
        </v-avatar>
        <div v-if="hasChildren(comment)" class="comment__line" />
      </div>

      <div class="comment__content">
        <div class="comment__main">
          <div class="d-flex align-start flex-wrap ga-2">
            <button
              :class="['comment__username', { 'comment__username--premium': isPremiumAuthor(comment) }]"
              type="button"
              @click="emit('openUser', comment.user?.id)"
            >
              {{ comment.user?.username || 'Пользователь' }}
            </button>
            <v-icon
              v-if="isPremiumAuthor(comment)"
              class="comment__premium-icon"
              color="warning"
              icon="mdi-crown"
              size="18"
            />
            <span class="text-body-2 text-medium-emphasis">{{ formatDate(comment.created_at) }}</span>
          </div>

          <p class="comment__text text-body-1">{{ comment.text }}</p>

          <CommentNodeActions
            :can-reply="canReply"
            :is-like-loading="isLikeLoading(comment)"
            :is-liked="isLikedByMe(comment)"
            :is-reply-active="activeReplyId === comment.id"
            :likes-count="likesCount(comment)"
            @cancel-reply="emit('cancelReply')"
            @like="emit('like', comment.id)"
            @reply="emit('reply', comment.id)"
            class="ml-1"
          />

          <div v-if="activeReplyId === comment.id" class="mt-2">
            <CommentComposer
              :disabled="false"
              :error-text="replyErrorText"
              :loading="submittingReply"
              :parent-id="comment.id"
              @cancel-reply="emit('cancelReply')"
              @submit="emit('submitReply', $event)"
            />
          </div>
        </div>

        <div class="comment__menu">
          <v-menu location="bottom end">
            <template #activator="{ props: menuProps }">
              <v-btn
                icon="mdi-dots-horizontal"
                size="small"
                variant="text"
                v-bind="menuProps"
              />
            </template>

            <v-list density="compact" min-width="180">
              <v-list-item
                prepend-icon="mdi-flag-outline"
                title="Пожаловаться"
                @click="noopAction"
              />
              <v-list-item
                v-if="canDelete(comment)"
                prepend-icon="mdi-delete-outline"
                title="Удалить"
                @click="emit('delete', comment.id)"
              />
            </v-list>
          </v-menu>
        </div>

        <div v-if="hasChildren(comment)" class="comment__replies">
          <CommentTree
            :can-moderate="canModerate"
            :can-reply="canReply"
            :comments="comment.children"
            :current-user-id="currentUserId"
            :deleting-ids="deletingIds"
            :liking-ids="likingIds"
            :level="level + 1"
            :active-reply-id="activeReplyId"
            :reply-error-text="replyErrorText"
            :submitting-reply="submittingReply"
            @delete="emit('delete', $event)"
            @like="emit('like', $event)"
            @open-user="emit('openUser', $event)"
            @reply="emit('reply', $event)"
            @cancel-reply="emit('cancelReply')"
            @submit-reply="emit('submitReply', $event)"
          />
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.comment-tree {
  display: grid;
  gap: 20px;
}

.comment {
  display: grid;
  grid-template-columns: auto 1fr;
  column-gap: 12px;
  
}

.comment__avatar-column {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.comment__line {
  width: 1px;
  flex: 1 1 auto;
  min-height: 28px;
  background: color-mix(in srgb, currentColor 20%, transparent);
}

.comment__content {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  grid-template-areas:
    'main menu'
    'replies replies';
  column-gap: 8px;
  align-items: start;
  min-width: 0;
}

.comment__main {
  grid-area: main;
  min-width: 0;
  border-radius: 12px;
  padding: 8px 10px;
}

.comment__menu {
  grid-area: menu;
  align-self: start;
}

.comment__username {
  padding: 0;
  border: 0;
  background: transparent;
  cursor: pointer;
  color: inherit;
  font-size: 1.03rem;
  font-weight: 800;
  line-height: 1.3;
  text-align: left;
}

.comment__username:hover {
  text-decoration: underline;
}

.comment__username--premium {
  color: color-mix(in srgb, rgb(var(--v-theme-warning)) 72%, currentColor);
}

.comment__avatar--premium {
  box-shadow:
    0 0 0 2px rgba(var(--v-theme-warning), 0.52),
    0 0 0 6px rgba(var(--v-theme-warning), 0.14);
}

.comment__premium-icon {
  opacity: 0.95;
}

.comment__text {
  margin: 4px 0 8px;
  white-space: pre-wrap;
  line-height: 1.5;
}

.comment__replies {
  grid-area: replies;
  margin-top: 10px;
}

.comment--premium > .comment__content > .comment__main {
  background:
    radial-gradient(circle at right top, rgba(var(--v-theme-primary), 0.12), transparent 46%),
    radial-gradient(circle at left bottom, rgba(var(--v-theme-secondary), 0.08), transparent 40%),
    rgb(var(--v-theme-surface));
  border: 1px solid rgba(var(--v-theme-on-surface), 0.08);
  box-shadow: var(--app-shadow-1);
}
</style>
