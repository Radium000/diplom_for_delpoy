<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import SectionCard from '@/components/ui/SectionCard.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import { API_ERROR_KIND } from '@/shared/api/errors'
import { useSnackbar } from '@/composables/useSnackbar'
import { redirectIfManageForbidden } from '@/features/manage/utils/accessGuard'
import RelationDraftManager from '@/features/manage/components/RelationDraftManager.vue'
import ReferenceQuickCreateButton from '@/features/manage/components/ReferenceQuickCreateButton.vue'
import ManageSectionIntro from '@/features/manage/components/ManageSectionIntro.vue'
import {
  createCatalogRelation,
  createCatalogBook,
  createCatalogGame,
  createCatalogMovie,
  createCatalogSeason,
  fetchCatalogCountries,
  fetchCatalogCreators,
  fetchCatalogGameGenres,
  fetchCatalogGameModes,
  fetchCatalogGenres,
  fetchCatalogPlatforms,
  fetchCatalogTags,
  uploadCatalogContentCover,
} from '@/features/catalog/api/catalogApi'

const route = useRoute()
const router = useRouter()
const { showSuccess, showInfo } = useSnackbar()

const submitting = ref(false)
const loadingRefs = ref(false)
const refsError = ref('')
const formError = ref('')
const coverFiles = ref([])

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
  cover: [],
})

const options = reactive({
  genres: [],
  tags: [],
  platforms: [],
  gameGenres: [],
  gameModes: [],
  creators: [],
  countries: [],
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
})

const relationDrafts = ref([])

const allowedTypes = Object.freeze(['game', 'movie', 'book', 'season'])
const typeOptions = Object.freeze([
  { title: 'Игра', value: 'game' },
  { title: 'Фильм', value: 'movie' },
  { title: 'Книга', value: 'book' },
  { title: 'Сериал', value: 'season' },
])

const pageTitle = computed(() => {
  const map = {
    game: 'Создание игры',
    movie: 'Создание фильма',
    book: 'Создание книги',
    season: 'Создание сериала',
  }

  return map[form.type] || 'Создание контента'
})

const pageState = computed(() => {
  if (loadingRefs.value) {
    return 'loading'
  }

  if (refsError.value) {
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

function resetFieldErrors() {
  Object.keys(fieldErrors).forEach((key) => {
    fieldErrors[key] = []
  })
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

function buildBasePayload() {
  const year = normalizePositiveInteger(form.year)

  return {
    title: String(form.title || '').trim(),
    description: String(form.description || '').trim(),
    year,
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

function currentCoverFile() {
  if (Array.isArray(coverFiles.value) && coverFiles.value.length > 0) {
    return coverFiles.value[0]
  }

  return null
}

function createdContentIdFromResponse(payload) {
  const candidates = [
    payload?.id,
    payload?.content_id,
    payload?.content?.id,
  ]

  for (const value of candidates) {
    const parsed = Number(value)
    if (Number.isInteger(parsed) && parsed > 0) {
      return parsed
    }
  }

  return null
}

async function createRelationsAfterCreate(fromContentId) {
  if (!Number.isInteger(fromContentId) || fromContentId <= 0) {
    if (Array.isArray(relationDrafts.value) && relationDrafts.value.length > 0) {
      showInfo('Произведение создано, но не удалось определить id для создания связей.')
    }
    return
  }

  if (!Array.isArray(relationDrafts.value) || relationDrafts.value.length === 0) {
    return
  }

  let successCount = 0
  let failedCount = 0
  let skippedCount = 0

  for (const draft of relationDrafts.value) {
    const toContentId = Number(draft?.toContentId)
    if (!Number.isInteger(toContentId) || toContentId <= 0) {
      skippedCount += 1
      continue
    }

    if (fromContentId === toContentId) {
      skippedCount += 1
      continue
    }

    try {
      await createCatalogRelation({
        from_content_id: fromContentId,
        to_content_id: toContentId,
        relation_type: draft?.relationType || 'sequel',
      })
      successCount += 1
    } catch (error) {
      if (redirectIfManageForbidden({ error, router })) {
        return
      }

      failedCount += 1
    }
  }

  if (successCount > 0) {
    showSuccess(`Связи добавлены: ${successCount}.`)
  }

  if (failedCount > 0 || skippedCount > 0) {
    showInfo(`Связи частично обработаны. Ошибок: ${failedCount}, пропущено: ${skippedCount}.`)
  }
}

async function loadReferences() {
  loadingRefs.value = true
  refsError.value = ''

  try {
    const tasks = [fetchCatalogGenres(), fetchCatalogTags(), fetchCatalogCountries()]

    if (form.type === 'game') {
      tasks.push(fetchCatalogPlatforms(), fetchCatalogGameGenres(), fetchCatalogGameModes(), fetchCatalogCreators())
    }

    const result = await Promise.all(tasks)
    options.genres = Array.isArray(result[0]) ? result[0] : []
    options.tags = Array.isArray(result[1]) ? result[1] : []
    options.countries = Array.isArray(result[2]) ? result[2] : []

    if (form.type === 'game') {
      options.platforms = Array.isArray(result[3]) ? result[3] : []
      options.gameGenres = Array.isArray(result[4]) ? result[4] : []
      options.gameModes = Array.isArray(result[5]) ? result[5] : []
      options.creators = Array.isArray(result[6]) ? result[6] : []
    } else {
      options.platforms = []
      options.gameGenres = []
      options.gameModes = []
      options.creators = []
      form.developer_id = null
      form.platform_ids = []
      form.game_genre_ids = []
      form.mode_ids = []
    }
  } catch (error) {
    if (redirectIfManageForbidden({ error, router })) {
      return
    }

    refsError.value = 'Не удалось загрузить справочники для формы.'
  } finally {
    loadingRefs.value = false
  }
}

function syncTypeFromRoute() {
  const routeType = String(route.params.type || '')
  if (allowedTypes.includes(routeType)) {
    form.type = routeType
  } else {
    form.type = 'game'
  }
}

watch(
  () => route.params.type,
  () => {
    syncTypeFromRoute()
  },
)

watch(
  () => form.type,
  async (nextType, prevType) => {
    if (!allowedTypes.includes(nextType)) {
      return
    }

    const currentTypeParam = String(route.params.type || '')
    if (currentTypeParam !== nextType) {
      await router.replace(`/catalog/manage/content/new/${nextType}`)
    }

    if (prevType && prevType !== nextType) {
      formError.value = ''
      resetFieldErrors()
      await loadReferences()
    }
  },
)

async function submitCreate() {
  if (submitting.value) {
    return
  }

  resetFieldErrors()
  formError.value = ''
  submitting.value = true

  try {
    const payload = buildPayload()
    let created = null

    if (form.type === 'game') {
      created = await createCatalogGame(payload)
    } else if (form.type === 'movie') {
      created = await createCatalogMovie(payload)
    } else if (form.type === 'book') {
      created = await createCatalogBook(payload)
    } else if (form.type === 'season') {
      created = await createCatalogSeason(payload)
    }

    const file = currentCoverFile()
    if (file) {
      const contentId = createdContentIdFromResponse(created)

      if (contentId) {
        try {
          await uploadCatalogContentCover({
            type: form.type,
            contentId,
            file,
          })
        } catch {
          showInfo('Произведение создано, но обложку загрузить не удалось. Можно добавить ее на шаге редактирования.')
        }
      } else {
        showInfo('Произведение создано, но не удалось определить id для загрузки обложки. Можно добавить обложку на шаге редактирования.')
      }
    }

    await createRelationsAfterCreate(createdContentIdFromResponse(created))

    showSuccess('Произведение успешно создано.')
    await router.push('/catalog/manage/content')
  } catch (error) {
    if (redirectIfManageForbidden({ error, router })) {
      return
    }

    formError.value = error?.message || 'Не удалось создать произведение.'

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
    submitting.value = false
  }
}

function goBack() {
  router.push('/catalog/manage/content')
}

onMounted(async () => {
  syncTypeFromRoute()
  await router.replace(`/catalog/manage/content/new/${form.type}`)
  await loadReferences()
})
</script>

<template>
  <SectionCard>
    <ManageSectionIntro
      :title="pageTitle"
      subtitle="Единая форма создания произведений. Набор полей меняется в зависимости от выбранного типа."
    />
  </SectionCard>

  <SectionCard>
    <StateBlock
      v-if="pageState !== 'success'"
      :message="refsError"
      :state="pageState"
      title="Создание контента"
      @retry="loadReferences"
    />

    <v-form v-else class="create-content-page__form" @submit.prevent="submitCreate">
      <v-alert v-if="formError" type="error" variant="tonal">{{ formError }}</v-alert>

      <v-select
        v-model="form.type"
        :items="typeOptions"
        density="comfortable"
        label="Тип произведения"
        variant="outlined"
      />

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

      <div class="create-content-page__cover-upload">
        <p class="create-content-page__cover-title">Обложка (необязательно)</p>
        <v-file-upload
          v-model="coverFiles"
          :error-messages="fieldErrors.cover"
          filter-by-type="image/*"
          clearable
          density="comfortable"
          label="Файл обложки"
          prepend-icon="mdi-image-plus-outline"
          show-size
          subtitle="PNG/JPG/WebP. Если файл выбран, он загрузится сразу после создания произведения."
          title="Перетащите файл или нажмите «Обзор»"
        />
      </div>

      <div class="create-content-page__grid create-content-page__grid--three">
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

        <div class="create-content-page__reference-field">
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
            :disabled="submitting"
            @created="handleReferenceCreated('countries', $event)"
          />
        </div>
      </div>

      <div class="create-content-page__reference-field">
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
        <ReferenceQuickCreateButton resource="genres" :disabled="submitting" @created="handleReferenceCreated('genres', $event)" />
      </div>

      <div class="create-content-page__reference-field">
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
        <ReferenceQuickCreateButton resource="tags" :disabled="submitting" @created="handleReferenceCreated('tags', $event)" />
      </div>

      <RelationDraftManager
        v-model="relationDrafts"
        :disabled="submitting"
        subtitle="Добавьте одну или несколько связей. Они будут созданы после успешного создания произведения."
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
        <div class="create-content-page__grid create-content-page__grid--two">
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
        <div class="create-content-page__grid create-content-page__grid--two">
          <div class="create-content-page__reference-field">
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
              :disabled="submitting"
              @created="handleReferenceCreated('creators', $event)"
            />
          </div>

          <div class="create-content-page__reference-field">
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
              :disabled="submitting"
              @created="handleReferenceCreated('platforms', $event)"
            />
          </div>
        </div>

        <div class="create-content-page__grid create-content-page__grid--two">
          <div class="create-content-page__reference-field">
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
              :disabled="submitting"
              @created="handleReferenceCreated('game-genres', $event)"
            />
          </div>

          <div class="create-content-page__reference-field">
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
              :disabled="submitting"
              @created="handleReferenceCreated('game-modes', $event)"
            />
          </div>
        </div>
      </template>

      <div class="create-content-page__actions">
        <v-btn :loading="submitting" color="primary" prepend-icon="mdi-content-save" type="submit">
          Создать
        </v-btn>
        <v-btn :disabled="submitting" prepend-icon="mdi-arrow-left" variant="outlined" @click="goBack">
          Назад к списку
        </v-btn>
      </div>
    </v-form>
  </SectionCard>
</template>

<style scoped>
.create-content-page__form {
  display: grid;
  gap: var(--app-space-3);
}

.create-content-page__cover-upload {
  display: grid;
  gap: var(--app-space-2);
}

.create-content-page__cover-title {
  font-weight: 600;
}

.create-content-page__grid {
  display: grid;
  gap: var(--app-space-3);
}

.create-content-page__grid--two {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.create-content-page__grid--three {
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.create-content-page__actions {
  display: flex;
  gap: var(--app-space-2);
  flex-wrap: wrap;
}

.create-content-page__reference-field {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: var(--app-space-1);
  align-items: start;
}

@media (max-width: 960px) {
  .create-content-page__grid--two,
  .create-content-page__grid--three {
    grid-template-columns: 1fr;
  }
}
</style>
