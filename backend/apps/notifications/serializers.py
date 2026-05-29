from rest_framework import serializers

from apps.notifications.models import Notification


class NotificationActorSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    username = serializers.CharField()
    avatar = serializers.SerializerMethodField()

    @staticmethod
    def get_avatar(obj) -> str | None:
        profile = getattr(obj, 'profile', None)
        if not profile or not profile.avatar:
            return None
        return profile.avatar.url


class NotificationContentSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField()
    type = serializers.CharField()
    cover_url = serializers.SerializerMethodField()

    @staticmethod
    def get_cover_url(obj) -> str | None:
        if not obj.cover:
            return None
        return obj.cover.url


class NotificationSerializer(serializers.ModelSerializer):
    related_object_id = serializers.IntegerField(
        help_text=(
            'Type-specific object id. '
            'For `friend_request` -> `FriendRequest.id`; '
            'for `friend_library_add` -> `UserItem.id`; '
            'for `comment_reply` -> reply `Comment.id`.'
        )
    )
    actor_user = serializers.SerializerMethodField()
    content = serializers.SerializerMethodField()

    class Meta:
        model = Notification
        fields = ('id', 'type', 'related_object_id', 'is_read', 'created_at', 'actor_user', 'content')

    def get_actor_user(self, obj) -> dict | None:
        if not obj.actor_user:
            return None
        return NotificationActorSerializer(obj.actor_user).data

    def get_content(self, obj) -> dict | None:
        if not obj.content:
            return None
        return NotificationContentSerializer(obj.content).data


class NotificationBulkActionSerializer(serializers.Serializer):
    updated_count = serializers.IntegerField(required=False)
    deleted_count = serializers.IntegerField(required=False)


class NotificationUnreadCountSerializer(serializers.Serializer):
    unread_count = serializers.IntegerField(read_only=True)
