from apps.notifications.models import Notification


def create_friend_request_notification(*, user, friend_request_id: int) -> Notification:
    notification, created = Notification.objects.get_or_create(
        user=user,
        type=Notification.TYPE_FRIEND_REQUEST,
        related_object_id=friend_request_id,
        defaults={'is_read': False},
    )
    if not created and notification.is_read:
        notification.is_read = False
        notification.save(update_fields=['is_read'])
    return notification


def create_friend_library_add_notification(
    *,
    user,
    actor_user,
    content,
    user_item_id: int,
) -> Notification:
    notification, created = Notification.objects.get_or_create(
        user=user,
        type=Notification.TYPE_FRIEND_LIBRARY_ADD,
        related_object_id=user_item_id,
        defaults={
            'actor_user': actor_user,
            'content': content,
            'is_read': False,
        },
    )
    if not created:
        update_fields = []
        if notification.actor_user_id != actor_user.id:
            notification.actor_user = actor_user
            update_fields.append('actor_user')
        if notification.content_id != content.id:
            notification.content = content
            update_fields.append('content')
        if notification.is_read:
            notification.is_read = False
            update_fields.append('is_read')
        if update_fields:
            notification.save(update_fields=update_fields)
    return notification


def create_comment_reply_notification(
    *,
    user,
    actor_user,
    content,
    comment_id: int,
) -> Notification:
    notification, created = Notification.objects.get_or_create(
        user=user,
        type=Notification.TYPE_COMMENT_REPLY,
        related_object_id=comment_id,
        defaults={
            'actor_user': actor_user,
            'content': content,
            'is_read': False,
        },
    )
    if not created:
        update_fields = []
        if notification.actor_user_id != actor_user.id:
            notification.actor_user = actor_user
            update_fields.append('actor_user')
        if notification.content_id != content.id:
            notification.content = content
            update_fields.append('content')
        if notification.is_read:
            notification.is_read = False
            update_fields.append('is_read')
        if update_fields:
            notification.save(update_fields=update_fields)
    return notification


def mark_friend_request_notification_read(*, user, friend_request_id: int) -> int:
    updated_count = Notification.objects.filter(
        user=user,
        type=Notification.TYPE_FRIEND_REQUEST,
        related_object_id=friend_request_id,
        is_read=False,
    ).update(is_read=True)
    return updated_count


def delete_friend_request_notification(*, user, friend_request_id: int) -> int:
    deleted_count, _ = Notification.objects.filter(
        user=user,
        type=Notification.TYPE_FRIEND_REQUEST,
        related_object_id=friend_request_id,
    ).delete()
    return deleted_count


def mark_all_notifications_read(*, user) -> int:
    updated_count = Notification.objects.filter(user=user, is_read=False).update(is_read=True)
    return updated_count


def delete_read_notifications(*, user) -> int:
    deleted_count, _ = Notification.objects.filter(user=user, is_read=True).delete()
    return deleted_count
