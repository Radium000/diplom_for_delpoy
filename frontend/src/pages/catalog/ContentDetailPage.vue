<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AppPage from '@/components/ui/AppPage.vue'
import SectionCard from '@/components/ui/SectionCard.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import { useSnackbar } from '@/composables/useSnackbar'
import {
  addContentToMyLibrary,
  fetchContentItemDetail,
  fetchMyLibraryContentState,
} from '@/features/catalog/api/catalogApi'
import { deleteUserLibraryItem, updateUserItemRating, updateUserItemStatus } from '@/features/library/api/libraryApi'
import ContentHeader from '@/features/catalog/components/ContentHeader.vue'
import ContentRelationsList from '@/features/catalog/components/ContentRelationsList.vue'
import CommentsPanel from '@/features/comments/components/CommentsPanel.vue'
import { useSession } from '@/shared/auth/session'

const route = useRoute()
const router = useRouter()
const { isAuthenticated } = useSession()
const { showInfo, showSuccess } = useSnackbar()

const pageState = ref('loading')
const pageErrorText = ref('')
const addingToLibrary = ref(false)
const statusUpdating = ref(false)
const ratingUpdating = ref(false)
const deletingFromLibrary = ref(false)
const addStatus = ref('planned')

const content = reactive({
  id: null,
  title: '',
  description: '',
  type: '',
  year: null,
  release_date: null,
  country: null,
  average_rating: null,
  ratings_count: 0,
  cover_url: '',
  genres: [],
  tags: [],
  credits: [],
  specific: null,
  relations: [],
})

const libraryState = reactive({
  in_library: false,
  item_id: null,
  status: null,
  rating: null,
  visibility: null,
  updated_at: null,
})

const pageSubtitle = computed(() =>
  content.id ? 'Карточка произведения.' : 'Загрузка карточки произведения.',
)

const highlightedCommentId = computed(() => {
  const value = Number(route.query.comment)
  return Number.isInteger(value) && value > 0 ? value : null
})

function getContentIdFromRoute() {
  const id = Number(route.params.id)
  return Number.isFinite(id) && id > 0 ? id : null
}

function resetLibraryState() {
  libraryState.in_library = false
  libraryState.item_id = null
  libraryState.status = null
  libraryState.rating = null
  libraryState.visibility = null
  libraryState.updated_at = null
}

function applyLibraryState(data) {
  libraryState.in_library = Boolean(data?.in_library)
  libraryState.item_id = data?.item_id ?? null
  libraryState.status = data?.status ?? null
  libraryState.rating = data?.rating ?? null
  libraryState.visibility = data?.visibility ?? null
  libraryState.updated_at = data?.updated_at ?? null

  if (libraryState.status) {
    addStatus.value = libraryState.status
  }
}

function applyContent(data) {
  content.id = data?.id ?? null
  content.title = data?.title ?? ''
  content.description = data?.description ?? ''
  content.type = data?.type ?? ''
  content.year = data?.year ?? null
  content.release_date = data?.release_date ?? null
  content.country = data?.country ?? null
  content.cover_url = data?.cover_url ?? ''
  content.average_rating = typeof data?.average_rating === 'number' ? data.average_rating : null
  content.ratings_count = Number(data?.ratings_count) || 0
  content.genres = Array.isArray(data?.genres) ? data.genres : []
  content.tags = Array.isArray(data?.tags) ? data.tags : []
  content.credits = Array.isArray(data?.credits) ? data.credits : []
  content.specific = data?.specific && typeof data.specific === 'object' ? data.specific : null
  content.relations = Array.isArray(data?.relations) ? data.relations : []
}

async function loadLibraryState(contentId) {
  if (!isAuthenticated.value || !contentId) {
    resetLibraryState()
    return
  }

  try {
    const data = await fetchMyLibraryContentState(contentId)
    applyLibraryState(data)
  } catch {
    resetLibraryState()
  }
}

async function loadContent() {
  const contentId = getContentIdFromRoute()

  if (!contentId) {
    pageState.value = 'error'
    pageErrorText.value = 'Некорректный ID произведения.'
    return
  }

  pageState.value = 'loading'
  pageErrorText.value = ''

  try {
    const data = await fetchContentItemDetail(contentId)
    applyContent(data)
    await loadLibraryState(contentId)
    pageState.value = 'success'
  } catch (error) {
    pageErrorText.value = error?.message || 'Не удалось загрузить карточку произведения.'
    pageState.value = 'error'
  }
}

function openRelatedContent(relatedId) {
  if (!relatedId) {
    return
  }

  router.push(`/catalog/${relatedId}`)
}

function goToLogin() {
  router.push({
    path: '/auth/login',
    query: {
      redirect: route.fullPath,
    },
  })
}

async function handleAddToLibrary() {
  if (!content.id || libraryState.in_library) {
    return
  }

  addingToLibrary.value = true

  try {
    await addContentToMyLibrary({
      contentId: content.id,
      status: addStatus.value,
    })

    await loadLibraryState(content.id)
    showSuccess('Произведение добавлено в вашу медиатеку.')
  } catch (error) {
    showInfo(error?.message || 'Не удалось добавить произведение в медиатеку.')
  } finally {
    addingToLibrary.value = false
  }
}

async function handleUpdateLibraryStatus(status) {
  if (!libraryState.in_library || !libraryState.item_id || !status || status === libraryState.status) {
    return
  }

  const previous = libraryState.status
  statusUpdating.value = true
  libraryState.status = status

  try {
    const updated = await updateUserItemStatus(libraryState.item_id, status)
    libraryState.status = updated?.status || status
    showSuccess('Статус в медиатеке обновлен.')
  } catch (error) {
    libraryState.status = previous
    showInfo(error?.message || 'Не удалось обновить статус в медиатеке.')
  } finally {
    statusUpdating.value = false
  }
}

async function handleUpdateLibraryRating(rating) {
  if (!libraryState.in_library || !libraryState.item_id || rating === libraryState.rating) {
    return
  }

  const previous = libraryState.rating
  ratingUpdating.value = true
  libraryState.rating = rating

  try {
    const updated = await updateUserItemRating(libraryState.item_id, rating)
    libraryState.rating = typeof updated?.rating === 'number' ? updated.rating : null
    showSuccess('Оценка в медиатеке обновлена.')
  } catch (error) {
    libraryState.rating = previous
    showInfo(error?.message || 'Не удалось обновить оценку в медиатеке.')
  } finally {
    ratingUpdating.value = false
  }
}

async function handleRemoveFromLibrary() {
  if (!libraryState.in_library || !libraryState.item_id) {
    return
  }

  deletingFromLibrary.value = true

  try {
    await deleteUserLibraryItem(libraryState.item_id)
    resetLibraryState()
    showSuccess('Произведение удалено из медиатеки.')
  } catch (error) {
    showInfo(error?.message || 'Не удалось удалить произведение из медиатеки.')
  } finally {
    deletingFromLibrary.value = false
  }
}

watch(
  () => route.params.id,
  () => {
    loadContent()
  },
)

onMounted(loadContent)
</script>

<template>
  <AppPage title="Детальная страница контента" :subtitle="pageSubtitle">
    <StateBlock
      v-if="pageState !== 'success'"
      :message="pageErrorText"
      :state="pageState"
      title="Произведение"
      @retry="loadContent"
    />

    <template v-else>
      <SectionCard>
        <ContentHeader
          v-model:add-status="addStatus"
          :adding-to-library="addingToLibrary"
          :content="content"
          :deleting-from-library="deletingFromLibrary"
          :library-state="libraryState"
          :rating-loading="ratingUpdating"
          :status-loading="statusUpdating"
          @add-to-library="handleAddToLibrary"
          @go-to-login="goToLogin"
          @remove-from-library="handleRemoveFromLibrary"
          @update-library-rating="handleUpdateLibraryRating"
          @update-library-status="handleUpdateLibraryStatus"
        />
      </SectionCard>

      <SectionCard>
        <ContentRelationsList :relations="content.relations" @open="openRelatedContent" />
      </SectionCard>

      <SectionCard>
        <CommentsPanel :content-id="content.id" :highlight-comment-id="highlightedCommentId" />
      </SectionCard>
    </template>
  </AppPage>
</template>
