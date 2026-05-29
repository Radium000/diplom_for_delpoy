from dataclasses import dataclass

from django.db.models import Q

from apps.catalog.models import ContentItem, ContentRelation
from apps.library.models import UserItem
from apps.recommendations.algorithms import (
    BLOCK_LIMIT,
    MAX_NEIGHBORS,
    MIN_CF_CANDIDATE_SUPPORT,
    MIN_TARGET_RATINGS_FOR_CF,
    RELATION_REASONS,
    RELATION_WEIGHTS,
    RecommendationCandidate,
    build_content_based_reason,
    build_rating_profiles,
    cosine_similarity,
    is_positive_rating,
    item_feature_vector,
    popularity_bonus,
    preference_strength,
    rank_candidates,
    type_affinity_multiplier,
    user_similarity,
)


SOURCE_COLLABORATIVE = 'collaborative'
SOURCE_CONTENT_BASED = 'content_based'
SOURCE_RELATIONS = 'relations'

STATUS_READY = 'ready'
STATUS_EMPTY = 'empty'
STATUS_NOT_ENOUGH_DATA = 'not_enough_data'

REVERSE_RECOMMENDATION_TYPES = (
    ContentRelation.TYPE_SEQUEL,
    *ContentRelation.SYMMETRIC_TYPES,
)


@dataclass(frozen=True)
class RecommendationBlock:
    title: str
    status: str
    items: list[RecommendationCandidate]


def _known_content_ids(*, user) -> set[int]:
    return set(
        UserItem.objects.filter(user=user).values_list('content_id', flat=True)
    )


def _content_map(content_ids) -> dict[int, ContentItem]:
    if not content_ids:
        return {}
    queryset = (
        ContentItem.objects.filter(id__in=content_ids)
        .prefetch_related('genres', 'tags')
    )
    return {content.id: content for content in queryset}


def _status_for_items(items: list[RecommendationCandidate]) -> str:
    return STATUS_READY if items else STATUS_EMPTY


def build_collaborative_block(*, user, known_ids: set[int]) -> RecommendationBlock:
    title = 'Пользователи с похожими вкусами'
    rating_items = list(
        UserItem.objects.filter(rating__isnull=False)
        .select_related('content')
    )
    profiles = build_rating_profiles(rating_items)
    target_profile = profiles.get(user.id)
    if target_profile is None or target_profile.ratings_count < MIN_TARGET_RATINGS_FOR_CF:
        return RecommendationBlock(title=title, status=STATUS_NOT_ENOUGH_DATA, items=[])

    neighbors = []
    for other_profile in profiles.values():
        if other_profile.user_id == user.id:
            continue
        similarity, common_count = user_similarity(
            target=target_profile,
            other=other_profile,
        )
        if common_count >= 2 and similarity > 0:
            neighbors.append((other_profile, similarity))

    neighbors = sorted(neighbors, key=lambda row: -row[1])[:MAX_NEIGHBORS]
    if not neighbors:
        return RecommendationBlock(title=title, status=STATUS_EMPTY, items=[])

    candidate_rows: dict[int, dict] = {}
    for neighbor_profile, similarity in neighbors:
        for content_id, rating in neighbor_profile.ratings.items():
            if content_id in known_ids:
                continue
            if not is_positive_rating(
                rating=rating,
                user_average=neighbor_profile.average,
                ratings_count=neighbor_profile.ratings_count,
            ):
                continue
            row = candidate_rows.setdefault(
                content_id,
                {'weighted_sum': 0.0, 'similarity_sum': 0.0, 'support': set()},
            )
            row['weighted_sum'] += similarity * rating
            row['similarity_sum'] += abs(similarity)
            row['support'].add(neighbor_profile.user_id)

    content_by_id = _content_map(candidate_rows.keys())
    candidates = []
    for content_id, row in candidate_rows.items():
        content = content_by_id.get(content_id)
        if content is None or row['similarity_sum'] == 0:
            continue
        if len(row['support']) < MIN_CF_CANDIDATE_SUPPORT:
            continue
        normalized_cf_score = (row['weighted_sum'] / row['similarity_sum']) / 10
        score = (
            normalized_cf_score + popularity_bonus(content)
        ) * type_affinity_multiplier(
            content_type=content.type,
            profile=target_profile,
        )
        candidates.append(
            RecommendationCandidate(
                content_id=content_id,
                score=score,
                reason='Понравилось пользователям с похожими вкусами.',
                source=SOURCE_COLLABORATIVE,
            )
        )

    ranked = rank_candidates(candidates=candidates)
    return RecommendationBlock(title=title, status=_status_for_items(ranked), items=ranked)


def build_content_based_block(*, user, known_ids: set[int]) -> RecommendationBlock:
    title = 'По вашим жанрам и тегам'
    target_items = list(
        UserItem.objects.filter(user=user, rating__isnull=False)
        .select_related('content')
        .prefetch_related('content__genres', 'content__tags')
    )
    profiles = build_rating_profiles(target_items)
    target_profile = profiles.get(user.id)
    if target_profile is None:
        return RecommendationBlock(title=title, status=STATUS_NOT_ENOUGH_DATA, items=[])

    profile_vector: dict[str, float] = {}
    for item in target_items:
        if item.rating is None:
            continue
        if not is_positive_rating(
            rating=item.rating,
            user_average=target_profile.average,
            ratings_count=target_profile.ratings_count,
        ):
            continue
        vector = item_feature_vector(item.content)
        if not vector:
            continue
        strength = preference_strength(
            rating=item.rating,
            user_average=target_profile.average,
        )
        for key, value in vector.items():
            profile_vector[key] = profile_vector.get(key, 0) + (value * strength)

    if not profile_vector:
        return RecommendationBlock(title=title, status=STATUS_NOT_ENOUGH_DATA, items=[])

    candidates_queryset = (
        ContentItem.objects.exclude(id__in=known_ids)
        .prefetch_related('genres', 'tags')
    )
    candidates = []
    for content in candidates_queryset:
        vector = item_feature_vector(content)
        if not vector:
            continue
        content_score = cosine_similarity(profile_vector, vector)
        if content_score <= 0:
            continue
        score = (
            content_score + popularity_bonus(content)
        ) * type_affinity_multiplier(
            content_type=content.type,
            profile=target_profile,
        )
        candidates.append(
            RecommendationCandidate(
                content_id=content.id,
                score=score,
                reason=build_content_based_reason(
                    profile_vector=profile_vector,
                    content=content,
                ),
                source=SOURCE_CONTENT_BASED,
            )
        )

    ranked = rank_candidates(candidates=candidates)
    return RecommendationBlock(title=title, status=_status_for_items(ranked), items=ranked)


def build_relations_block(*, user, known_ids: set[int]) -> RecommendationBlock:
    title = 'Связано с высоко оцененными произведениями'
    target_items = list(
        UserItem.objects.filter(user=user, rating__isnull=False)
        .select_related('content')
    )
    profiles = build_rating_profiles(target_items)
    target_profile = profiles.get(user.id)
    if target_profile is None:
        return RecommendationBlock(title=title, status=STATUS_NOT_ENOUGH_DATA, items=[])

    positive_ratings = {
        item.content_id: item.rating
        for item in target_items
        if item.rating is not None
        and is_positive_rating(
            rating=item.rating,
            user_average=target_profile.average,
            ratings_count=target_profile.ratings_count,
        )
    }
    if not positive_ratings:
        return RecommendationBlock(title=title, status=STATUS_NOT_ENOUGH_DATA, items=[])

    positive_ids = set(positive_ratings)
    relations = ContentRelation.objects.filter(
        Q(from_content_id__in=positive_ids)
        | Q(
            to_content_id__in=positive_ids,
            relation_type__in=REVERSE_RECOMMENDATION_TYPES,
        )
    )
    candidate_rows: dict[int, RecommendationCandidate] = {}

    def add_candidate(*, content_id: int, source_content_id: int, relation_type: str):
        if content_id in known_ids:
            return
        source_rating = positive_ratings[source_content_id]
        relation_weight = RELATION_WEIGHTS.get(relation_type, 0.5)
        score = relation_weight * source_rating / 10
        existing = candidate_rows.get(content_id)
        if existing is not None and existing.score >= score:
            return
        candidate_rows[content_id] = RecommendationCandidate(
            content_id=content_id,
            score=score,
            reason=RELATION_REASONS.get(
                relation_type,
                'Связано с произведением, которое вам понравилось.',
            ),
            source=SOURCE_RELATIONS,
        )

    for relation in relations:
        if relation.from_content_id in positive_ids:
            add_candidate(
                content_id=relation.to_content_id,
                source_content_id=relation.from_content_id,
                relation_type=relation.relation_type,
            )
        if (
            relation.to_content_id in positive_ids
            and relation.relation_type in REVERSE_RECOMMENDATION_TYPES
        ):
            reverse_relation_type = relation.relation_type
            if relation.relation_type == ContentRelation.TYPE_SEQUEL:
                reverse_relation_type = ContentRelation.TYPE_PREQUEL
            add_candidate(
                content_id=relation.from_content_id,
                source_content_id=relation.to_content_id,
                relation_type=reverse_relation_type,
            )

    ranked = rank_candidates(candidates=list(candidate_rows.values()))
    return RecommendationBlock(title=title, status=_status_for_items(ranked), items=ranked)


def build_recommendation_blocks_for_user(*, user) -> dict[str, RecommendationBlock]:
    known_ids = _known_content_ids(user=user)
    return {
        SOURCE_COLLABORATIVE: build_collaborative_block(user=user, known_ids=known_ids),
        SOURCE_CONTENT_BASED: build_content_based_block(user=user, known_ids=known_ids),
        SOURCE_RELATIONS: build_relations_block(user=user, known_ids=known_ids),
    }


def collect_recommended_content(blocks: dict[str, RecommendationBlock]) -> dict[int, ContentItem]:
    content_ids = {
        item.content_id
        for block in blocks.values()
        for item in block.items
    }
    return _content_map(content_ids)
