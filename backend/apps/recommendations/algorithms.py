import math
from dataclasses import dataclass

from apps.catalog.models import ContentItem, ContentRelation
from apps.library.models import UserItem


DEFAULT_POSITIVE_RATING = 8
MIN_POSITIVE_RATING = 7
POSITIVE_MEAN_MARGIN = 1.0
HIGH_GRADER_TOLERANCE = 0.5
MIN_TARGET_RATINGS_FOR_CF = 3
MIN_COMMON_RATINGS = 2
MIN_CF_CANDIDATE_SUPPORT = 2
MAX_NEIGHBORS = 30
BLOCK_LIMIT = 15
POPULARITY_WEIGHT = 0.05
CF_COSINE_WEIGHT = 0.7
CF_JACCARD_WEIGHT = 0.3
TYPE_DISLIKE_MEAN_MARGIN = 1.0

GENRE_WEIGHT = 2.0
TAG_WEIGHT = 1.5

RELATION_WEIGHTS = {
    ContentRelation.TYPE_SAME_UNIVERSE: 1.0,
    ContentRelation.TYPE_PART_OF_FRANCHISE: 0.95,
    ContentRelation.TYPE_SEQUEL: 0.9,
    ContentRelation.TYPE_PREQUEL: 0.85,
    ContentRelation.TYPE_ADAPTATION: 0.8,
}

RELATION_REASONS = {
    ContentRelation.TYPE_SAME_UNIVERSE: 'Из той же вселенной, что и высоко оцененное вами произведение.',
    ContentRelation.TYPE_PART_OF_FRANCHISE: 'Часть франшизы, которая связана с высоко оцененным вами произведением.',
    ContentRelation.TYPE_SEQUEL: 'Продолжение произведения, которое вам понравилось.',
    ContentRelation.TYPE_PREQUEL: 'Предыстория произведения, которое вам понравилось.',
    ContentRelation.TYPE_ADAPTATION: 'Адаптация произведения, которое вам понравилось.',
}


@dataclass(frozen=True)
class UserRatingProfile:
    user_id: int
    ratings: dict[int, int]
    average: float
    positive_content_ids: set[int]
    content_types: dict[int, str]

    @property
    def ratings_count(self) -> int:
        return len(self.ratings)


@dataclass(frozen=True)
class RecommendationCandidate:
    content_id: int
    score: float
    reason: str
    source: str


def clamp(value: float, *, minimum: float, maximum: float) -> float:
    return max(minimum, min(maximum, value))


def is_positive_rating(*, rating: int | None, user_average: float, ratings_count: int) -> bool:
    if rating is None:
        return False
    if ratings_count < 3:
        return rating >= DEFAULT_POSITIVE_RATING
    return (
        rating >= DEFAULT_POSITIVE_RATING
        and rating >= user_average - HIGH_GRADER_TOLERANCE
    ) or (
        rating >= MIN_POSITIVE_RATING
        and rating >= user_average + POSITIVE_MEAN_MARGIN
    )


def preference_strength(*, rating: int, user_average: float) -> float:
    denominator = max(10 - user_average + HIGH_GRADER_TOLERANCE, 0.1)
    value = (rating - user_average + HIGH_GRADER_TOLERANCE) / denominator
    return clamp(value, minimum=0.1, maximum=1.0)


def build_rating_profiles(items: list[UserItem]) -> dict[int, UserRatingProfile]:
    raw: dict[int, dict[int, int]] = {}
    content_types: dict[int, dict[int, str]] = {}
    for item in items:
        if item.rating is None:
            continue
        raw.setdefault(item.user_id, {})[item.content_id] = item.rating
        content_types.setdefault(item.user_id, {})[item.content_id] = item.content.type

    profiles: dict[int, UserRatingProfile] = {}
    for user_id, ratings in raw.items():
        average = sum(ratings.values()) / len(ratings)
        positives = {
            content_id
            for content_id, rating in ratings.items()
            if is_positive_rating(
                rating=rating,
                user_average=average,
                ratings_count=len(ratings),
            )
        }
        profiles[user_id] = UserRatingProfile(
            user_id=user_id,
            ratings=ratings,
            average=average,
            positive_content_ids=positives,
            content_types=content_types[user_id],
        )
    return profiles


def cosine_similarity(left: dict, right: dict) -> float:
    common_keys = set(left) & set(right)
    numerator = sum(left[key] * right[key] for key in common_keys)
    left_norm = math.sqrt(sum(value * value for value in left.values()))
    right_norm = math.sqrt(sum(value * value for value in right.values()))
    if left_norm == 0 or right_norm == 0:
        return 0
    return numerator / (left_norm * right_norm)


def positive_jaccard(left: set[int], right: set[int]) -> float:
    union = left | right
    if not union:
        return 0
    return len(left & right) / len(union)


def user_similarity(*, target: UserRatingProfile, other: UserRatingProfile) -> tuple[float, int]:
    common_content_ids = set(target.ratings) & set(other.ratings)
    common_count = len(common_content_ids)
    if common_count < MIN_COMMON_RATINGS:
        return 0, common_count

    target_centered = {
        content_id: target.ratings[content_id] - target.average
        for content_id in common_content_ids
    }
    other_centered = {
        content_id: other.ratings[content_id] - other.average
        for content_id in common_content_ids
    }

    cosine = cosine_similarity(target_centered, other_centered)
    jaccard = positive_jaccard(target.positive_content_ids, other.positive_content_ids)
    similarity = (CF_COSINE_WEIGHT * cosine) + (CF_JACCARD_WEIGHT * jaccard)
    damping = min(common_count, 10) / 10
    return similarity * damping, common_count


def type_affinity_multiplier(*, content_type: str, profile: UserRatingProfile) -> float:
    type_ratings = [
        rating
        for content_id, rating in profile.ratings.items()
        if profile.content_types.get(content_id) == content_type
    ]
    if not type_ratings:
        return 0.85

    positive_count = sum(
        1
        for rating in type_ratings
        if is_positive_rating(
            rating=rating,
            user_average=profile.average,
            ratings_count=profile.ratings_count,
        )
    )
    if positive_count:
        return 1.10

    type_average = sum(type_ratings) / len(type_ratings)
    if len(type_ratings) >= 2 and type_average <= profile.average - TYPE_DISLIKE_MEAN_MARGIN:
        return 0.55
    return 1.0


def popularity_bonus(content: ContentItem) -> float:
    if content.ratings_count <= 0 or content.average_rating <= 0:
        return 0
    return POPULARITY_WEIGHT * math.log1p(content.ratings_count) * content.average_rating / 10


def item_feature_vector(content: ContentItem) -> dict[str, float]:
    vector: dict[str, float] = {}
    for genre in content.genres.all():
        vector[f'genre:{genre.id}'] = GENRE_WEIGHT
    for tag in content.tags.all():
        vector[f'tag:{tag.id}'] = TAG_WEIGHT
    return vector


def build_content_based_reason(*, profile_vector: dict[str, float], content: ContentItem) -> str:
    genre_names = []
    tag_names = []
    for genre in content.genres.all():
        if f'genre:{genre.id}' in profile_vector:
            genre_names.append(genre.name)
    for tag in content.tags.all():
        if f'tag:{tag.id}' in profile_vector:
            tag_names.append(tag.name)

    parts = []
    if genre_names:
        parts.append('жанрам: ' + ', '.join(genre_names[:3]))
    if tag_names:
        parts.append('тегам: ' + ', '.join(tag_names[:3]))
    if not parts:
        return 'Похоже на ваши высокие оценки по жанрам и тегам.'
    return 'Похоже на ваши высокие оценки по ' + '; '.join(parts) + '.'


def rank_candidates(
    *,
    candidates: list[RecommendationCandidate],
    limit: int = BLOCK_LIMIT,
) -> list[RecommendationCandidate]:
    return sorted(
        candidates,
        key=lambda candidate: (-candidate.score, candidate.content_id),
    )[:limit]
