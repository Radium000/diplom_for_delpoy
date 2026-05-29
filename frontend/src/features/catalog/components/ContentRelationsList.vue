<script setup>
import { computed } from 'vue'
import HomeContentShelf from '@/features/home/components/HomeContentShelf.vue'

const props = defineProps({
  relations: {
    type: Array,
    default: () => [],
  },
})

const emit = defineEmits(['open'])

const RELATION_TYPE_LABELS = Object.freeze({
  sequel: 'Сиквел',
  prequel: 'Приквел',
  same_universe: 'Одна вселенная',
  adaptation: 'Адаптация',
  part_of_franchise: 'Часть франшизы',
})

function resolveRelationLabel({ relationType, direction }) {
  if (relationType === 'sequel' && direction === 'incoming') {
    return 'Приквел'
  }

  return RELATION_TYPE_LABELS[relationType] ||
    (relationType ? relationType.replaceAll('_', ' ') : 'Связь')
}

const normalizedRelations = computed(() =>
  props.relations
    .map((relation, index) => {
      const related = relation?.related_content || relation?.to_content || null
      const relatedId =
        related?.id ??
        relation?.related_content?.id ??
        relation?.to_content_id ??
        relation?.related_content_id ??
        relation?.content_id ??
        null

      if (!relatedId) {
        return null
      }

      const relationType = String(relation?.relation_type || relation?.type || '').trim().toLowerCase()
      const direction = String(relation?.direction || '').trim().toLowerCase()
      const relationLabel = resolveRelationLabel({ relationType, direction })

      const relationId =
        relation?.id ??
        relation?.relation_id ??
        `${relatedId}-${relationType || index}`

      const cardItem = {
        id: relatedId,
        title: related?.title || relation?.to_title || relation?.title || `Произведение #${relatedId}`,
        cover_url: related?.cover_url || relation?.cover_url || '',
        type: related?.type || relation?.to_type || '',
        release_date: related?.release_date || '',
        ratings_count: Number(related?.ratings_count ?? relation?.ratings_count) || 0,
        average_rating:
          typeof related?.average_rating === 'number'
            ? related.average_rating
            : typeof relation?.average_rating === 'number'
              ? relation.average_rating
              : null,
        country: related?.country || relation?.country || null,
        genres: Array.isArray(related?.genres) ? related.genres : [],
      }

      return {
        relationId,
        relatedId,
        relationLabel,
        ...cardItem,
        relation_label: relationLabel,
      }
    })
    .filter((item) => Boolean(item)),
)

function openRelatedContent(relatedId) {
  if (!relatedId) {
    return
  }

  emit('open', relatedId)
}
</script>

<template>
  <v-card border rounded="lg">
    <v-card-title>Связанные произведения</v-card-title>
    <v-card-text>
      <HomeContentShelf
        horizontal-scroll
        :items="normalizedRelations"
        subtitle="Произведения из той же сюжетной линии и связанных вселенных."
        title=""
        @open-content="openRelatedContent"
      />
    </v-card-text>
  </v-card>
</template>

<style scoped>
:deep(.home-content-shelf__header) {
  display: none;
}
</style>
