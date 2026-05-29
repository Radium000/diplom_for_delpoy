<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import ConfirmDialog from '@/components/ui/ConfirmDialog.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import { useSnackbar } from '@/composables/useSnackbar'
import { fetchMe } from '@/features/auth/api/authApi'
import {
  createComment,
  deleteCommentById,
  fetchCommentsByContent,
  likeCommentById,
  unlikeCommentById,
} from '@/features/comments/api/commentsApi'
import CommentComposer from '@/features/comments/components/CommentComposer.vue'
import CommentTree from '@/features/comments/components/CommentTree.vue'
import { ROLES } from '@/shared/auth/roles'
import { useSession } from '@/shared/auth/session'

const props = defineProps({
  contentId: {
    type: Number,
    required: true,
  },
  highlightCommentId: {
    type: Number,
    default: null,
  },
})

const { isAuthenticated, currentRole } = useSession()
const { showError, showSuccess } = useSnackbar()
const router = useRouter()

const currentUserId = ref(null)

const commentsState = ref('loading')
const commentsErrorText = ref('')
const comments = ref([])

const submitting = ref(false)
const submitErrorText = ref('')
const replyToId = ref(null)

const deletingIds = ref([])
const deleteDialogOpen = ref(false)
const pendingDeleteId = ref(null)
const deletingPending = ref(false)
const likingIds = ref([])
const panelRef = ref(null)
let highlightTimerId = null

const isEmpty = computed(() => comments.value.length === 0)
const isDeleteLoading = computed(() => deletingPending.value)
const totalComments = computed(() => countComments(comments.value))
const canModerateComments = computed(() => currentRole.value === ROLES.ADMIN)

function normalizeLikesCount(value) {
  const parsed = Number(value)
  if (!Number.isFinite(parsed) || parsed < 0) {
    return 0
  }

  return Math.floor(parsed)
}

function normalizeCommentNode(node) {
  if (!node || typeof node !== 'object') {
    return null
  }

  const childrenRaw = Array.isArray(node.children) ? node.children : []

  return {
    id: node.id,
    user: node.user || null,
    content: node.content,
    parent: node.parent ?? null,
    text: node.text || '',
    created_at: node.created_at || null,
    likes_count: normalizeLikesCount(node.likes_count),
    is_liked_by_me: Boolean(node.is_liked_by_me),
    children: childrenRaw
      .map((child) => normalizeCommentNode(child))
      .filter(Boolean),
  }
}

function updateCommentInTree(nodes, commentId, transform) {
  if (!Array.isArray(nodes) || nodes.length === 0) {
    return { nodes, changed: false, previous: null }
  }

  let changed = false
  let previous = null

  const nextNodes = nodes.map((node) => {
    if (!node) {
      return node
    }

    if (node.id === commentId) {
      if (!changed) {
        previous = node
      }
      changed = true
      return transform(node)
    }

    if (Array.isArray(node.children) && node.children.length) {
      const childResult = updateCommentInTree(node.children, commentId, transform)
      if (childResult.changed) {
        changed = true
        if (!previous) {
          previous = childResult.previous
        }
        return {
          ...node,
          children: childResult.nodes,
        }
      }
    }

    return node
  })

  return {
    nodes: changed ? nextNodes : nodes,
    changed,
    previous,
  }
}

function normalizeCommentsPayload(payload) {
  if (!payload) {
    return []
  }

  if (Array.isArray(payload)) {
    return payload.map((item) => normalizeCommentNode(item)).filter(Boolean)
  }

  if (Array.isArray(payload.results)) {
    return payload.results.map((item) => normalizeCommentNode(item)).filter(Boolean)
  }

  const singleNode = normalizeCommentNode(payload)
  return singleNode ? [singleNode] : []
}

async function resolveCurrentUserId() {
  if (!isAuthenticated.value) {
    currentUserId.value = null
    return
  }

  try {
    const me = await fetchMe()
    currentUserId.value = typeof me?.id === 'number' ? me.id : null
  } catch {
    currentUserId.value = null
  }
}

async function loadComments() {
  commentsState.value = 'loading'
  commentsErrorText.value = ''

  try {
    const data = await fetchCommentsByContent(props.contentId)
    comments.value = normalizeCommentsPayload(data)
    commentsState.value = comments.value.length ? 'success' : 'empty'
    await scrollToHighlightedComment()
  } catch (error) {
    commentsErrorText.value = error?.message || 'Не удалось загрузить комментарии.'
    commentsState.value = 'error'
  }
}

async function scrollToHighlightedComment() {
  const targetId = Number(props.highlightCommentId)
  if (!Number.isInteger(targetId) || targetId <= 0) {
    return
  }

  await nextTick()

  const root = panelRef.value
  if (!root) {
    return
  }

  const target = root.querySelector(`[data-comment-id="${targetId}"]`)
  if (!target) {
    return
  }

  target.scrollIntoView({
    behavior: 'smooth',
    block: 'center',
  })

  target.classList.remove('comment-target-highlight')
  // force reflow to restart animation when targeting same comment repeatedly
  // eslint-disable-next-line no-unused-expressions
  target.offsetWidth
  target.classList.add('comment-target-highlight')

  if (highlightTimerId) {
    clearTimeout(highlightTimerId)
  }

  highlightTimerId = setTimeout(() => {
    target.classList.remove('comment-target-highlight')
  }, 2200)
}

function onReply(commentId) {
  if (!isAuthenticated.value) {
    return
  }

  submitErrorText.value = ''
  replyToId.value = commentId
}

function cancelReply() {
  submitErrorText.value = ''
  replyToId.value = null
}

async function onSubmitComment({ text, parentId }) {
  if (!isAuthenticated.value) {
    submitErrorText.value = 'Для отправки комментария требуется авторизация.'
    return
  }

  submitting.value = true
  submitErrorText.value = ''

  try {
    await createComment({
      content_id: props.contentId,
      text,
      parent_id: parentId ?? null,
    })

    replyToId.value = null
    showSuccess(parentId ? 'Ответ опубликован.' : 'Комментарий опубликован.')
    await loadComments()
  } catch (error) {
    submitErrorText.value = error?.message || 'Не удалось отправить комментарий.'
  } finally {
    submitting.value = false
  }
}

function requestDelete(commentId) {
  pendingDeleteId.value = commentId
  deleteDialogOpen.value = true
}

async function confirmDelete() {
  if (!pendingDeleteId.value) {
    deleteDialogOpen.value = false
    return
  }

  const commentId = pendingDeleteId.value
  deletingIds.value = [...deletingIds.value, commentId]
  deletingPending.value = true

  try {
    await deleteCommentById(commentId)
    showSuccess('Комментарий удален.')
    await loadComments()
  } catch (error) {
    submitErrorText.value = error?.message || 'Не удалось удалить комментарий.'
  } finally {
    deletingIds.value = deletingIds.value.filter((id) => id !== commentId)
    pendingDeleteId.value = null
    deleteDialogOpen.value = false
    deletingPending.value = false
  }
}

function openUserProfile(userId) {
  const parsed = Number(userId)
  if (!Number.isFinite(parsed) || parsed <= 0) {
    return
  }

  router.push(`/users/${parsed}`)
}

async function toggleLike(commentId) {
  if (!isAuthenticated.value) {
    showError('Авторизуйтесь, чтобы ставить лайки.')
    return
  }

  const parsedId = Number(commentId)
  if (!Number.isInteger(parsedId) || parsedId <= 0) {
    return
  }

  if (likingIds.value.includes(parsedId)) {
    return
  }

  let wasLiked = false
  let hasTarget = false

  const optimistic = updateCommentInTree(comments.value, parsedId, (node) => {
    hasTarget = true
    wasLiked = Boolean(node.is_liked_by_me)
    const nextLiked = !wasLiked
    const currentCount = normalizeLikesCount(node.likes_count)
    const nextCount = nextLiked ? currentCount + 1 : Math.max(0, currentCount - 1)

    return {
      ...node,
      is_liked_by_me: nextLiked,
      likes_count: nextCount,
    }
  })

  if (!hasTarget || !optimistic.changed) {
    return
  }

  comments.value = optimistic.nodes
  likingIds.value = [...likingIds.value, parsedId]

  try {
    if (wasLiked) {
      await unlikeCommentById(parsedId)
    } else {
      await likeCommentById(parsedId)
    }
  } catch (error) {
    const rollback = updateCommentInTree(comments.value, parsedId, (node) => ({
      ...node,
      is_liked_by_me: wasLiked,
      likes_count: normalizeLikesCount(optimistic.previous?.likes_count),
    }))
    if (rollback.changed) {
      comments.value = rollback.nodes
    }
    showError(error?.message || 'Не удалось изменить лайк комментария.')
  } finally {
    likingIds.value = likingIds.value.filter((id) => id !== parsedId)
  }
}

function countComments(nodes) {
  if (!Array.isArray(nodes) || !nodes.length) {
    return 0
  }

  return nodes.reduce((total, node) => {
    const childrenCount = countComments(node?.children)
    return total + 1 + childrenCount
  }, 0)
}

watch(
  () => props.contentId,
  () => {
    replyToId.value = null
    loadComments()
  },
)

watch(
  () => props.highlightCommentId,
  () => {
    if (commentsState.value === 'success') {
      scrollToHighlightedComment()
    }
  },
)

onMounted(async () => {
  await resolveCurrentUserId()
  await loadComments()
})

onBeforeUnmount(() => {
  if (highlightTimerId) {
    clearTimeout(highlightTimerId)
    highlightTimerId = null
  }
})
</script>

<template>
  <section ref="panelRef" class="comments-panel">
    <div class="comments-panel__header d-flex align-center justify-space-between flex-wrap ga-2">
      <h2 class="text-h5 font-weight-bold">Комментарии</h2>
      <v-chip prepend-icon="mdi-comment-outline" size="small" variant="tonal">
        {{ totalComments }}
      </v-chip>
    </div>
    <CommentComposer
      :disabled="!isAuthenticated"
      :error-text="replyToId ? '' : submitErrorText"
      :loading="submitting"
      :parent-id="null"
      @submit="onSubmitComment"
    />

    <v-alert v-if="!isAuthenticated" type="info" variant="tonal">
      Авторизуйтесь, чтобы публиковать комментарии и ответы.
    </v-alert>

    <div>
      <StateBlock
        v-if="commentsState !== 'success' && !(commentsState === 'empty' && isEmpty)"
        :message="commentsErrorText"
        :state="commentsState"
        title="Комментарии"
        @retry="loadComments"
      />

      <StateBlock
        v-else-if="commentsState === 'empty' && isEmpty"
        message="Пока нет комментариев. Будьте первым."
        state="empty"
        title="Комментарии"
      />

      <CommentTree
        v-else
        :can-moderate="canModerateComments"
        :liking-ids="likingIds"
        :can-reply="isAuthenticated"
        :active-reply-id="replyToId"
        :comments="comments"
        :current-user-id="currentUserId"
        :deleting-ids="deletingIds"
        :reply-error-text="replyToId ? submitErrorText : ''"
        :submitting-reply="submitting"
        @cancel-reply="cancelReply"
        @delete="requestDelete"
        @like="toggleLike"
        @open-user="openUserProfile"
        @reply="onReply"
        @submit-reply="onSubmitComment"
      />
    </div>

    <ConfirmDialog
      v-model="deleteDialogOpen"
      confirm-text="Удалить"
      danger
      :loading="isDeleteLoading"
      text="Удалить комментарий без возможности восстановления?"
      title="Подтвердите удаление"
      @confirm="confirmDelete"
    />
  </section>
</template>

<style scoped>
.comments-panel__header {
  min-height: 44px;
}
.comments-panel {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

:deep(.comment-target-highlight) {
  border-radius: 12px;
  background-color: rgba(var(--v-theme-primary), 0.14);
  box-shadow: 0 0 0 2px rgba(var(--v-theme-primary), 0.28);
  transition: background-color 0.25s ease, box-shadow 0.25s ease;
}
</style>
