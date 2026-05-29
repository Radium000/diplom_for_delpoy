<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import SectionCard from '@/components/ui/SectionCard.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import ConfirmDialog from '@/components/ui/ConfirmDialog.vue'
import { API_ERROR_KIND } from '@/shared/api/errors'
import { useSnackbar } from '@/composables/useSnackbar'
import { redirectIfManageForbidden } from '@/features/manage/utils/accessGuard'
import RelationDraftManager from '@/features/manage/components/RelationDraftManager.vue'
import ReferenceQuickCreateButton from '@/features/manage/components/ReferenceQuickCreateButton.vue'
import ManageSectionIntro from '@/features/manage/components/ManageSectionIntro.vue'
import {
  createCatalogRelation,
  deleteCatalogRelation,
  deleteCatalogContentCover,
  deleteCatalogBook,
  deleteCatalogGame,
  deleteCatalogMovie,
  deleteCatalogSeason,
  fetchCatalogCountries,
  fetchCatalogCreators,
  fetchCatalogGameGenres,
  fetchCatalogGameModes,
  fetchCatalogGenres,
  fetchCatalogPlatforms,
  fetchCatalogTags,
  fetchContentItemDetail,
  uploadCatalogContentCover,
  updateCatalogBook,
  updateCatalogGame,
  updateCatalogMovie,
  updateCatalogSeason,
} from '@/features/catalog/api/catalogApi'
import ContentCover from '@/features/catalog/components/ContentCover.vue'

const route = useRoute()
const router = useRouter()
const { showSuccess, showInfo } = useSnackbar()

const loading = ref(false)
const refsLoading = ref(false)
const saving = ref(false)
const deleting = ref(false)
const coverUpdating = ref(false)
const pageError = ref('')
const formError = ref('')
const deleteDialogOpen = ref(false)
const coverFiles = ref([])

const options = reactive({
  genres: [],
  tags: [],
  platforms: [],
  gameGenres: [],
  gameModes: [],
  creators: [],
  countries: [],
})

const fieldErrors = reactive({
  title: [],
  description: [],
  year: [],
  release_date: [],
  country_id: [],
  genre_ids: [],
  tag_ids: [],
  pages: [],
  duration_minutes: [],
  episodes_count: [],
  episode_duration_avg: [],
  developer_id: [],
  platform_ids: [],
  game_genre_ids: [],
  mode_ids: [],
})

const form = reactive({
  type: 'game',
  title: '',
  description: '',
  year: '',
  release_date: '',
  country_id: null,
  genre_ids: [],
  tag_ids: [],
  pages: '',
  duration_minutes: '',
  episodes_count: '',
  episode_duration_avg: '',
  developer_id: null,
  platform_ids: [],
  game_genre_ids: [],
  mode_ids: [],
  cover_url: '',
})

const relationDrafts = ref([])
const initialRelationSnapshot = ref([])

const contentId = computed(() => Number(route.params.contentId))
const routeType = computed(() => String(route.params.type || ''))
const allowedTypes = Object.freeze(['game', 'movie', 'book', 'season'])

const pageTitle = computed(() => {
  const map = {
    game: 'Редактирование игры',
    movie: 'Редактирование фильма',
    book: 'Редактирование книги',
    season: 'Редактирование сериала',
  }

  return map[form.type] || 'Редактирование контента'
})

const pageState = computed(() => {
  if (loading.value || refsLoading.value) {
    return 'loading'
  }

  if (pageError.value) {
    return 'error'
  }

  return 'success'
})

const showGameFields = computed(() => form.type === 'game')
const showMovieFields = computed(() => form.type === 'movie')
const showBookFields = computed(() => form.type === 'book')
const showSeriesFields = computed(() => form.type === 'season')

const creatorsAsItems = computed(() =>
  options.creators.map((item) => ({
    title: `${item.name} (${item.type === 'company' ? 'Компания' : 'Персона'})`,
    value: item.id,
  })),
)

function upsertReferenceOption(list, created) {
  const id = Number(created?.id)
  if (!Number.isInteger(id) || id <= 0) {
    return Array.isArray(list) ? list : []
  }

  const source = Array.isArray(list) ? list : []
  const next = source.filter((item) => Number(item?.id) !== id)
  next.push(created)
  return next
}

function appendUniqueId(target, id) {
  const parsed = Number(id)
  if (!Number.isInteger(parsed) || parsed <= 0) {
    return Array.isArray(target) ? target : []
  }

  const source = Array.isArray(target) ? target : []
  if (source.includes(parsed)) {
    return source
  }

  return [...source, parsed]
}

function handleReferenceCreated(resource, created) {
  const id = Number(created?.id)
  if (!Number.isInteger(id) || id <= 0) {
    return
  }

  if (resource === 'countries') {
    options.countries = upsertReferenceOption(options.countries, created)
    form.country_id = id
    return
  }

  if (resource === 'genres') {
    options.genres = upsertReferenceOption(options.genres, created)
    form.genre_ids = appendUniqueId(form.genre_ids, id)
    return
  }

  if (resource === 'tags') {
    options.tags = upsertReferenceOption(options.tags, created)
    form.tag_ids = appendUniqueId(form.tag_ids, id)
    return
  }

  if (resource === 'creators') {
    options.creators = upsertReferenceOption(options.creators, created)
    form.developer_id = id
    return
  }

  if (resource === 'platforms') {
    options.platforms = upsertReferenceOption(options.platforms, created)
    form.platform_ids = appendUniqueId(form.platform_ids, id)
    return
  }

  if (resource === 'game-genres') {
    options.gameGenres = upsertReferenceOption(options.gameGenres, created)
    form.game_genre_ids = appendUniqueId(form.game_genre_ids, id)
    return
  }

  if (resource === 'game-modes') {
    options.gameModes = upsertReferenceOption(options.gameModes, created)
    form.mode_ids = appendUniqueId(form.mode_ids, id)
  }
}

function normalizePositiveInteger(value) {
  if (value === '' || value === null || value === undefined) {
    return undefined
  }

  const parsed = Number(value)
  if (!Number.isFinite(parsed)) {
    return undefined
  }

  return Math.trunc(parsed)
}

function normalizeDateValue(value) {
  if (!value) {
    return null
  }

  if (typeof value === 'string') {
    const trimmed = value.trim()
    if (!trimmed) {
      return null
    }
    return trimmed.slice(0, 10)
  }

  const parsed = new Date(value)
  if (Number.isNaN(parsed.getTime())) {
    return null
  }

  return parsed.toISOString().slice(0, 10)
}

function extractIdArray(input) {
  if (!Array.isArray(input)) {
    return []
  }

  return input
    .map((item) => {
      if (typeof item === 'number') {
        return item
      }

      if (item && typeof item === 'object') {
        return Number(item.id)
      }

      return NaN
    })
    .filter((value) => Number.isInteger(value) && value > 0)
}

function extractSingleId(input) {
  if (typeof input === 'number' && Number.isInteger(input) && input > 0) {
    return input
  }

  if (input && typeof input === 'object') {
    const parsed = Number(input.id)
    if (Number.isInteger(parsed) && parsed > 0) {
      return parsed
    }
  }

  return null
}

function resetFieldErrors() {
  Object.keys(fieldErrors).forEach((key) => {
    fieldErrors[key] = []
  })
}

function prefillFromDetail(detail) {
  const specific = detail?.specific && typeof detail.specific === 'object' ? detail.specific : {}

  form.type = detail?.type || routeType.value
  form.title = detail?.title || ''
  form.description = detail?.description || ''
  form.year = detail?.year ?? ''
  form.release_date = detail?.release_date || ''
  form.country_id = extractSingleId(detail?.country_id) || extractSingleId(detail?.country)
  form.genre_ids = Array.isArray(detail?.genres) ? detail.genres.map((item) => item.id).filter(Boolean) : []
  form.tag_ids = Array.isArray(detail?.tags) ? detail.tags.map((item) => item.id).filter(Boolean) : []

  form.pages = specific?.pages ?? ''
  form.duration_minutes = specific?.duration_minutes ?? ''
  form.episodes_count = specific?.episodes_count ?? ''
  form.episode_duration_avg = specific?.episode_duration_avg ?? ''

  form.developer_id =
    extractSingleId(specific?.developer_id) ||
    extractSingleId(specific?.developer) ||
    null

  form.platform_ids =
    extractIdArray(specific?.platform_ids).length > 0
      ? extractIdArray(specific?.platform_ids)
      : extractIdArray(specific?.platforms)

  form.game_genre_ids =
    extractIdArray(specific?.game_genre_ids).length > 0
      ? extractIdArray(specific?.game_genre_ids)
      : extractIdArray(specific?.game_genres)

  form.mode_ids =
    extractIdArray(specific?.mode_ids).length > 0
      ? extractIdArray(specific?.mode_ids)
      : extractIdArray(specific?.modes)

  form.cover_url = detail?.cover_url || ''

  const normalizedRelations = Array.isArray(detail?.relations)
    ? detail.relations.map((relation, index) => {
        const relationId =
          Number(relation?.id) ||
          Number(relation?.relation_id) ||
          Number(relation?.pk) ||
          null

        const toContentId =
          Number(relation?.related_content?.id) ||
          Number(relation?.related_content_id) ||
          Number(relation?.to_content?.id) ||
          Number(relation?.to_content_id) ||
          Number(relation?.content_id) ||
          null

        const title =
          relation?.related_content?.title ||
          relation?.to_content?.title ||
          relation?.to_title ||
          relation?.title ||
          (Number.isInteger(toContentId) ? `Произведение #${toContentId}` : 'Связанное произведение')

        const subtitle =
          relation?.related_content?.release_date ||
          relation?.to_content?.release_date ||
          ''

        return {
          uid: relationId ? `relation-${relationId}` : `relation-local-${index}`,
          relationId: Number.isInteger(relationId) && relationId > 0 ? relationId : null,
          toContentId: Number.isInteger(toContentId) && toContentId > 0 ? toContentId : null,
          relationType: relation?.relation_type || relation?.type || 'sequel',
          title,
          subtitle: subtitle ? String(subtitle) : '',
        }
      })
    : []

  relationDrafts.value = normalizedRelations
  initialRelationSnapshot.value = normalizedRelations.map((item) => ({ ...item }))
}

function buildBasePayload() {
  return {
    title: String(form.title || '').trim(),
    description: String(form.description || '').trim(),
    year: normalizePositiveInteger(form.year),
    release_date: normalizeDateValue(form.release_date),
    country_id: normalizePositiveInteger(form.country_id) ?? null,
    genre_ids: Array.isArray(form.genre_ids) ? form.genre_ids : [],
    tag_ids: Array.isArray(form.tag_ids) ? form.tag_ids : [],
  }
}

function buildPayload() {
  const base = buildBasePayload()

  if (form.type === 'game') {
    return {
      ...base,
      developer_id: form.developer_id || null,
      platform_ids: Array.isArray(form.platform_ids) ? form.platform_ids : [],
      game_genre_ids: Array.isArray(form.game_genre_ids) ? form.game_genre_ids : [],
      mode_ids: Array.isArray(form.mode_ids) ? form.mode_ids : [],
    }
  }

  if (form.type === 'movie') {
    return {
      ...base,
      duration_minutes: normalizePositiveInteger(form.duration_minutes),
    }
  }

  if (form.type === 'book') {
    return {
      ...base,
      pages: normalizePositiveInteger(form.pages),
    }
  }

  return {
    ...base,
    episodes_count: normalizePositiveInteger(form.episodes_count),
    episode_duration_avg: normalizePositiveInteger(form.episode_duration_avg),
  }
}

async function loadReferences(type) {
  refsLoading.value = true

  try {
    const tasks = [fetchCatalogGenres(), fetchCatalogTags(), fetchCatalogCountries()]

    if (type === 'game') {
      tasks.push(fetchCatalogPlatforms(), fetchCatalogGameGenres(), fetchCatalogGameModes(), fetchCatalogCreators())
    }

    const result = await Promise.all(tasks)
    options.genres = Array.isArray(result[0]) ? result[0] : []
    options.tags = Array.isArray(result[1]) ? result[1] : []
    options.countries = Array.isArray(result[2]) ? result[2] : []

    if (type === 'game') {
      options.platforms = Array.isArray(result[3]) ? result[3] : []
      options.gameGenres = Array.isArray(result[4]) ? result[4] : []
      options.gameModes = Array.isArray(result[5]) ? result[5] : []
      options.creators = Array.isArray(result[6]) ? result[6] : []
    } else {
      options.platforms = []
      options.gameGenres = []
      options.gameModes = []
      options.creators = []
    }
  } finally {
    refsLoading.value = false
  }
}

async function loadPage() {
  pageError.value = ''
  formError.value = ''
  loading.value = true

  try {
    if (!Number.isInteger(contentId.value) || contentId.value <= 0) {
      throw new Error('Некорректный идентификатор произведения.')
    }

    if (!allowedTypes.includes(routeType.value)) {
      throw new Error('Некорректный тип произведения в маршруте.')
    }

    const detail = await fetchContentItemDetail(contentId.value)

    if (!detail || detail.type !== routeType.value) {
      throw new Error('Тип в маршруте не соответствует типу произведения.')
    }

    prefillFromDetail(detail)
    await loadReferences(detail.type)
  } catch (error) {
    if (redirectIfManageForbidden({ error, router })) {
      return
    }

    pageError.value = error?.message || 'Не удалось загрузить данные для редактирования.'
  } finally {
    loading.value = false
  }
}

async function submitUpdate() {
  if (saving.value || pageState.value !== 'success') {
    return
  }

  resetFieldErrors()
  formError.value = ''
  saving.value = true

  try {
    const payload = buildPayload()

    if (form.type === 'game') {
      await updateCatalogGame(contentId.value, payload)
    } else if (form.type === 'movie') {
      await updateCatalogMovie(contentId.value, payload)
    } else if (form.type === 'book') {
      await updateCatalogBook(contentId.value, payload)
    } else if (form.type === 'season') {
      await updateCatalogSeason(contentId.value, payload)
    }

    const initialById = new Map(
      (Array.isArray(initialRelationSnapshot.value) ? initialRelationSnapshot.value : [])
        .filter((item) => Number.isInteger(Number(item?.relationId)) && Number(item.relationId) > 0)
        .map((item) => [Number(item.relationId), item]),
    )

    const current = (Array.isArray(relationDrafts.value) ? relationDrafts.value : []).map((item) => ({
      relationId: Number.isInteger(Number(item?.relationId)) ? Number(item.relationId) : null,
      toContentId: Number.isInteger(Number(item?.toContentId)) ? Number(item.toContentId) : null,
      relationType: item?.relationType || 'sequel',
    }))

    const currentIds = new Set(
      current
        .filter((item) => Number.isInteger(item.relationId) && item.relationId > 0)
        .map((item) => Number(item.relationId)),
    )

    const relationIdsToDelete = []
    const relationsToCreate = []

    initialById.forEach((_, relationId) => {
      if (!currentIds.has(relationId)) {
        relationIdsToDelete.push(relationId)
      }
    })

    current.forEach((item) => {
      if (!Number.isInteger(item.toContentId) || item.toContentId <= 0 || item.toContentId === contentId.value) {
        return
      }

      if (!Number.isInteger(item.relationId) || item.relationId <= 0) {
        relationsToCreate.push(item)
        return
      }

      const initial = initialById.get(item.relationId)
      if (!initial) {
        relationsToCreate.push(item)
        return
      }

      const changed =
        Number(initial.toContentId) !== Number(item.toContentId) ||
        String(initial.relationType || 'sequel') !== String(item.relationType || 'sequel')

      if (changed) {
        relationIdsToDelete.push(item.relationId)
        relationsToCreate.push(item)
      }
    })

    let relationDeleteFailed = 0
    let relationCreateFailed = 0

    const uniqueDeleteIds = [...new Set(relationIdsToDelete)]
    for (const relationId of uniqueDeleteIds) {
      try {
        await deleteCatalogRelation(relationId)
      } catch (relationError) {
        if (redirectIfManageForbidden({ error: relationError, router })) {
          return
        }
        relationDeleteFailed += 1
      }
    }

    for (const relation of relationsToCreate) {
      try {
        await createCatalogRelation({
          from_content_id: contentId.value,
          to_content_id: relation.toContentId,
          relation_type: relation.relationType || 'sequel',
        })
      } catch (relationError) {
        if (redirectIfManageForbidden({ error: relationError, router })) {
          return
        }
        relationCreateFailed += 1
      }
    }

    showSuccess('Изменения сохранены.')

    if (relationDeleteFailed > 0 || relationCreateFailed > 0) {
      showInfo(`Связи применены частично. Ошибок удаления: ${relationDeleteFailed}, создания: ${relationCreateFailed}.`)
    }

    await router.push('/catalog/manage/content')
  } catch (error) {
    if (redirectIfManageForbidden({ error, router })) {
      return
    }

    formError.value = error?.message || 'Не удалось сохранить изменения.'

    if (error?.kind === API_ERROR_KIND.VALIDATION && error?.fields && typeof error.fields === 'object') {
      Object.keys(fieldErrors).forEach((key) => {
        const value = error.fields?.[key]
        if (Array.isArray(value)) {
          fieldErrors[key] = value
          return
        }

        if (key === 'country_id' && Array.isArray(error.fields?.country)) {
          fieldErrors[key] = error.fields.country
          return
        }

        fieldErrors[key] = []
      })
    }
  } finally {
    saving.value = false
  }
}

async function confirmDelete() {
  if (deleting.value) {
    return
  }

  deleting.value = true

  try {
    if (form.type === 'game') {
      await deleteCatalogGame(contentId.value)
    } else if (form.type === 'movie') {
      await deleteCatalogMovie(contentId.value)
    } else if (form.type === 'book') {
      await deleteCatalogBook(contentId.value)
    } else if (form.type === 'season') {
      await deleteCatalogSeason(contentId.value)
    }

    showSuccess('Произведение удалено.')
    deleteDialogOpen.value = false
    await router.push('/catalog/manage/content')
  } catch (error) {
    if (redirectIfManageForbidden({ error, router })) {
      return
    }

    formError.value = error?.message || 'Не удалось удалить произведение.'
  } finally {
    deleting.value = false
  }
}

async function uploadCover() {
  const file = Array.isArray(coverFiles.value) ? coverFiles.value[0] : null

  if (!file || coverUpdating.value) {
    return
  }

  coverUpdating.value = true
  formError.value = ''

  try {
    const updated = await uploadCatalogContentCover({
      type: form.type,
      contentId: contentId.value,
      file,
    })

    form.cover_url = updated?.cover_url || ''
    coverFiles.value = []
    showSuccess('Обложка обновлена.')
  } catch (error) {
    if (redirectIfManageForbidden({ error, router })) {
      return
    }

    formError.value = error?.message || 'Не удалось загрузить обложку.'
  } finally {
    coverUpdating.value = false
  }
}

async function removeCover() {
  if (coverUpdating.value) {
    return
  }

  coverUpdating.value = true
  formError.value = ''

  try {
    const updated = await deleteCatalogContentCover({
      type: form.type,
      contentId: contentId.value,
    })

    form.cover_url = updated?.cover_url || ''
    showSuccess('Обложка удалена.')
  } catch (error) {
    if (redirectIfManageForbidden({ error, router })) {
      return
    }

    formError.value = error?.message || 'Не удалось удалить обложку.'
  } finally {
    coverUpdating.value = false
  }
}

function goBack() {
  router.push('/catalog/manage/content')
}

onMounted(loadPage)
</script>

<template>
  <SectionCard>
    <ManageSectionIntro :title="pageTitle" subtitle="Измените поля и сохраните обновления или удалите произведение." />
  </SectionCard>

  <SectionCard>
    <StateBlock
      v-if="pageState !== 'success'"
      :message="pageError"
      :state="pageState"
      title="Редактирование контента"
      @retry="loadPage"
    />

    <v-form v-else class="edit-content-page__form" @submit.prevent="submitUpdate">
      <v-alert v-if="formError" type="error" variant="tonal">{{ formError }}</v-alert>

      <div class="edit-content-page__cover-section">
        <div class="edit-content-page__cover-preview">
          <ContentCover :cover-url="form.cover_url" :title="form.title || 'Обложка'" :type="form.type" />
        </div>

        <div class="edit-content-page__cover-controls">
          <v-file-upload
            v-model="coverFiles"
            clearable
            density="comfortable"
            filter-by-type="image/*"
            label="Новый файл обложки"
            prepend-icon="mdi-image-plus-outline"
            show-size
            subtitle="PNG/JPG/WebP"
            title="Перетащите файл или нажмите «Обзор»"
          />

          <div class="edit-content-page__cover-actions">
            <v-btn
              :disabled="!coverFiles.length || saving || deleting"
              :loading="coverUpdating"
              color="primary"
              prepend-icon="mdi-upload"
              @click="uploadCover"
            >
              Загрузить обложку
            </v-btn>
            <v-btn
              :disabled="!form.cover_url || saving || deleting"
              :loading="coverUpdating"
              color="error"
              prepend-icon="mdi-delete-outline"
              variant="outlined"
              @click="removeCover"
            >
              Удалить обложку
            </v-btn>
          </div>
        </div>
      </div>

      <v-text-field
        v-model="form.title"
        :error-messages="fieldErrors.title"
        density="comfortable"
        label="Название"
        required
        variant="outlined"
      />

      <v-textarea
        v-model="form.description"
        :error-messages="fieldErrors.description"
        auto-grow
        density="comfortable"
        label="Описание"
        required
        rows="3"
        variant="outlined"
      />

      <div class="edit-content-page__grid edit-content-page__grid--three">
        <v-text-field
          v-model="form.year"
          :error-messages="fieldErrors.year"
          density="comfortable"
          label="Год"
          type="number"
          variant="outlined"
        />

        <v-date-input
          v-model="form.release_date"
          :error-messages="fieldErrors.release_date"
          clearable
          density="comfortable"
          hide-actions
          label="Дата релиза"
          variant="outlined"
        />

        <div class="edit-content-page__reference-field">
          <v-select
            v-model="form.country_id"
            :error-messages="fieldErrors.country_id"
            :items="options.countries"
            clearable
            density="comfortable"
            item-title="name"
            item-value="id"
            label="Страна"
            variant="outlined"
          />
          <ReferenceQuickCreateButton
            resource="countries"
            :disabled="saving || deleting"
            @created="handleReferenceCreated('countries', $event)"
          />
        </div>
      </div>

      <div class="edit-content-page__reference-field">
        <v-select
          v-model="form.genre_ids"
          :error-messages="fieldErrors.genre_ids"
          :items="options.genres"
          chips
          closable-chips
          item-title="name"
          item-value="id"
          label="Жанры"
          multiple
          variant="outlined"
        />
        <ReferenceQuickCreateButton
          resource="genres"
          :disabled="saving || deleting"
          @created="handleReferenceCreated('genres', $event)"
        />
      </div>

      <div class="edit-content-page__reference-field">
        <v-select
          v-model="form.tag_ids"
          :error-messages="fieldErrors.tag_ids"
          :items="options.tags"
          chips
          closable-chips
          item-title="name"
          item-value="id"
          label="Теги"
          multiple
          variant="outlined"
        />
        <ReferenceQuickCreateButton
          resource="tags"
          :disabled="saving || deleting"
          @created="handleReferenceCreated('tags', $event)"
        />
      </div>

      <RelationDraftManager
        v-model="relationDrafts"
        :disabled="saving || deleting"
        :exclude-content-id="contentId"
        subtitle="Добавляйте, редактируйте и удаляйте связи в списке. Изменения применятся при сохранении."
      />

      <template v-if="showBookFields">
        <v-text-field
          v-model="form.pages"
          :error-messages="fieldErrors.pages"
          density="comfortable"
          label="Количество страниц"
          min="1"
          type="number"
          variant="outlined"
        />
      </template>

      <template v-if="showMovieFields">
        <v-text-field
          v-model="form.duration_minutes"
          :error-messages="fieldErrors.duration_minutes"
          density="comfortable"
          label="Длительность (минуты)"
          min="1"
          type="number"
          variant="outlined"
        />
      </template>

      <template v-if="showSeriesFields">
        <div class="edit-content-page__grid edit-content-page__grid--two">
          <v-text-field
            v-model="form.episodes_count"
            :error-messages="fieldErrors.episodes_count"
            density="comfortable"
            label="Количество эпизодов"
            min="1"
            type="number"
            variant="outlined"
          />

          <v-text-field
            v-model="form.episode_duration_avg"
            :error-messages="fieldErrors.episode_duration_avg"
            density="comfortable"
            label="Средняя длительность эпизода (мин)"
            min="1"
            type="number"
            variant="outlined"
          />
        </div>
      </template>

      <template v-if="showGameFields">
        <div class="edit-content-page__grid edit-content-page__grid--two">
          <div class="edit-content-page__reference-field">
            <v-select
              v-model="form.developer_id"
              :error-messages="fieldErrors.developer_id"
              :items="creatorsAsItems"
              clearable
              label="Разработчик"
              variant="outlined"
            />
            <ReferenceQuickCreateButton
              resource="creators"
              :disabled="saving || deleting"
              @created="handleReferenceCreated('creators', $event)"
            />
          </div>

          <div class="edit-content-page__reference-field">
            <v-select
              v-model="form.platform_ids"
              :error-messages="fieldErrors.platform_ids"
              :items="options.platforms"
              chips
              closable-chips
              item-title="name"
              item-value="id"
              label="Платформы"
              multiple
              variant="outlined"
            />
            <ReferenceQuickCreateButton
              resource="platforms"
              :disabled="saving || deleting"
              @created="handleReferenceCreated('platforms', $event)"
            />
          </div>
        </div>

        <div class="edit-content-page__grid edit-content-page__grid--two">
          <div class="edit-content-page__reference-field">
            <v-select
              v-model="form.game_genre_ids"
              :error-messages="fieldErrors.game_genre_ids"
              :items="options.gameGenres"
              chips
              closable-chips
              item-title="name"
              item-value="id"
              label="Игровые жанры"
              multiple
              variant="outlined"
            />
            <ReferenceQuickCreateButton
              resource="game-genres"
              :disabled="saving || deleting"
              @created="handleReferenceCreated('game-genres', $event)"
            />
          </div>

          <div class="edit-content-page__reference-field">
            <v-select
              v-model="form.mode_ids"
              :error-messages="fieldErrors.mode_ids"
              :items="options.gameModes"
              chips
              closable-chips
              item-title="name"
              item-value="id"
              label="Режимы игры"
              multiple
              variant="outlined"
            />
            <ReferenceQuickCreateButton
              resource="game-modes"
              :disabled="saving || deleting"
              @created="handleReferenceCreated('game-modes', $event)"
            />
          </div>
        </div>
      </template>

      <div class="edit-content-page__actions">
        <v-btn :loading="saving" color="primary" prepend-icon="mdi-content-save" type="submit">
          Сохранить
        </v-btn>
        <v-btn :disabled="saving || deleting" prepend-icon="mdi-arrow-left" variant="outlined" @click="goBack">
          Назад к списку
        </v-btn>
        <v-spacer />
        <v-btn
          :disabled="saving || deleting"
          color="error"
          prepend-icon="mdi-delete-outline"
          variant="outlined"
          @click="deleteDialogOpen = true"
        >
          Удалить
        </v-btn>
      </div>
    </v-form>
  </SectionCard>

  <ConfirmDialog
    v-model="deleteDialogOpen"
    :loading="deleting"
    cancel-text="Отмена"
    confirm-text="Удалить"
    danger
    text="Удаление необратимо. Вы уверены, что хотите удалить это произведение?"
    title="Подтвердите удаление"
    @confirm="confirmDelete"
  />
</template>

<style scoped>
.edit-content-page__form {
  display: grid;
  gap: var(--app-space-3);
}

.edit-content-page__grid {
  display: grid;
  gap: var(--app-space-3);
}

.edit-content-page__cover-section {
  display: grid;
  grid-template-columns: minmax(180px, 240px) minmax(0, 1fr);
  gap: var(--app-space-4);
}

.edit-content-page__cover-preview {
  width: 100%;
}

.edit-content-page__cover-controls {
  display: grid;
  gap: var(--app-space-3);
}

.edit-content-page__cover-actions {
  display: flex;
  flex-wrap: wrap;
  gap: var(--app-space-2);
}

.edit-content-page__grid--two {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.edit-content-page__grid--three {
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.edit-content-page__actions {
  display: flex;
  gap: var(--app-space-2);
  align-items: center;
  flex-wrap: wrap;
}

.edit-content-page__reference-field {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: var(--app-space-1);
  align-items: start;
}

@media (max-width: 960px) {
  .edit-content-page__cover-section,
  .edit-content-page__grid--two,
  .edit-content-page__grid--three {
    grid-template-columns: 1fr;
  }
}
</style>
