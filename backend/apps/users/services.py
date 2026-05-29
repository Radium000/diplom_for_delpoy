from django.db import transaction
from django.db.models import Avg, Count, Q

from apps.catalog.models import ContentItem
from apps.friends.models import FriendRequest, Friendship
from apps.library.models import UserItem
from apps.library.services import recalculate_content_rating
from apps.users.models import Profile


def _init_type_map(default_value):
    return {content_type: default_value for content_type, _ in ContentItem.TYPE_CHOICES}


def _init_status_map(default_value):
    return {status: default_value for status, _ in UserItem.STATUS_CHOICES}


def _init_status_type_matrix(default_value):
    return {status: _init_type_map(default_value) for status, _ in UserItem.STATUS_CHOICES}


def build_user_stats(*, user) -> dict:
    by_type = _init_type_map(0)
    by_status = _init_status_map(0)
    average_rating_by_type = _init_type_map(None)
    by_status_by_type = _init_status_type_matrix(0)
    ratings_count_by_type = _init_type_map(0)

    user_items = UserItem.objects.filter(user=user)

    by_type_rows = (
        user_items
        .values('content__type')
        .annotate(count=Count('id'))
    )
    for row in by_type_rows:
        by_type[row['content__type']] = row['count']

    by_status_rows = user_items.values('status').annotate(count=Count('id'))
    for row in by_status_rows:
        by_status[row['status']] = row['count']

    avg_rows = (
        user_items.filter(rating__isnull=False)
        .values('content__type')
        .annotate(avg_rating=Avg('rating'))
    )
    for row in avg_rows:
        average_rating_by_type[row['content__type']] = float(row['avg_rating'])

    by_status_by_type_rows = (
        user_items
        .values('status', 'content__type')
        .annotate(count=Count('id'))
    )
    for row in by_status_by_type_rows:
        by_status_by_type[row['status']][row['content__type']] = row['count']

    ratings_count_rows = (
        user_items.filter(rating__isnull=False)
        .values('content__type')
        .annotate(count=Count('id'))
    )
    for row in ratings_count_rows:
        ratings_count_by_type[row['content__type']] = row['count']

    items_count_total = sum(by_type.values())
    last_activity_row = user_items.order_by('-updated_at').values('updated_at').first()
    last_activity_at = last_activity_row['updated_at'] if last_activity_row else None

    return {
        'by_type': by_type,
        'by_status': by_status,
        'average_rating_by_type': average_rating_by_type,
        'by_status_by_type': by_status_by_type,
        'items_count_total': items_count_total,
        'ratings_count_by_type': ratings_count_by_type,
        'last_activity_at': last_activity_at,
    }


def build_public_profile_counters(*, user) -> dict:
    friends_count = Friendship.objects.filter(Q(user1=user) | Q(user2=user)).count()
    library_items_count = UserItem.objects.filter(user=user).count()
    ratings_count = UserItem.objects.filter(user=user, rating__isnull=False).count()

    return {
        'friends_count': friends_count,
        'library_items_count': library_items_count,
        'ratings_count': ratings_count,
    }


@transaction.atomic
def delete_user_account(*, user) -> None:
    affected_content_ids = list(
        UserItem.objects.filter(user=user).values_list('content_id', flat=True).distinct()
    )
    user.delete()
    for content in ContentItem.objects.filter(id__in=affected_content_ids):
        recalculate_content_rating(content=content)


def build_friendship_state_map(*, viewer, candidate_user_ids: list[int]) -> dict[int, str]:
    candidate_ids = set(candidate_user_ids)
    candidate_ids.discard(viewer.id)

    if not candidate_ids:
        return {viewer.id: 'self'} if viewer.id in candidate_user_ids else {}

    friendships = Friendship.objects.filter(
        Q(user1=viewer, user2_id__in=candidate_ids)
        | Q(user2=viewer, user1_id__in=candidate_ids)
    ).values_list('user1_id', 'user2_id')

    friend_ids = set()
    for user1_id, user2_id in friendships:
        friend_ids.add(user2_id if user1_id == viewer.id else user1_id)

    incoming_ids = set(
        FriendRequest.objects.filter(
            from_user_id__in=candidate_ids,
            to_user=viewer,
            status=FriendRequest.STATUS_PENDING,
        ).values_list('from_user_id', flat=True)
    )

    outgoing_ids = set(
        FriendRequest.objects.filter(
            from_user=viewer,
            to_user_id__in=candidate_ids,
            status=FriendRequest.STATUS_PENDING,
        ).values_list('to_user_id', flat=True)
    )

    state_map: dict[int, str] = {}
    for user_id in candidate_user_ids:
        if user_id == viewer.id:
            state_map[user_id] = 'self'
        elif user_id in friend_ids:
            state_map[user_id] = 'friend'
        elif user_id in incoming_ids:
            state_map[user_id] = 'incoming'
        elif user_id in outgoing_ids:
            state_map[user_id] = 'outgoing'
        else:
            state_map[user_id] = 'none'

    return state_map


def _get_or_create_profile(*, user) -> Profile:
    profile, _ = Profile.objects.get_or_create(user=user)
    return profile


def set_user_avatar(*, user, avatar_file) -> None:
    profile = _get_or_create_profile(user=user)
    profile.avatar = avatar_file
    profile.save(update_fields=['avatar', 'updated_at'])


def clear_user_avatar(*, user) -> None:
    profile = _get_or_create_profile(user=user)
    if profile.avatar:
        profile.avatar.delete(save=False)
        profile.avatar = None
        profile.save(update_fields=['avatar', 'updated_at'])


def set_user_about(*, user, about: str | None) -> Profile:
    profile = _get_or_create_profile(user=user)
    profile.about = about
    profile.save(update_fields=['about', 'updated_at'])
    return profile
